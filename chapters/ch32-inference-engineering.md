# Chapter 32: Inference Engineering & GPU Architecture

> Model choice decides what an agent *can* do. Inference engineering decides what it costs, how fast it answers, and whether it stays up at 10 a.m. on salary day. An architect who can't size a GPU fleet can't defend a self-hosting decision.

> Last verified: 9 Dec 2026 · Ages fastest: GPU models and prices, serving-engine feature lists. The sizing method — memory, bandwidth, FLOPs, KV cache — is stable physics.

## 🟢 Start here: the kitchen behind the restaurant

When you call a model through an API, someone else runs the kitchen. When a bank hosts its own model — for data residency, cost or control — it runs the kitchen itself. The kitchen has three constraints. **Memory**: the model's weights and every conversation's working notes (the **KV cache**) must fit in GPU memory. **Bandwidth**: generating each new token means reading the whole model from memory, so speed is limited by how fast memory can be read. **Compute**: reading the user's prompt (**prefill**) is heavy arithmetic.

Four terms you'll see everywhere:

- **TTFT (time to first token)** — how long before the answer starts appearing. Dominated by prefill and queueing.
- **TPOT (time per output token)** — how fast the answer streams after that. Dominated by memory bandwidth.
- **Throughput** — total tokens per second the fleet produces across all users.
- **Batching** — serving many users' requests together so each read of the model weights produces many tokens at once. It is the single biggest lever on cost.

Serving engines such as vLLM, SGLang and TensorRT-LLM exist to keep GPUs busy with large batches without making any one user wait too long.

![Inference anatomy: a request queues, its prompt is processed in a compute-heavy prefill step that fills the KV cache, then tokens are generated one by one in bandwidth-bound decode steps, batched with other users by the scheduler; TTFT covers queue plus prefill, TPOT each decode step.](../assets/diagrams/ch32-inference-anatomy.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 0 (tokens, context), Ch 18 (cost per task), Ch 24 (model portfolio).
- **You will be able to:** estimate GPU memory, throughput and cost for a given model and load; choose between managed and self-hosted serving; explain batching, KV caching, quantization and speculative decoding to a review board; present a sizing with its assumptions and a sensitivity table.
- **Assessment:** produce a one-page sizing sheet for the §6 scenario with your own assumptions, then defend which assumption, if wrong, would hurt the most.
- **📦 Required deliverable — Capacity and cost spreadsheet:** a sizing sheet with assumptions, a sensitivity table and measured throughput from your own load test, compared with managed-API pricing. Feeds Project 5.
- **Build it:** Milestone 5 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — compare a latency-first and a quality-first configuration, with time split into retrieval, tools and model.

## 1. Why the industry needed it

For two years most enterprise teams treated models as an API price list. Three pressures changed that in 2025–26. Agent workloads multiplied tokens per task (a 20-step agent re-sends context 20 times), so inference became the dominant line in AI budgets. Regulated industries — banks among them — needed models inside their own boundary for residency and confidentiality, which meant running GPUs. And open-weight models became good enough for many agent sub-tasks, making self-hosting a real option rather than a research project. The result: architects are now asked questions that used to belong to ML-infrastructure specialists — *how many GPUs, at what latency, for what cost, and when does self-hosting beat the API?*

## 2. Prefill and decode: two different machines

An LLM request has two phases with opposite bottlenecks:

- **Prefill** processes the whole prompt in parallel. It is **compute-bound**: roughly 2 × (number of parameters) FLOPs per prompt token. A 70B-parameter model needs about 140 GFLOP per prompt token.
- **Decode** generates one token at a time per sequence. Each step must read all model weights (and that sequence's KV cache) from GPU memory, so it is **memory-bandwidth-bound**. Batching many sequences into the same step amortizes the weight read — which is why throughput rises almost linearly with batch size until memory or compute runs out.

Consequences an architect should know: long prompts hurt TTFT and fleet compute; long answers hurt TPOT and occupy KV memory longer; agent loops that re-send large contexts pay prefill again and again unless the engine reuses it (prefix caching, §3).

## 3. The serving toolbox

| Technique | What it does | Why it matters |
|---|---|---|
| **Continuous batching** | Adds and removes sequences from the running batch at every step instead of waiting for a whole batch to finish | High GPU utilization with mixed-length requests; standard in vLLM, SGLang, TensorRT-LLM |
| **PagedAttention** (vLLM) | Stores the KV cache in fixed-size pages, like virtual memory | Near-zero fragmentation, so many more concurrent sequences fit |
| **Prefix caching** (e.g., SGLang's RadixAttention, vLLM automatic prefix caching) | Reuses the KV cache for shared prompt prefixes | Agents with long, repeated system prompts and tool schemas skip most prefill |
| **Quantization** | Stores weights (and sometimes KV) in FP8, INT8 or INT4 instead of FP16/BF16 | Halves or quarters memory and bandwidth per token; FP8 is usually near-lossless on modern GPUs, INT4 needs evaluation |
| **Speculative decoding** | A small draft model (or extra heads) proposes several tokens; the large model verifies them in one step | Lower TPOT when drafts are often accepted; output distribution unchanged |
| **Tensor / pipeline parallelism** | Splits one model across several GPUs | Lets a model too big for one GPU run, at some communication cost |
| **Disaggregated prefill/decode** | Runs prefill and decode on separate GPU pools | Isolates long-prompt bursts from streaming latency; emerging in large deployments |
| **Chunked prefill** | Splits long prompts into chunks interleaved with decode steps | Stops one huge prompt from stalling everyone's stream |

Quantization is never "free": measure it with your own eval suite (Ch 17) on your own tasks, especially for Indian-language and numeric reasoning, where small degradations show up first.

## 4. Memory math: will it fit?

**Weights.** Parameters × bytes per parameter. 70B at BF16 (2 bytes) ≈ 140 GB; at FP8 ≈ 70 GB; at INT4 ≈ 35–40 GB (plus overhead).

**KV cache per token** = 2 (keys and values) × layers × KV heads × head dimension × bytes. For a Llama-3-70B-class model (80 layers, 8 KV heads via grouped-query attention, head dimension 128) at 2 bytes: 2 × 80 × 8 × 128 × 2 ≈ **0.33 MB per token**. A sequence holding 4,000 tokens of context therefore needs ≈ **1.3 GB** of KV cache; with an FP8 KV cache, about half.

```python
def kv_bytes_per_token(layers=80, kv_heads=8, head_dim=128, bytes_per=2):
    return 2 * layers * kv_heads * head_dim * bytes_per        # ≈ 327,680 B ≈ 0.33 MB

weights_gb  = 70e9 * 1 / 1e9                                  # FP8 weights ≈ 70 GB
gpu_mem_gb  = 2 * 80                                          # 2 × 80 GB GPUs, tensor-parallel
free_kv_gb  = (gpu_mem_gb - weights_gb) * 0.9                 # leave ~10% for activations/overhead
seq_kv_gb   = 4000 * kv_bytes_per_token(bytes_per=1) / 1e9    # FP8 KV, 4k-token sequences ≈ 0.66 GB
max_concurrent_seqs = free_kv_gb / seq_kv_gb                  # ≈ 120 sequences per 2-GPU replica
```

The lesson most teams miss: **concurrency is usually limited by KV-cache memory, not by weights.** Shorter contexts (Ch 8), FP8 KV caches and prefix sharing buy more concurrency than a bigger GPU.

## 5. Throughput and latency math: how fast?

**Decode ceiling per replica** ≈ memory bandwidth ÷ bytes read per step. Two 80 GB GPUs with ~3.35 TB/s each (H100-SXM class) read 70 GB of FP8 weights in roughly 70 ÷ 6.7 ≈ **10–11 ms per step** — about 90–100 steps per second. Each step produces one token *per sequence in the batch*, so a batch of 64 yields a theoretical ~6,000 output tokens/s per replica. Real systems reach perhaps half to two-thirds of that once KV reads, scheduling and communication are included: plan on **~3,000–4,000 output tokens/s per replica** and measure.

**TPOT** for each user ≈ step time (10–15 ms here, i.e., ~70–100 tokens/s per user) — fast enough for streaming text and voice. Larger batches raise throughput but lengthen each step; the SLO decides where you stop.

**Prefill capacity** ≈ usable FLOPs ÷ 2N. At an assumed ~40% utilization of ~2,000 dense FP8 TFLOPS per H100-class GPU (~800 TFLOPS), one GPU prefills roughly 800e12 ÷ 140e9 ≈ **5,700 prompt tokens/s**.

**TTFT** ≈ queue wait + prompt tokens ÷ prefill rate allocated to that request. A 2,000-token prompt on an idle replica is a few hundred milliseconds; under load, queueing dominates — which is why TTFT SLOs need headroom, not average-case math.

## 6. A worked example — sizing for 10,000 concurrent users

*"Serve 10,000 concurrent users with a 70B model. Estimate GPUs, throughput, latency and cost."* Concurrent users are not concurrent requests, so start by converting the business number into tokens.

| Step | Assumption (state these out loud) | Result |
|---|---|---|
| Request rate | Each active user sends a turn every 30 s | 10,000 ÷ 30 ≈ **333 requests/s** |
| Prompt size | 2,000 tokens per turn (system prompt, tools, history, retrieval) | 667,000 prompt tokens/s |
| Prefix reuse | 50% of prompt tokens hit the prefix cache (shared system prompt and tool schemas) | **333,000** prompt tokens/s to prefill |
| Output size | 250 tokens per turn | **83,000** output tokens/s |
| Prefill GPUs | ~5,700 tokens/s per GPU (§5) | ≈ **59 GPUs** |
| Decode replicas | ~3,500 output tokens/s per 2-GPU replica | ≈ 24 replicas = **48 GPUs** |
| KV memory check | Concurrent sequences ≈ 333 req/s × ~4 s average duration ≈ 1,300; ~120 per replica (§4) | ≈ 11 replicas needed for memory — decode throughput (24) is the binding constraint |
| Headroom | 30% for peaks, failover across zones, rolling deploys | ≈ (59 + 48) × 1.3 ≈ **140 GPUs** |
| Latency | TPOT ~10–15 ms; TTFT a few hundred ms at target load | Meets a typical chat SLO; validate p95 under burst |
| Cost | GPU-hour price *P* (varies widely by provider, contract and region) | 140 × 24 × 30 × *P* per month; at *P* = $2.50 ≈ **$250k/month** |

Then do the comparison an architecture review will ask for: the same tokens through a managed API at its per-token price, and the sensitivity of each answer to the three assumptions most likely to be wrong — turn rate, prompt length and prefix-cache hit rate. Halving the prompt via context engineering (Ch 8) removes roughly a quarter of this fleet; routing easy turns to an 8B model (Ch 24) removes far more. **Sizing is the beginning of the optimization conversation, not the end.**

## 6b. Assumptions and sensitivity — what actually decides the 140

**The 140-GPU figure is an illustrative result under the stated assumptions, not a requirement for 10,000 users.** In an interview or an architecture review, people rarely challenge your arithmetic; they challenge your assumptions. So every sizing you present needs two more tables: the assumptions written down, and how the answer moves when each one is wrong.

**The assumptions behind §6:**

| Assumption | Value used | Where it came from |
|---|---|---|
| Model architecture | 70B dense, Llama-3-70B-class (80 layers, 8 KV heads, GQA) | §4 |
| Quantization | FP8 weights and FP8 KV cache | §4 |
| GPU and interconnect | H100-SXM-class, 80 GB, ~3.35 TB/s, NVLink within a 2-GPU tensor-parallel replica | §5 |
| Concurrency | 10,000 users *simultaneously active*, one turn every 30 s | §6 — the business must confirm this |
| Token distribution | 2,000 prompt tokens, 250 output tokens per turn (averages; real distributions have long tails) | §6 |
| Prefix-cache hit rate | 50% of prompt tokens | §6 |
| Latency targets | TPOT 10–15 ms; TTFT a few hundred ms at p95 | §5 |
| Achieved vs theoretical throughput | Decode ~3,500 tokens/s per replica (≈55–60% of the ~6,000 ceiling); prefill at ~40% FLOPs utilization | §5 — *assumed, not measured* |
| Headroom | 30% for peaks, zone failover and rolling deploys | §6 |

**Sensitivity — change one assumption, keep the rest:**

| If this is different… | …the estimate becomes | Why |
|---|---|---|
| Users take a turn every **60 s** (not 30) | **≈ 70 GPUs** | Everything scales with request rate |
| Users take a turn every **15 s** | **≈ 280 GPUs** | Same, the other way |
| **10,000 is registered users**, ~10% concurrently active | **≈ 15–20 GPUs** (redundancy sets the floor) | The most common sizing error — confirm the concurrency definition first |
| Prompts are **4,000 tokens** (long history, big tool schemas) | **≈ 215 GPUs** | Prefill doubles |
| Prompts trimmed to **1,000 tokens** (Ch 8) | **≈ 100 GPUs** | Prefill halves |
| Prefix-cache hit rate **20%** | **≈ 185 GPUs** | Much more prefill |
| Prefix-cache hit rate **80%** | **≈ 90 GPUs** | Much less prefill |
| Outputs are **500 tokens** | **≈ 200 GPUs** | Decode doubles |
| **Achieved throughput 40% lower** than assumed (measured on your stack) | **≈ 230 GPUs** | Benchmarks, papers and vendor numbers are best cases |
| **Tighter TPOT target** (e.g. half) | roughly **≈ 180 GPUs** | Smaller batches per step → less throughput per replica |
| **BF16 instead of FP8** | Roughly **1.5–2×** the fleet | Half the KV capacity per GPU, 4-GPU replicas, slower steps |
| **50% headroom** instead of 30% (N+1 across three zones) | **≈ 160 GPUs** | Resilience policy is a cost decision |
| Newer GPU generation (more bandwidth and FLOPs per GPU) | Fewer GPUs, but recompute — **don't scale by marketing ratios** | Measure tokens/s on your model and prompt mix |

Three things to take from this table:

1. **The definition of "concurrent users" swings the answer 15×.** Pin it down before you do any arithmetic.
2. **Context engineering and caching are capacity levers.** Prompt length and cache hit rate together move the fleet by more than 2× in either direction — this is why Ch 8 belongs in a GPU conversation.
3. **Theoretical throughput is not a plan.** Run a load test with your model, engine, quantization and a realistic distribution of prompt and output lengths, at your latency SLO, and replace §5's per-GPU numbers with measured ones before anyone signs a purchase order.

How to present it: *"Under these assumptions it's about 140 GPUs. The three assumptions that matter most are concurrency, prompt length after caching, and achieved throughput on our stack — here's the range if each is off, and here's the load test that will settle them."* That answer survives the follow-up questions.

## 7. Self-hosted or managed?

| Factor | Managed API | Self-hosted (cloud GPUs or on-prem) |
|---|---|---|
| Data residency / confidentiality | Depends on provider region and terms | Fully inside your boundary — often decisive for banks (Ch 24) |
| Cost at low or spiky volume | Usually cheaper (pay per token) | Idle GPUs are expensive |
| Cost at high, steady volume | Can exceed self-hosting | Cheaper per token once utilization stays high |
| Model quality ceiling | Frontier closed models available | Open-weight models; gap varies by task |
| Operational burden | Provider runs it | You run drivers, engines, autoscaling, upgrades, on-call |
| Change control | Provider can change behavior (pin versions, Ch 24) | You decide when models change |

Most banks end up **hybrid**: self-hosted open models for high-volume, sensitive or latency-critical sub-tasks (classification, extraction, ASR, routing), managed frontier models for complex reasoning on approved data — all behind one model gateway (Ch 21, Ch 36).

## 8. Operating an inference fleet

- **Autoscale on the right signal**: queue depth, KV-cache utilization and TTFT p95 — not CPU, and not request count alone. GPU nodes take minutes to start; keep warm capacity for known peaks.
- **Separate pools by SLO**: interactive (tight TTFT), batch (throughput), voice (tight TPOT, Ch 34).
- **Admission control**: shed or queue low-priority traffic before p95 collapses for everyone.
- **Observe GPU-specific metrics**: utilization, memory, KV usage, batch size, preemptions, tokens/s per replica, prefix-cache hit rate (Ch 16).
- **Treat engine and quantization upgrades as model changes** — run the eval suite before rollout (Ch 17 §11).

## 9. A failure story — the batch job that ate the chat SLO

A bank's self-hosted 70B cluster served both the branch-staff assistant (interactive) and an overnight document-summarization job. The job's start was moved to 9:30 a.m. to finish before a reporting deadline. Each document was 30,000 tokens; dozens of these prompts entered the same replicas as chat traffic. With no chunked prefill and no separate pools, each long prefill stalled decode steps for everyone on that replica. Chat TTFT p95 rose from 0.8 s to 11 s, staff abandoned the assistant, and the incident took two hours to diagnose because dashboards showed GPU utilization at a "healthy" 95%. The fix: separate interactive and batch pools, chunked prefill, admission control with priority classes, and an alert on TTFT p95 per pool. The lesson: **a busy GPU is not a healthy service** — latency SLOs must be watched per workload class.

## 10. Design decisions

- Size from tokens, not users; write assumptions down and test the three most sensitive ones.
- Optimize context length and routing before buying GPUs.
- Use FP8 weights and KV cache by default on GPUs that support it, after eval sign-off; treat INT4 as a measured exception.
- Separate pools per SLO class; enable chunked prefill and prefix caching.
- Put every model — self-hosted or managed — behind one gateway with routing, quotas and telemetry.
- Keep at least two engine/model versions deployable so rollback is instant.

## 11. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Bigger batches | Throughput, lower cost per token | Higher TPOT and TTFT under load |
| Quantization (FP8 → INT4) | Memory and speed | Possible quality loss on hard or multilingual tasks |
| Speculative decoding | Lower latency | Extra draft model, complexity; gains vary with acceptance rate |
| Tensor parallelism | Fits big models, lower latency | Interconnect cost; more GPUs per replica |
| Disaggregated prefill/decode | Stable streaming latency | More components to run and balance |
| Self-hosting | Residency, unit cost at scale | Operations burden, capacity risk |

## 12. Industry implementation

Open serving engines converged on the same core ideas — continuous batching, paged KV memory, prefix reuse, quantization and speculative decoding — and differ in scheduling, hardware support and ecosystem. Large operators increasingly separate prefill and decode, and route requests by prefix to maximize cache hits. Cloud agent platforms present model hosting and agent runtime as separate building blocks — Google Cloud's architecture guidance, for instance, distinguishes the model runtime (fully managed, Cloud Run or GKE) from the agent runtime — which is the same separation this chapter recommends.

## 📅 Current examples (as of Dec 2026)

- **Serving engines:** vLLM, SGLang, NVIDIA TensorRT-LLM (and Triton / Dynamo for orchestration), Hugging Face TGI, llama.cpp for edge and CPU.
- **Accelerators:** NVIDIA H100/H200/B200-class and newer, AMD MI300-series, cloud TPUs and custom chips.
- **Managed open-model hosting:** cloud model gardens and inference providers offering dedicated or serverless endpoints.

## 13. Hands-on lab

1. Serve an open 7–8B model with vLLM on a single GPU (or a hosted notebook). Measure TTFT and TPOT at batch sizes 1, 8, 32 and 64 with a load generator; plot throughput against p95 latency.
2. Turn on prefix caching and replay an agent workload with a long shared system prompt; record the change in prefill tokens and TTFT.
3. Compare BF16 vs FP8 (or INT8) on 50 tasks from your Ch 17 suite: report quality delta and throughput delta.
4. Build the §6 sizing sheet as a spreadsheet with your measured numbers instead of the textbook ones, and find the break-even monthly token volume against a managed API price.

## 14. Architect's take: the banking read

Data residency and RBI's localization expectations (Ch 24) make self-hosted inference a strategic capability for Indian banks, not a hobby. Build it as a shared platform: one GPU fleet, pools per SLO class, a model gateway in front, FinOps attribution per agent (Ch 38), and the same change control and eval gates as any model change. Size it honestly — from tokens, with stated assumptions and sensitivity — and revisit the managed-vs-self-hosted line every quarter, because prices and open-model quality move fast.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. What is our cost per million tokens self-hosted vs managed, at our *actual* utilization?
2. Which workloads must stay inside our boundary, and which could use a managed API?
3. What are the TTFT and TPOT targets per workload, and are we meeting them at peak?
4. How much of our GPU spend is idle capacity?

**Decision cue:** approve GPU purchases only with a sizing sheet that states assumptions and shows how much context reduction and model routing would save first.

## Governance & security lens

Self-hosted inference moves model risk inside the bank: weights are assets to secure (access-controlled storage, integrity checks, licence compliance), serving endpoints are internal services needing authentication and rate limits, and prompts and KV caches contain customer data, so GPU nodes are in scope for data-security controls. Prefix caches shared across tenants must not leak one customer's context into another's — isolate caches per tenant or per data classification. Engine, quantization and driver upgrades are model changes subject to evals and change control. Governing question: **can we show which model build served each decision, and that no tenant's context was reachable from another's?**

## Interview-ready lines

- "Prefill is compute-bound, decode is bandwidth-bound — they're two different machines."
- "Concurrency is usually limited by KV-cache memory, not by the weights."
- "Size from tokens, not users, and say the assumptions out loud."
- "A busy GPU is not a healthy service; watch TTFT p95 per workload class."
- "Shorter context and model routing beat bigger GPUs."

## Interview Questions & Answers

**Q1 [Senior]: What are TTFT and TPOT, and what drives each?**

TTFT, time to first token, is the delay before a response starts streaming; it's driven by queueing and by prefill — processing the prompt, which is compute-bound and grows with prompt length. TPOT, time per output token, is the interval between streamed tokens; it's driven by decode steps, which are memory-bandwidth-bound because every step reads the model weights and the sequence's KV cache. Long prompts hurt TTFT; large batches and long contexts hurt TPOT. Interactive chat cares about both; voice is especially sensitive to TTFT and the first audio chunk.

**Q2 [Senior]: Why does batching reduce cost so much?**

Decode is limited by reading weights from memory. In one step the engine reads the weights once and produces a token for every sequence in the batch, so a batch of 64 produces roughly 64 times the tokens for a modest increase in step time. Continuous batching keeps that batch full by adding new requests and removing finished ones every step. The limit is either KV-cache memory or the latency SLO, since larger batches lengthen each step.

**Q3 [Architect]: How do you estimate GPU memory for serving a 70B model?**

Weights first: parameters times bytes per parameter — about 140 GB at BF16, 70 GB at FP8. Then the KV cache: two times layers times KV heads times head dimension times bytes per element, per token. For a 70B model with grouped-query attention that's about a third of a megabyte per token at 16-bit, so a 4,000-token sequence needs about 1.3 GB. Subtract weights and overhead from total GPU memory, divide the remainder by per-sequence KV, and you have maximum concurrent sequences per replica. Usually that, not weights, is the binding constraint.

**Q4 [Principal]: Size a deployment for 10,000 concurrent users on a 70B model.**

I convert users into tokens first and state the assumptions: a turn every 30 seconds gives about 333 requests per second; 2,000 prompt tokens and 250 output tokens per turn gives about 667,000 prompt and 83,000 output tokens per second. With a 50% prefix-cache hit rate, prefill at roughly 5,700 tokens per second per GPU needs around 60 GPUs; decode at roughly 3,500 tokens per second per two-GPU FP8 replica needs about 24 replicas, or 48 GPUs. I check KV memory against expected concurrent sequences, add about 30% headroom for peaks and failover, and land near 140 GPUs. Then I show sensitivity — halving the prompt or routing easy turns to a small model changes the answer more than any hardware choice — and compare against managed API pricing.

**Q5 [Architect]: When would you self-host rather than use a managed API?**

When data residency or confidentiality requires it, when volume is high and steady enough to keep GPUs well utilized, when latency needs tight control, or when an open model is good enough for a high-volume sub-task such as classification, extraction or ASR. I'd stay on a managed API for spiky or low volume, for tasks that need frontier-model quality, and when the team can't staff GPU operations. In practice a bank is usually hybrid, with both behind one model gateway.

**Q6 [Senior]: What does quantization buy you, and what can go wrong?**

It reduces memory and bandwidth per weight — FP8 halves BF16, INT4 roughly quarters it — so more concurrency fits and decode gets faster. FP8 is usually close to lossless on supported hardware; INT4 can degrade quality, especially on numeric reasoning, long contexts and lower-resource languages. So quantization is a model change: run the eval suite on your own tasks, compare quality and throughput, and gate the rollout like any other model upgrade.

**Q7 [Principal]: Chat latency spikes every morning even though GPU utilization looks healthy. What do you investigate?**

I look for a workload mix problem rather than a capacity problem. Long-prompt jobs sharing replicas with interactive traffic stall decode steps during their prefill, so TTFT and TPOT spike while utilization stays high. I'd check TTFT p95 per workload class, prompt-length distribution over time, queue depth and KV-cache preemptions. The fixes are separate pools per SLO class, chunked prefill, priority-based admission control and per-pool latency alerts — and scheduling batch work outside interactive peaks.

**Q8 [Architect]: How does prefix caching help agent workloads specifically?**

Agents re-send the same large prefix — system prompt, tool schemas, policies — on every step, often thousands of tokens. Prefix caching keeps the KV cache for that shared prefix so later requests skip its prefill, cutting TTFT and prefill compute substantially. To benefit, keep the stable parts of the prompt at the front and byte-identical across calls, route requests with the same prefix to the same replicas, and isolate caches between tenants or data classifications so cached context can't leak across them.
