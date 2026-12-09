# Chapter 16: Agent Observability & Traceability

> Logs say a job ran. Traces say what the agent actually did. Traceability says why this particular output exists, and who is accountable for it. A bad answer without an error looks like success in the logs — this layer exists to show the truth.

> Last verified: 9 Dec 2026 · Ages fastest: OpenTelemetry GenAI convention names and status, vendor tool names, coding-agent telemetry settings. Concepts in the numbered sections are stable; the "Current examples" box is the part to refresh.

## 🟢 Start here: the flight recorder, the dashboard and the logbook

Picture an aircraft. The cockpit dashboard shows whether the engines are healthy right now — that is **monitoring**. The black-box flight recorder captures every control input and instrument reading, so after something strange happens investigators can replay exactly what the plane did — that is **observability**. And the maintenance logbook records which part was replaced, by which engineer, on which date, signed off by whom — so when a part fails you can trace it back to a change and a person. That is **traceability**.

An AI agent needs all three, and the reason is simple: an agent can fail *without any error*. The server is up, the response came back in two seconds, no exception was thrown — and the answer was still wrong, because the agent called the wrong tool, read an outdated document, or quietly looped. Ordinary monitoring sees a healthy system. Only a record of the agent's *decisions* shows the problem.

Three words to carry through the rest of the chapter:

- **Trace** — the full record of one agent run, from the user's request to the final answer.
- **Span** — one step inside that run: one model call, one tool call, one retrieval.
- **Trajectory** — the ordered list of decisions the agent made. It is what you debug, and it is what evals (Ch17) are built from.

![Monitoring answers "is it healthy?", observability answers "what did it do?", traceability answers "why does this output exist, and who is accountable?"](../assets/diagrams/ch16-three-questions.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 6, Ch 7.
- **You will be able to:** instrument agents with OTel GenAI spans and fingerprints; build traceability with a change ledger; observe agents you didn't build; find slice-shaped regressions.
- **Assessment:** complete the lab's two-minute drill and catch the long-idle-session regression from telemetry alone.
- **📦 Required deliverable — Trace dashboard:** OpenTelemetry-instrumented agent with a dashboard showing traces, cost, latency and quality proxies segmented by version, plus a change-ledger annotation. Feeds Project 3.

## 1. Why traditional observability isn't enough

Logs, metrics and APM answer "is the service healthy?" Agents add a failure class those tools cannot see: *the service was healthy and the answer was wrong* — wrong tool, garbage retrieval faithfully summarized, a loop that converged on the wrong goal. You need visibility into the **decision sequence**, not just the request.

Three properties of agents make this harder than ordinary microservices:

1. **Non-determinism.** The same input can take a different path tomorrow. You cannot reproduce a bad run by "just running it again"; you need the recording of the run that actually happened.
2. **The code path is chosen at runtime.** In a normal service the call graph is in the source code. In an agent the model decides which tool to call next, so the call graph only exists in the trace.
3. **Quality is a distribution, not a status code.** "Did it work?" has no 200/500 answer. A 3% drift in tool-selection accuracy is an incident, and nothing in an APM dashboard will show it.

## 2. Why the industry needed it

For two years most teams ran agents with request logs and a cost dashboard. That held until three things happened at once: agents started taking actions (not just answering), runs got long (dozens of steps, sub-agents, hours-long coding sessions), and the system around the model started changing weekly (prompts, tools, models, harness settings). When quality drops in that world, the first question is always "what changed, and which runs did it touch?" — and log lines cannot answer it. The published postmortems of the last two years (§6) all have the same shape: real degradation, contradictory user reports, internal checks that looked fine, and days or weeks spent finding the cause. Observability and traceability are how you shrink that window from weeks to hours.

## 3. The trace model

An agent run is a tree of spans:

```text
TRACE: trace_id=…, user, agent, agent_version, config_fingerprint
└─ invoke_agent  dispute_investigator   (goal, outcome, total tokens / cost / latency)
   ├─ chat               model call #1   (requested model, responded model, tokens in/out, cache-read tokens, finish reason)
   ├─ execute_tool       get_transactions (args*, result size, latency, status)
   ├─ retrieval          policy_index     (query*, top_k, doc ids + versions returned)
   ├─ chat               model call #2 …
   ├─ invoke_agent       exposure_analysis (sub-agent: its own subtree)
   │   ├─ chat …
   │   └─ execute_tool …
   └─ chat               model call #n   (final synthesis)
```

*args masked per data policy. The **trajectory** — the ordered sequence of decisions — is the unit of debugging (and the raw material of Ch17's evals). Seen as a timeline, the same run looks like this:

![A trace waterfall: the agent run is the root bar; model calls, tool calls, retrieval and a sub-agent nest under it on a shared timeline, which makes slow steps, retries and loops visible at a glance.](../assets/diagrams/ch16-trace-waterfall.svg)

Two reading habits make a waterfall useful. First, read **gaps and repeats**, not just long bars: the same tool called four times in a row is a convergence problem even if each call is fast. Second, read **what each model call was given**: the span for model call #2 should tell you which tool results and retrieved documents were in its context (Ch8). "What did the model see?" is the first debugging question, and most teams cannot answer it.

## 3b. Speaking the standard: OpenTelemetry GenAI conventions (status as of Dec 2026)

OpenTelemetry (OTel) is the vendor-neutral way to emit traces, metrics and logs; its **GenAI semantic conventions** name the spans and attributes for model calls and agents so any backend can read them. Use them — but know their real status:

- **Still "Development", not stable.** As of late 2026 every `gen_ai.*` span, metric and attribute is at Development stability, and in June 2026 (v1.42.0) the GenAI conventions moved out of the main semantic-conventions repo into their own repository. Names can still change.
- **Operation names you will see:** `chat` (one inference call), `invoke_agent` / `create_agent` (an agent run / agent setup), `invoke_workflow`, `execute_tool`, `retrieval`, `embeddings`, and memory operations (`create_memory`, `search_memory`, `upsert_memory`).
- **Attributes worth knowing:** `gen_ai.provider.name`, `gen_ai.request.model` *and* `gen_ai.response.model` (they can differ — exactly the silent model-alias drift from Ch24's failure story), `gen_ai.usage.input_tokens` / `output_tokens` plus cache-read and reasoning-token variants, `gen_ai.conversation.id`, `gen_ai.agent.name` / `id` / `version`, `gen_ai.tool.name` / `gen_ai.tool.call.id`.
- **Prompts and responses are not span attributes.** Content goes into a separate event and capture is opt-in per instrumentation library, precisely because content often contains personal data. That default suits a bank.

The architect's rules that follow: **pin the instrumentation library version and record which convention version it emits; keep attribute names in one place in your code; and use an OTel Collector `transform` step to map older or vendor-specific names onto `gen_ai.*`** so a convention rename becomes a config change, not a re-instrumentation project.

## 4. What to capture, beyond the obvious

- **Config fingerprints** — hash of system prompt, tool schema versions, model ID *as requested and as served*, harness build, feature flags. Without them you cannot attribute a regression to the change that caused it.
- **Context composition** (Ch8's sections and budgets) — which sections, how many tokens each, which document versions.
- **Tool error rates by tool and by error class** — distinguishes broken integrations from model misuse.
- **Convergence metrics** — turns per run, repeated-action detection (the Ch7 model that listed a directory forty times shows up here first).
- **Cache behavior** — cache-read tokens as a share of input tokens, per session. A sudden drop means either a cost leak or a harness bug that is discarding context it should keep (§6).
- **Long-session events** — context compaction/summarization, memory writes, sub-agent spawns. Long coding and research sessions fail differently from short chats.
- **Cost attribution** — per run, per user, per agent, per *step type*; the ratio "tokens spent on retries and wandering vs productive path" is your harness-quality KPI.
- **Outcome signal** — explicit (thumbs, task completion) or proxy (user rephrased, escalated to human, reverted the agent's change). Traces without outcomes can't become evals.

## 4b. Instrumentation, visualized

```python
from opentelemetry import trace
tracer = trace.get_tracer("bank.agents", "2.3.0")         # pin + version your instrumentation

FP = fingerprint(SYSTEM_PROMPT, TOOL_SCHEMAS_V, HARNESS_BUILD, FLAGS)  # attribution key

def run_job(job_id, goal, user):
    with tracer.start_as_current_span("invoke_agent dispute_investigator") as root:
        root.set_attributes({"gen_ai.operation.name": "invoke_agent",
                             "gen_ai.agent.name": "dispute_investigator",
                             "gen_ai.agent.version": AGENT_VERSION,
                             "app.config_fingerprint": FP, "app.job_id": job_id})
        while not done:
            with tracer.start_as_current_span(f"chat {MODEL_ID}") as s:
                reply = llm(ctx, tools=tools)
                s.set_attributes({"gen_ai.request.model": MODEL_ID,
                                  "gen_ai.response.model": reply.model,     # catches alias drift
                                  "gen_ai.usage.input_tokens": reply.usage.input,
                                  "gen_ai.usage.output_tokens": reply.usage.output,
                                  "app.context.sections": ctx.section_token_counts()})
            for call in reply.tool_calls:
                with tracer.start_as_current_span(f"execute_tool {call.name}") as t:
                    t.set_attributes({"gen_ai.tool.name": call.name,
                                      "app.tool.args_masked": mask_pii(call.args)})
                    result = execute(call)                       # status + result size recorded
        root.set_attribute("app.outcome", outcome)
    provider.force_flush()                                       # background worker: flush or lose it
```

Every attribute answers a future question: what did it see, what did it choose, what did it cost, and which version of the system made the choice?

## 5. Traceability: why does this output exist, and who is accountable?

Observability answers "what happened in this run?" Traceability answers a regulator's or an incident commander's question: **"Why did the system produce *this* output, and which change, data and approval made that possible?"** It is a chain you must be able to walk in both directions:

![The traceability chain: an output links back to the decision, the context the model saw, the sources and tool results, the exact configuration version, the change that introduced that configuration, and the human who approved the change.](../assets/diagrams/ch16-traceability-chain.svg)

Walking it **backwards** explains one bad output ("this fee waiver came from policy doc v7 retrieved at 10:42, reasoned over by config `fp:9c1e`, introduced by change CHG-2291, approved by the model-risk reviewer"). Walking it **forwards** answers the blast-radius question during an incident ("change CHG-2291 shipped at 14:00 — show me every run and every customer it touched"). Four building blocks make the chain real:

1. **A change ledger.** Every change to the system around the model — prompt, tool schema, model version or alias target, harness setting (reasoning effort, context policy, caching), retrieval index rebuild, feature flag — is a versioned event with an ID, an author, an approver and a timestamp, and the config fingerprint it produces. If a change can alter outputs, it goes in the ledger, including changes made "only for latency" or "only for UI". The ledger is what Ch29's diagnosis step bisects.

   ```yaml
   change_id: CHG-2291
   kind: harness_setting            # prompt | tool_schema | model | harness_setting | index | flag
   diff: {reasoning_effort: high -> medium}
   reason: "reduce p95 latency in UI"
   scope: {agents: [dispute_investigator], traffic: "100%"}
   produces_fingerprint: fp:9c1e
   author: platform-team   approver: model-risk   shipped_at: 2026-11-04T14:00+05:30
   rollback: "set reasoning_effort=high (no data migration)"
   ```

2. **Decision records for consequential actions.** For anything above read-only on Ch20's autonomy ladder, persist a compact record: output, the evidence it cited (document IDs *and versions*, tool-call IDs), the fingerprint, the human approver if any. It is the audit trail and the replay seed in one.
3. **Replayability.** Record tool responses and retrieved documents alongside the trace, so a past run can be re-executed against the old and the new configuration with the world held constant. Without recorded tool responses, "replay" just re-runs against today's data and proves nothing.
4. **Tamper evidence.** Traces that serve as audit records go to append-only storage, with a hash chain or object-lock so you can show a record was not edited after the fact (Governance lens below).

For **coding agents**, traceability extends into the codebase: commits and pull requests that an agent authored should say so (co-author trailers, a link to the session that produced them), pass the same branch protection and review rules as human changes, and carry the session's trace ID — so a production defect can be walked back to the agent session, the prompt that drove it, and the reviewer who approved the merge (Ch31).

## 6. A failure story — six weeks of "it feels worse"

This one is real and public. Between March and April 2026, users of Anthropic's Claude Code reported that quality had dropped — but the reports were inconsistent: some users saw it, others didn't, and symptoms varied by time and feature. Anthropic's postmortem (23 April 2026) traced it to **three separate product-layer changes, none of them to the model or the API**:

- **4 March** — the default reasoning effort was lowered from high to medium to reduce latency that made the UI look frozen. Reverted 7 April.
- **26 March** — a change meant to clear old reasoning history *once*, after a session had sat idle for over an hour, instead cleared it on *every* turn for the rest of that session. The agent seemed forgetful and repetitive, and cache misses burned usage faster. Fixed 10 April.
- **16 April** — a system-prompt instruction to reduce verbosity, combined with other prompt changes, hurt coding quality. Reverted 20 April.

Why was it so hard to see? Each change hit a different slice of traffic on a different schedule, so the sum looked like vague, inconsistent decline. Internal usage and evals did not reproduce the problems at first. The caching bug only appeared in stale (long-idle) sessions, two unrelated experiments masked it in most sessions, and it passed code review, unit and end-to-end tests and dogfooding. Finding its root cause took more than a week.

Notice what this chapter's techniques would have been looking at. A **change ledger** with harness settings and prompt lines as first-class changes puts all three on one timeline. **Segmenting quality and cost metrics by client build and by session age** isolates "long-idle sessions on build X" — exactly where the caching bug lived. **Cache-read share of input tokens per session** would drop sharply in affected sessions. And **user-signal telemetry** ("you already did that", repeated tool calls, reverts) is the quality signal that leads evals, not lags them. An earlier Anthropic postmortem (September 2025, three infrastructure bugs) adds the uncomfortable trade-off: strict privacy practices made investigating user reports harder — which is why §8's "mask by default, gated audited unmasking" design matters. Nothing here is a criticism of one company; it is the shape every agent operator will meet, published in unusual detail. Anthropic's own follow-ups — per-model eval suites on every system-prompt change, soak periods and gradual rollout for changes that may trade off intelligence, and staff using the exact public build — are Ch17 and Ch29 practices.

## 7. Observing agents you didn't build

A bank will run agents it did not write: coding agents (Claude Code, Codex, Copilot) on developer machines and in CI, vendor agents inside SaaS products, agents behind partner APIs. You cannot add spans to their code, so observability moves to three places you *do* control:

1. **Native telemetry export.** Major coding agents now emit OpenTelemetry themselves — tokens, per-turn latency, tool calls, API requests and approval decisions. Your job is configuration: point them at **your** collector (not straight at a SaaS dashboard), enable traces where supported, and keep prompt-content capture off unless policy allows it.
2. **Identity and org context as resource attributes.** Stamp every signal with user, team, cost centre and environment at the source or at a gateway, so dashboards can answer "which team's agents are spending, failing or being denied?" without joining HR data later.
3. **A gateway and hooks as control points.** A model gateway (Ch21) sees every model call regardless of client; agent **hooks** (pre/post tool-use callbacks most coding agents now offer) let you log, and block, specific actions — e.g., any command touching a production hostname. Hooks are your governance telemetry: they describe policy decisions, while the agent's own telemetry describes its internals.

```bash
# Example: route a coding agent's native telemetry to the bank's own collector (Claude Code)
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=otlp OTEL_LOGS_EXPORTER=otlp
export OTEL_EXPORTER_OTLP_ENDPOINT=https://otel-collector.internal.bank:4318
export OTEL_RESOURCE_ATTRIBUTES="team.id=payments,cost_center=CC-4417,env=dev"
# traces for interactions, model requests and tool calls are a beta opt-in in current versions
```

Push these through **managed settings**, not developer goodwill — a telemetry setting each engineer can switch off is not a control (Ch31).

## 8. From traces to operations

Wire the layers in dependency order (Ch7's lesson: alarm patterns must match what logs actually emit):

![The telemetry pipeline: instrumented agents and vendor agents send OTel signals to a collector that redacts, samples and enriches; it fans out to an LLM trace store, the existing APM, and an append-only audit store; each audience reads the view it needs.](../assets/diagrams/ch16-pipeline.svg)

1. Structured logs with job_id/trace_id — cross-container correlation.
2. Metrics + alarms on rates: error rate, p95 latency, cost per run, queue depth, *convergence-failure* rate, cache-read share, and quality proxies (rephrase rate, revert rate, escalation rate). Include budget alarms — agent stacks spend quietly.
3. **Segment everything** by agent version, config fingerprint, model as served, client build and cohort. A fleet-wide average hides a broken slice; most real agent regressions are slice-shaped.
4. **Annotate dashboards with the change ledger**, so every graph shows when prompts, models and settings changed.
5. Traces for the "why" behind every alarm; decision records for the "who and on what basis".
6. Dashboards per audience: SRE (health), product (outcomes, cost), risk (policy events, HITL rates — Ch20), engineering leadership (coding-agent adoption, cost and denials).

7. **Compute SLIs from the same pipeline**: availability and latency from spans; task success, correct tool execution, grounded-answer rate and incorrect-action rate from sampled, graded traces and from outcome events (reversals, complaints) joined back to the trace ID. Ch 18 §5c defines the SLOs and error budgets these feed — an agent can be up, fast and wrong, so correctness needs its own indicators.

And the meta-rule: **verify observability with a real job** — an unverified trace pipeline is worse than none because you'll trust it (Ch7).

## 9. Design decisions

- **One pipeline, many views.** A single OTel collector tier fans out to an LLM-aware trace store, existing APM, and an append-only audit store. Building separate pipelines for "debugging" and "audit" guarantees they disagree on the day it matters.
- **Redact at the source or collector, never at the dashboard.** Masking in the UI means raw PII is already stored. Content capture is opt-in by data class.
- **Asymmetric sampling.** Sample successes; keep every failure, every HITL-touched run, every run on a canary or newly changed config, and every run that touched money.
- **Fingerprint everything that can change outputs**, including settings owned by "non-AI" teams (UI latency tuning, caching, feature flags) — the §6 story was three such changes.
- **Self-host the trace store for regulated data** (data residency, RBI localization — Ch24), or use a vendor only behind redaction.
- **Treat traceability as a product requirement**, not an engineering nicety: decision records and the change ledger have owners, retention rules and access controls like any record system.

## 10. Trade-offs

| Choice | Buys you | Costs you |
|---|---|---|
| Full prompt/response capture | Fast debugging; easy eval mining | Privacy exposure; storage; legal discovery surface |
| Metadata-only capture | Low risk, cheap | Slow investigations (§6's privacy-vs-debuggability tension) |
| Head sampling (decide at start) | Simple, cheap | Drops the rare failing runs you most need |
| Tail sampling (decide after outcome) | Keeps failures and outliers | Collector must buffer whole traces; more infra |
| Synchronous export | Nothing lost on crash | Adds latency to the agent loop |
| Batched async export | No user-facing latency | Must flush explicitly in workers (Ch7) or lose traces |
| Vendor SaaS backend | Fast to adopt, rich UI | Residency, lock-in, cost at volume |
| Self-hosted backend | Residency, control | You run it, upgrade it, secure it |

Full prompt/response capture is invaluable for debugging and radioactive for privacy — decide retention and masking per data class, not globally (in banking: mask by default, unmasked access gated and audited).

## 11. Industry implementation

The stack has consolidated: OTel GenAI conventions as the wire format (pinned, because they are still moving); LangSmith, Langfuse (self-hostable — relevant for data residency) and Arize Phoenix as LLM-native backends; traditional APM vendors ingesting `gen_ai.*` spans alongside service traces rather than being replaced. Cloud and APM vendors now ship ready-made dashboards for coding-agent telemetry, which tells you where enterprise demand moved in 2026: from "observe the agent we built" to "observe every agent our people use". The differentiator among mature teams is not tooling but *discipline*: fingerprinting configs, keeping a change ledger, segmenting by slice, capturing outcomes, and closing the loop into evals.

## 📅 Current examples (as of Dec 2026)

- **Wire format:** OpenTelemetry GenAI semantic conventions (Development status; separate `semantic-conventions-genai` repo since v1.42.0, June 2026).
- **LLM-native trace stores:** Langfuse (open source, self-hostable), LangSmith, Arize Phoenix, Braintrust.
- **APM with GenAI support:** Datadog (ingests OTel GenAI conventions v1.37+), Dynatrace, Grafana/Tempo, New Relic.
- **Coding-agent dashboards:** AWS CloudWatch Coding Agent Insights (Claude Code, Codex, Copilot), Dynatrace AI coding-agent monitoring; open-source hook-based exporters for several agent CLIs.
- **Native agent telemetry:** Claude Code / Claude Agent SDK (metrics and logs; traces in beta), OpenAI Codex CLI, GitHub Copilot.

Refresh this box quarterly; the concepts above do not depend on any of these names.

## 12. Hands-on lab (Portfolio Project 3 core)

**Stage 1 — Instrument.** Instrument the banking agent end-to-end with OTel: `invoke_agent`, `chat`, `execute_tool` and `retrieval` spans, config fingerprints, requested vs served model, cache-read tokens, convergence metrics, a self-hosted Langfuse backend behind an OTel collector that redacts PII.

**Stage 2 — The two-minute drill.** Build the "why did job X fail?" workflow: alarm → trace → offending span → context composition in under two minutes. Inject three faults (broken tool, poisoned retrieval, non-converging prompt) and show each is *diagnosable from telemetry alone*, no code reading.

**Stage 3 — Traceability.** Add the change ledger (a YAML file per change, CI writes the fingerprint) and decision records for any action above read-only. Demonstrate both directions: from one bad output back to the approving change, and from one change forward to every affected run.

**Stage 4 — The slice-shaped regression (deliberate break).** Recreate §6's hardest pattern: ship a harness change that only misbehaves in sessions idle for more than an hour (e.g., drop prior tool results from context after idle). Show that the fleet-wide quality and cost graphs barely move, then show the same metrics **segmented by session age and build** exposing it clearly. Write the alert that would have paged.

**Stage 5 — An agent you didn't build.** Route a coding agent's native telemetry to the same collector with team and cost-centre attributes; build one dashboard showing spend, tool denials and approval rates by team.

## 13. Architect's take: the banking read

Observability is where three bank obligations converge: **operations** (SLOs for agent services like any other), **audit** (the trace *is* the record of what the AI did on whose behalf — retention per record-keeping rules), and **model risk** (Ch20's monitoring requirements need exactly these signals: drift in convergence, tool errors, outcome rates). Traceability adds a fourth: **change management** — a bank already requires every production change to be approved and reversible; the change ledger simply refuses to exempt prompts, model aliases and harness settings from that rule. Design one telemetry pipeline that serves all four, with access controls per audience — build it once, defend it four times. And extend it to the agents the bank *buys*: a developer's coding agent touching core-banking code is in scope for the same questions.

## 🧭 Lead it: for managers and leaders

**What to ask your team:**
1. If a customer disputes an AI-assisted decision from last month, how long does it take to show exactly what the agent saw, did and why — minutes, days, or never?
2. Is every prompt, model, tool and setting change recorded and approved like a code change? Who approved the last one?
3. Can we see quality and cost **per agent version and per team**, not just as one average?
4. Which agents do our people use that we did not build (coding agents, SaaS agents), and do we receive their telemetry?
5. Who can read raw customer prompts in our traces, and is every such read logged?

**Five numbers worth a monthly look:** cost per successful task; convergence-failure rate; escalation/revert rate (a quality proxy); time from alert to root cause; share of production changes with a ledger entry (target: 100%).

**Cost and staffing reality:** telemetry storage is usually small next to model spend — the expensive failure is *not* having it during an incident. Budget one platform team to own the pipeline for all agents rather than each product team building its own.

**Decision checklist before approving an agent for production:** traces flowing and verified with a real job · change ledger in place · PII masking on by default · dashboards per audience · on-call runbook links alerts to traces (Ch29).

## Governance & security lens

Telemetry is double-edged: the trace is the audit record regulators expect *and* a concentrated store of customer data. Controls: PII masking by default with gated, audited unmasked access; retention per record-keeping rules (traces of financial decisions keep longer than debug logs); access tiered by audience (SRE sees health, risk sees policy events, few see raw prompts); and integrity — an audit trail that engineers can edit isn't one, so audit-grade traces and decision records go to append-only, hash-chained or object-locked storage. The change ledger is itself a control: a change that bypasses it is a policy breach, not a shortcut. For vendor and coding agents, telemetry endpoints and content-capture settings are enforced centrally, never left to each user. Governing questions: **who can read raw traces, how long do we keep them, can we prove a trace wasn't altered — and can we name the approved change behind any output?** Observability that fails these questions turns your best control into your largest leak.

## Interview-ready lines

- "Agents add a failure class APM can't see: healthy service, wrong answer."
- "The trajectory is the unit of debugging; the trace is the audit record; the change ledger is the explanation."
- "No config fingerprints, no regression attribution."
- "Sample successes, keep every failure — agents break in the tail."
- "Most agent regressions are slice-shaped; a fleet-wide average is where they hide."
- "If a setting can change outputs, it's a model change — whoever owns it."
- "Requested model and served model are two different attributes for a reason."

## Interview Questions & Answers

**Q1: Why can't you just observe an AI agent the way you observe a normal microservice with your existing APM stack?**

Traditional APM answers "is the service healthy?" — uptime, latency, error rate. Agents introduce a failure mode APM is structurally blind to: the service returns 200, latency is fine, no exception is thrown, and the answer is still wrong — the wrong tool was called, retrieval returned garbage that got faithfully summarized, or the agent looped and converged on the wrong goal. None of that trips a traditional alarm because nothing "failed" in the infrastructure sense. You need visibility into the decision sequence itself — what the model saw, what it chose, and why — not just the request/response envelope, which is why agent traces model the run as a tree of spans (LLM calls, tool calls, sub-agents) rather than a single log line.

**Q2: What's the difference between a trace and a span in an agent observability pipeline, and what should a well-instrumented banking agent actually capture at each level?**

A trace is the whole job — one job_id tied to a user, an agent, and a version — and a span is one decision inside it: an llm_call, a tool_call, or a sub_agent invocation, each nested under an outer agent_run span. The agent_run span carries the goal, outcome, and total tokens/cost/latency; each llm_call span carries the model ID, a prompt fingerprint, and tokens in/out; each tool_call span carries the tool name, masked arguments, result size, latency, and status; and a sub_agent span (say, an exposure-analysis specialist) carries its own full subtree so its internal reasoning is inspectable on its own. The ordered sequence across all of these — the trajectory — is the actual unit you debug, and it's also the raw material that feeds evals later, so span granularity isn't a nice-to-have, it's what makes both debugging and eval-building possible.

**Q3: A customer complains about a bad outcome, but when you go to pull the trace for that job, it's missing. What do you do?**

First fall back to structured logs keyed by job_id/trace_id — that layer sits below tracing in the dependency stack and should survive even when the richer trace didn't. Then check whether the run was actually flushed: if tracing ran in a background worker, an unflushed buffer means a finished job's trace simply never got sent, which is a known failure mode, not a mystery. Next, check the sampling policy — if outcome capture classified this run as a "success" (no error, no escalation) it may have been sampled at a lower rate, which exposes a real gap: a run can look like a success in cheap signals while still being a bad answer to the customer, so it gets under-sampled precisely when you need it most. The fix isn't just retrying harder on this one job — it's alarming on trace-completeness itself, and treating "outcome disputed but full trace unavailable" as its own alert category going forward.

**Q4: Your convergence-failure rate alarm fires. Walk me through what happens after that, downstream.**

You go alarm → trace → offending span → context composition, which is the exact workflow the observability pipeline needs to support in under a couple of minutes, not hours. Inside the trace you're looking for a repeated-action pattern — the same signature as an agent listing a directory forty times — and you cross-check the prompt fingerprint against the last known-good version to see whether a recent system-prompt, tool-schema, or model change is the actual cause, since without that fingerprint you can't attribute a regression to anything. Once you've found the offending span, the fix is usually a stop condition, a tool description change, or a budget cap, but the loop doesn't close until that trajectory is fed back as a labeled failing case into evals so the same regression can't silently reappear next release. If the run touched a live customer decision, it also routes into HITL review and the audit retention path, because a convergence failure on a real account isn't just an engineering bug, it's a record.

**Q5: What are the cost trade-offs of full tracing and prompt/response capture, and how do you keep costs under control without losing your ability to debug?**

Full capture is invaluable for debugging and expensive at volume — storing every prompt and response for every run adds real storage cost, and synchronous tracing adds latency on the request path if you don't batch and flush asynchronously. The lever that actually works is asymmetric sampling: sample successes, but keep every failure and every HITL-touched run in full, because agents break in the tail and that's exactly the data a uniform sampling rate would throw away. On top of that, tiering retention — hot, uncompressed traces for recent runs and summarized or compressed payloads for older ones, bounded by record-keeping minimums rather than engineering convenience — controls storage cost without breaking the audit obligation. The real cost KPI, though, isn't storage spend at all — it's the ratio of tokens spent on retries and wandering versus the productive path, because a harness that wanders is burning far more money in inference than any tracing pipeline ever will.

**Q6: Trace stores end up holding full prompts and tool arguments, which in a bank means customer PII and financial data. What's the security exposure, and how do you mitigate it?**

A trace store is a concentrated pool of exactly the data a bank is most obligated to protect — account numbers, transaction details, and customer context can all show up inside system prompts, tool arguments, and model outputs, sitting in one place that's queryable across every agent and every customer. The mitigation starts at capture time, not after the fact: mask PII by default in the instrumentation itself, with unmasked access gated behind explicit approval and logged when it's used, so "who saw raw customer data and why" is always answerable. Retention has to follow the data's actual sensitivity class rather than one blanket policy — a trace behind a financial decision keeps longer than a debug-only trace — and the store needs integrity guarantees, because an audit trail that engineers can quietly edit isn't an audit trail. Self-hosting the backend (a Langfuse-class deployment rather than a SaaS default) also matters here, since it keeps that concentrated customer data inside the bank's own data-residency boundary instead of a third party's.

**Q7: Beyond after-the-fact debugging, how does observability function as a guardrail — a live safety control rather than a forensic tool?**

The same span-level signals that make postmortems possible also arm real-time circuit breakers. Convergence-failure rate and repeated-action detection catch a degenerate loop while it's happening, not after a customer already saw the bad output; tool-error-rate-by-class alarms catch a broken integration before its garbage results get faithfully summarized into a wrong answer; and budget alarms cap runaway spend on a job that's wandering rather than letting it burn silently, which agent stacks are prone to do. Observability also gates rollout decisions directly — you can canary a new prompt or model version and watch its convergence and outcome metrics before widening exposure, turning telemetry into a pre-release control rather than a post-incident one. So the guardrail value isn't a separate system bolted on top of tracing — it's the same instrumentation, read on a shorter time horizon.

**Q8: Who should actually be allowed to read raw trace data at a bank, and how do you design that access control?**

Access needs to be tiered by audience rather than granted uniformly: SRE sees health signals, product sees outcomes and cost, risk and compliance see policy events and HITL rates, and only a small, explicitly audited group ever sees raw, unmasked prompts and responses — least privilege applied to telemetry the same way it's applied to production data, because in this case it effectively is production data. That access should be role-based with time-boxed elevation rather than standing permissions, and every unmasked read should itself be logged, since the trace store aggregates data across every customer and every agent in one place, making it a higher-value target than any single transactional system it's watching. It's also worth distinguishing narrow, ticket-linked access — "let me see job_id X to debug this complaint" — from bulk export, which should be the exception that requires its own sign-off, not a routine capability anyone with dashboard access has by default.

**Q9: How do you set up alerting, on-call, and dashboards for an agent in production so that when something fires, people actually trust it?**

Wire the layers in dependency order: structured logs with job_id/trace_id for cross-container correlation first, then metrics and alarms on rates — error rate, p95 latency, cost per run, queue depth, and specifically convergence-failure rate, plus budget alarms, since agent stacks spend quietly in ways a traditional service doesn't — then traces to explain the "why" behind any alarm, then dashboards split per audience so SRE, product, and risk each see what's relevant to them instead of one undifferentiated view. The step teams skip is verifying the pipeline against a real job before trusting it — an alarm pattern that doesn't actually match what your logs emit, or a trace pipeline nobody has fired end-to-end, is worse than having none at all, because you'll trust it right up until the moment it matters. The operational bar worth holding on-call to is going from alarm to the offending span to what the model actually saw in under two minutes — if that takes longer, the dashboards are decoration, not tooling.

**Q10: Design the observability setup for a banking agent that runs credit exposure analysis through a sub-agent — what do you instrument, and why?**

Start with an outer agent_run span carrying the overall goal, outcome, and rolled-up cost/latency, then llm_call spans underneath each carrying a prompt fingerprint — a hash of the system prompt, tool schema version, and model ID — so any regression in exposure calculations can be attributed to the exact config change that caused it. Wrap each data pull, such as get_transactions, in a tool_call span with masked arguments and explicit status so a bad answer can be traced back to broken retrieval rather than model misuse, and give the exposure-analysis sub-agent its own full span subtree so its internal reasoning is inspectable independently of the parent job, including its own convergence metrics to catch a specialist looping on its own. Emit all of this via OTel GenAI conventions into a self-hosted backend for data residency, mask PII by default with gated and audited unmasked access, and apply sampling asymmetrically — sample successful exposure runs, but keep every failure and every human-reviewed run in full, because a credit decision is exactly the kind of record that has to survive intact for audit, not just for debugging.

**Q11: Walk me through how you'd debug a production agent failure end to end, from the moment an alert fires to identifying root cause.**

The alarm — say, a convergence-failure spike or a cost-per-run budget breach — gives you the job_id, which you use to pull the trace_id from structured logs and open the span tree in the trace backend. From there you check the prompt fingerprint against the last known-good version to rule a recent config or model change in or out, then look at context composition to answer "what did the model actually see," because that's usually the first real debugging question and most teams can't answer it without this step. You then isolate the offending span and classify it into one of a small number of fault families — a broken tool integration, poisoned retrieval that got faithfully summarized, or a genuinely non-converging prompt causing a loop — each of which has a distinct fix and a distinct owner. The bar this course holds that workflow to is doing it in under two minutes with no code reading, which is a deliberately concrete test of whether the telemetry is actually diagnostic or just decorative.

**Q12: What is the difference between observability and traceability for an agent platform, and why would a bank need both?**

Observability answers "what happened inside this run?" — the spans, the tool calls, what the model saw, what it cost. Traceability answers "why does this output exist, and who is accountable for it?" — it links an output back through the decision, the context and sources, the exact configuration version, the change that introduced that configuration, and the human who approved the change, and it works forwards too, from one change to every run and customer it affected. A bank needs both because the questions come from different people: an SRE debugging a convergence spike needs observability, while a model-risk reviewer, an internal auditor or a regulator asking "how did this fee waiver get approved?" needs traceability. The practical building blocks of traceability are a change ledger covering prompts, models, tool schemas and harness settings, decision records for consequential actions, recorded tool responses for replay, and tamper-evident storage — none of which a standard tracing tool gives you by default.

**Q13: Your bank's developers start using a vendor coding agent. You can't instrument its code. How do you observe and govern it?**

Move the control points to what you own. First, enable the agent's native OpenTelemetry export and point it at the bank's own collector — not straight to a SaaS dashboard — with content capture off unless policy allows it. Second, stamp identity and organizational context (user, team, cost centre, environment) as resource attributes so every metric can be sliced by who used the agent and where. Third, use a model gateway and the agent's hooks as enforcement and logging points: the gateway sees every model call, and pre-tool-use hooks can log and block specific actions such as commands touching production hosts. Finally, enforce all of these through centrally managed settings rather than per-developer configuration, because a control each engineer can switch off is not a control. The resulting dashboard answers spend, approval and denial rates, and tool usage per team — and feeds the same incident runbooks as the bank's own agents.

**Q14: Quality complaints are rising but every dashboard looks normal and your evals pass. What do you do?**

Assume the regression is slice-shaped and the averages are hiding it. Pull the change ledger and lay every prompt, model, tool and harness-setting change of the last few weeks on one timeline — including changes made for latency or UI reasons, which teams often don't think of as model changes. Then segment quality proxies (rephrase, revert and escalation rates), cost and cache-read share by agent version, client build, model as served, session length and session age, and look for the slice that diverges. Read real transcripts from complaining users in that slice rather than trusting aggregate eval scores, because evals built before the change may not cover the condition that triggers it. Anthropic's April 2026 Claude Code postmortem is the public example: three overlapping product-layer changes hit different slices on different schedules, internal evals didn't reproduce them at first, and one bug only appeared in long-idle sessions — exactly the kind of failure that segmentation and a change ledger are built to surface.
