# Chapter 40: The AI System Design Interview — Framework & Graded Question Bank

> Senior AI interviews don't test whether you know what ReAct is. They test whether you can take an ambiguous business problem, turn it into requirements, design something that will survive production and a risk review, size it, and defend what you rejected. This chapter gives you a repeatable framework and a graded bank to practise it.

> Last verified: 9 Dec 2026 · Ages fastest: which topics interviewers emphasize this year. The framework is stable. Questions here are **representative practice questions** drawn from recurring themes in public interview guides and role descriptions — not a database of questions verified as asked by specific companies.

## 🟢 Start here: how to use this chapter

Interviews for AI roles come in three formats:

- **Rapid-fire** — definitions and comparisons ("ReAct vs plan-and-execute?"). Answer in two or three sentences.
- **Deep technical** — internals, debugging and failure analysis ("what happens when the context window is exhausted?"). Answer with mechanism, consequence and fix.
- **System design** — open-ended design ("design an enterprise agent platform for a bank"). Answer with the framework in §1.

Each question below is labelled by level — **Senior AI Engineer**, **AI Architect**, or **Staff / Principal** — and links to the chapter with the depth. Try answering out loud before opening the model answer. A strong answer says *what* you'd do, *why*, what you *rejected*, and *what happens when it fails*.

![The system design framework: clarify requirements, place the workload on the ladder, define non-functional requirements and numbers, sketch the architecture, deep-dive the riskiest components, cover failure modes and security, size and cost it, and close by defending trade-offs and rejected alternatives.](../assets/diagrams/ch40-design-framework.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** the chapters linked from each question; Ch 27 (decisions) and Ch 21 (reference architecture) for system design.
- **You will be able to:** run a 45-minute AI system design interview end to end; answer graded questions at the right depth; defend rejected alternatives.
- **Assessment:** record yourself answering one question per level without notes; score each against the §3 rubric; repeat after a week.

## 1. The system design framework (45 minutes)

| Step | Time | What to do | What interviewers listen for |
|---|---|---|---|
| **1. Clarify** | 3–5 min | Users, channels, actions (read/write/money), data, volume, latency, regulatory constraints | You don't jump to tools |
| **2. Place on the ladder** | 2 min | Workflow, RAG, single agent, multi-agent? (Ch 1, Ch 3, Ch 27) | You can say "this part doesn't need an agent" |
| **3. Non-functionals in numbers** | 3 min | Concurrency, requests/s, p95 latency, availability, cost ceiling, data residency | Concrete numbers, stated assumptions |
| **4. Architecture** | 8–10 min | Experience → orchestration → agents → knowledge → tools/gateway → systems; cross-cutting identity, policy, observability, evals (Ch 21, Ch 36) | Clear components and data flow |
| **5. Deep dives** | 10–15 min | The riskiest parts: tool safety, retrieval quality, state and durability, model serving | Depth where it matters, not everywhere |
| **6. Failure and security** | 5 min | Failure modes (Ch 25), containment (Ch 29), threat model (Ch 37), autonomy levels (Ch 20) | You design for things going wrong |
| **7. Sizing and cost** | 5 min | Tokens/s, GPUs or API spend, cost per successful task (Ch 32, Ch 38) | Back-of-envelope with assumptions |
| **8. Defend** | 3–5 min | Trade-offs, rejected alternatives, what you'd do in v2 | Judgement and honesty about limits |

## 2. Answer patterns

- **Lead with the decision, then the reason**: "I'd use a deterministic workflow with one model step, because the steps are known and the action moves money."
- **Name the rejected alternative**: "I considered multi-agent and rejected it because…"
- **Always cover failure**: "If the tool times out, the idempotency key means the retry returns the original job."
- **Use numbers with assumptions**: "At a turn every 30 seconds, that's ~333 requests/s."
- **Tie to governance in regulated contexts**: autonomy per action, audit trail, policy outside the model.

## 3. Scoring rubric (use it on yourself)

| Dimension | 1 — weak | 3 — solid | 5 — principal-level |
|---|---|---|---|
| Requirements | Jumps to tools | Asks key questions | Turns ambiguity into numbers and constraints |
| Architecture | Framework names | Clear components | Clear components + justified boundaries |
| Trade-offs | None | Mentions some | Explicit rejected alternatives with reasons |
| Failure & safety | Ignored | Retries, fallbacks | Containment, policy, autonomy, blast radius |
| Quantitative | None | Rough numbers | Sizing with stated, sensitivity-tested assumptions |
| Communication | Rambling | Structured | Structured, adapts depth to the interviewer |

## 4. Level 1 — Senior AI Engineer (implementation)

**L1.1 [Senior] What is the difference between an LLM workflow and an autonomous agent?** (Ch 1, Ch 3)

<details markdown="1"><summary>Model answer</summary>

In a workflow, code defines the steps and calls the model at fixed points; in an agent, the model decides the next step in a loop with tools. Workflows are cheaper, more predictable and easier to govern; agents handle tasks whose path depends on what's found. In production I start with a workflow and add agentic decision-making only where the path genuinely varies — often a workflow with one agentic step.

</details>

**L1.2 [Senior] Explain the ReAct architecture.** (Ch 2, Ch 3)

<details markdown="1"><summary>Model answer</summary>

ReAct interleaves reasoning and acting: each turn the model reasons over the goal and observations so far, picks an action (usually a tool call), observes the result, and repeats until it decides it's done. It's flexible for investigative tasks because each observation steers the next step. Its weaknesses are wandering and no reviewable plan, so it needs step limits, stop criteria and good tools.

</details>

**L1.3 [Senior] How does an agent decide which tool to call?** (Ch 13)

<details markdown="1"><summary>Model answer</summary>

The model sees tool names, descriptions and input schemas in its context and generates a structured call for the tool that best matches its reasoning about the task. So selection quality depends mostly on tool design: distinct names, one job per tool, precise descriptions with when-to-use and when-not-to-use, and few overlapping tools. For large tool sets, a router or tool search narrows the candidates first. I measure tool-selection accuracy on a labeled set (Ch 33).

</details>

**L1.4 [Senior] What happens when a tool returns an invalid response?** (Ch 13, Ch 18, Ch 25)

<details markdown="1"><summary>Model answer</summary>

The harness should validate tool results against a schema before the model sees them. On a retriable error — timeout, rate limit — retry with backoff if the call is idempotent. On a malformed or unexpected result, return an explicit, structured error to the model so it can choose another path, rather than passing garbage or a silent default. Repeated failures trip a circuit breaker and the run degrades gracefully or escalates. Silent defaults are the dangerous case: the agent reasons correctly over a lie.

</details>

**L1.5 [Senior] How do you prevent infinite agent loops?** (Ch 5, Ch 25)

<details markdown="1"><summary>Model answer</summary>

Structurally, not by hoping the model stops: maximum iterations and token or cost budgets in the harness, repeated-action detection, explicit stop criteria, and timeouts per step and per run. Side-effecting tools get their own rate limits so even an undetected loop can't cause repeated harm. Convergence metrics in traces flag loops in production.

</details>

**L1.6 [Senior] How do you implement retries without duplicating actions?** (Ch 6)

<details markdown="1"><summary>Model answer</summary>

Make every write idempotent with an idempotency key — generated once per logical action and passed on every attempt — so the downstream system recognizes a retry and returns the original result. At the job level, the submission API uses the same idea so a client retry returns the existing job. Only retry retriable errors, with backoff and a cap, and checkpoint state so a resumed run doesn't redo completed steps.

</details>

**L1.7 [Senior] What is the difference between short-term and long-term memory?** (Ch 9)

<details markdown="1"><summary>Model answer</summary>

Short-term memory is the current conversation and task state, living in the context window or checkpointed state for the session. Long-term memory persists across sessions — facts, past events, learned procedures — stored externally and retrieved when relevant. Long-term memory needs governance: what may be stored, provenance, expiry and deletion on request, because a wrong memory keeps influencing future interactions.

</details>

**L1.8 [Senior] How does MCP work?** (Ch 14)

<details markdown="1"><summary>Model answer</summary>

MCP is a client–server protocol. An MCP server exposes tools, resources and prompts with schemas; an MCP client inside the agent host connects to it — locally or over HTTP — discovers what it offers, and calls tools on the model's behalf. Messages follow a JSON-RPC style with capability negotiation and authorization for remote servers. The value is integration once per system instead of per agent; in an enterprise I put servers behind a gateway for authentication, authorization and audit.

</details>

**L1.9 [Senior] What happens when the context window is exhausted?** (Ch 8)

<details markdown="1"><summary>Model answer</summary>

Depending on the system, the request fails, older content is truncated, or the harness compacts the history by summarizing. Quality usually degrades well before the hard limit, because models reason worse over long, noisy contexts. The fix is context engineering: budgets per section, compressing tool results, pruning resolved history, summarizing at milestones, isolating sub-tasks in sub-agents with their own contexts, and keeping important facts in state or memory rather than raw history.

</details>

**L1.10 [Senior] How would you implement human approval in LangGraph?** (Ch 4, Ch 20)

<details markdown="1"><summary>Model answer</summary>

Put the approval step at a node boundary before the side-effecting action, use an interrupt to pause the graph, and persist state with a checkpointer. The application shows the pending action — with data from the system of record — to the approver; on approval or rejection, resume the graph from the checkpoint with the decision in state. Add a timeout policy (escalate or fail closed, never auto-approve above low-risk levels) and log who approved what.

</details>

## 5. Level 2 — AI Architect (architecture and decisions)

**L2.1 [Architect] Design an enterprise multi-agent platform for a bank.** (Ch 21, Ch 36, Ch 41)

<details markdown="1"><summary>Model answer</summary>

Clarify channels, actions and risk tiers first. Then a control plane — registry, policy-as-code, identity issuance, lifecycle, budgets — and a data plane deployed in cells by risk: agent runtime with checkpointing, agent gateway, model gateway with routing and pinned versions, tool/MCP gateway with policy evaluated outside the model, governed memory and knowledge services. Cross-cutting: per-agent identities with on-behalf-of delegation, autonomy per action with approvals for money movement, OTel tracing and a change ledger, eval gates, FinOps attribution. Close with failure analysis of each central component and why I'd keep most flows single-agent with tools.

</details>

**L2.2 [Architect] When would you choose a deterministic workflow over an agent?** (Ch 3, Ch 27)

<details markdown="1"><summary>Model answer</summary>

When the steps are known in advance, when actions move money or change records and must be auditable and repeatable, when latency and cost matter, and when regulators or auditors need a predictable process. I'd use model calls inside the workflow for the steps that need language understanding — classification, extraction, drafting — and reserve agentic loops for investigation-style tasks where the next step depends on what was found.

</details>

**L2.3 [Architect] When should you use a single agent versus multiple agents?** (Ch 3, Ch 15)

<details markdown="1"><summary>Model answer</summary>

Default to a single agent with good tools. Move to multiple agents when there's a measured reason: genuinely different tool sets or permissions that shouldn't be combined (separation of duties, Ch 37), context that's too large for one agent and splits cleanly, or parallel sub-tasks with real latency benefit. Every handoff adds cost and a coordination failure mode, so I'd require a comparison against a single-agent baseline.

</details>

**L2.4 [Architect] Design a model gateway supporting multiple LLM providers.** (Ch 24, Ch 36)

<details markdown="1"><summary>Model answer</summary>

A stateless, horizontally scaled service in each cell that exposes one API to agents and routes to providers and self-hosted models by policy: task class, data classification and residency, cost and latency targets. It pins model versions, records requested versus served model, handles fallbacks only to models that passed the same evals, enforces quotas per agent and tenant, redacts or blocks sensitive data for external providers, attributes cost, and emits telemetry. Configuration is cached so it keeps working if the control plane is down.

</details>

**L2.5 [Architect] How would you implement tenant isolation in a shared agent platform?** (Ch 36)

<details markdown="1"><summary>Model answer</summary>

Tier it by risk — logical tenancy for low-risk internal agents, separate pools and secret scopes per business unit, dedicated cells for regulated or external-facing ones — and make isolation cover every shared resource: prefix caches, memory, vector indexes with permission-aware retrieval, queues, logs and traces. Quotas act as bulkheads so one tenant can't exhaust capacity. I'd test isolation by trying to retrieve another tenant's data.

</details>

**L2.6 [Architect] How do you design an agent that runs for 30 minutes without losing state?** (Ch 4, Ch 6, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Asynchronous job submission with a job ID, a queue and workers; the agent as a graph with checkpoints after every node in a durable store; idempotent side effects so resumption never duplicates actions; progress streamed to the client; heartbeats and leases so a crashed worker's job is picked up and resumed; cancellation support; and a durable-execution engine for very long or multi-service flows. Context is managed for long runs through compaction and state rather than ever-growing history.

</details>

**L2.7 [Architect] How do you prevent cascading failures between agents?** (Ch 25, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Bounds and sanity checks at every handoff so downstream agents don't treat upstream output as ground truth; typed contracts; pipeline-level anomaly metrics, not just per-agent ones; blast-radius limits on autonomous batches, releasing work in tranches; circuit breakers and timeouts between services; and kill switches that checkpoint cleanly. The failure that matters most usually lives between agents, where no single span looks broken.

</details>

**L2.8 [Architect] Design an evaluation framework for 100 different agents.** (Ch 17, Ch 33, Ch 36)

<details markdown="1"><summary>Model answer</summary>

A shared evaluation service on the platform: common task, trial and grader abstractions; standard metric libraries per layer (tools, arguments, retrieval, groundedness, outcome); calibrated judges as shared assets with documented agreement; versioned suites per agent built from production traces; CI and release gates wired into deployment; online sampling with the same metric definitions; and evidence stored for model-risk review. Each agent team owns its tasks and thresholds; the platform owns the machinery and calibration.

</details>

**L2.9 [Architect] How would you implement agent identity and tool-level authorization?** (Ch 19, Ch 36, Ch 37)

<details markdown="1"><summary>Model answer</summary>

Every agent is a registered non-human identity with an owner. At runtime it gets short-lived tokens; when acting for a user it uses token exchange so calls carry the user's delegated authority. Tool grants live in the registry; the tool gateway evaluates policy on every call — agent identity, user authority, tool, arguments, context — deterministically and outside the model, and logs the decision. Credentials for downstream systems are brokered, never exposed to the agent.

</details>

**L2.10 [Architect] How would you migrate a prototype agent to a regulated production environment?** (Ch 30, Ch 39)

<details markdown="1"><summary>Model answer</summary>

Register it with an owner and risk tier; lock written acceptance criteria; threat-model it and start access and security reviews immediately; move it onto the platform for identity, gateways, policy and tracing; rebuild evals from production data with intervals and pass^k; run shadow mode with SME review; get tier-appropriate sign-off; launch with a tested runbook and kill switch; and raise autonomy in phases against written exit criteria.

</details>

## 6. Level 3 — Staff / Principal

**L3.1 [Principal] Design an enterprise agent platform supporting 10,000 concurrent sessions.** (Ch 32, Ch 36, Ch 38)

<details markdown="1"><summary>Model answer</summary>

Convert sessions to load: turn rate, tokens per turn, tool calls per turn, session duration. Stateless gateways and runtimes scaled horizontally across cells and zones; session state in a fast store with checkpoints; streaming responses; model capacity sized from tokens per second with prefix caching and routing by difficulty, plus provisioned capacity or self-hosted pools for critical flows; tool backends protected by rate limits and circuit breakers. Admission control and priorities protect customer-facing flows at peak. Then failure analysis per component, cost per successful task, and the sensitivity of the sizing to the assumptions.

</details>

**L3.2 [Principal] How would you support multiple models, multiple clouds and private deployments?** (Ch 24, Ch 32, Ch 36)

<details markdown="1"><summary>Model answer</summary>

Abstract models behind a gateway with a provider-neutral API and routing policy; keep agent logic, policies, registry, evals and telemetry portable — open standards such as OTel, MCP and A2A — so the platform isn't tied to one cloud's agent service. Route by data classification: regulated data to self-hosted or in-region models, others to managed APIs. Keep at least two qualified models per critical task with evals proving equivalence, and treat any model or provider switch as a gated change.

</details>

**L3.3 [Principal] How would you design an autonomous agent with transactional safety?** (Ch 4, Ch 26, Ch 37)

<details markdown="1"><summary>Model answer</summary>

Separate deciding from executing. The agent produces a structured proposal; a deterministic state machine validates it against policy, limits and current system state, then executes through idempotent, transactional APIs. Multi-step operations use sagas with a defined compensation per step; every step is checkpointed and recorded. Autonomy is bounded by amount, segment and velocity, with approval above thresholds, kill switches, and reconciliation jobs that detect any divergence between intended and actual state.

</details>

**L3.4 [Principal] How would you guarantee idempotency in a multi-step financial transaction?** (Ch 6, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Assign a transaction ID at the start and derive a deterministic idempotency key per step from it; every downstream call carries its key and the downstream system stores and enforces it. Persist the step state machine durably; on resume, check each step's recorded outcome before acting, and query downstream state when the outcome is unknown rather than retrying blindly. Use the transactional outbox pattern for events so state changes and messages can't diverge, and reconcile at the end.

</details>

**L3.5 [Principal] How would you recover from partial failures in a distributed multi-agent workflow?** (Ch 26, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Design for it: each service checkpoints its own state, publishes events through an outbox, and defines compensating actions. An orchestrator or saga tracks overall progress; on failure it either retries idempotent steps, resumes from checkpoints, or runs compensations in reverse order. Unknown outcomes trigger state queries, not blind retries. Observability spans the whole workflow so the failure point is visible, and a reconciliation process catches anything the saga missed.

</details>

**L3.6 [Principal] How would you control inference costs across thousands of agents?** (Ch 38)

<details markdown="1"><summary>Model answer</summary>

Attribution for every call at the gateway; cost per successful task on every dashboard and eval report; budgets per agent and business unit with run-rate alerts and per-task caps in the harness. Platform-level levers applied by default: routing by difficulty, prefix caching, context budgets, typed retries, batch processing for non-urgent work, self-hosting for high-volume steady sub-tasks. Showback, then chargeback, and a quarterly review of the top spenders against business value.

</details>

**L3.7 [Principal] How do you measure the reliability of a non-deterministic system?** (Ch 17, Ch 33)

<details markdown="1"><summary>Model answer</summary>

Statistically and per layer. Run tasks multiple times and report pass^k for consistency alongside pass@1, with confidence intervals sized to the decisions you need to make. Measure outcome state, not transcripts. Break reliability down into tool selection, arguments, retrieval and groundedness on the same runs, segment by language, channel and customer type, and combine offline suites with online sampling, user signals and SLOs for latency and availability.

</details>

**L3.8 [Principal] How would you implement policy enforcement outside the LLM?** (Ch 19, Ch 36, Ch 37)

<details markdown="1"><summary>Model answer</summary>

At gateways in the data plane: every tool call, agent-to-agent call and model call passes through a policy engine evaluating policy-as-code — identity, delegated user authority, tool, arguments, data classes, limits, context — deterministically, with decisions logged. Policies are versioned, tested against recorded traffic and rolled out cell by cell; the data plane caches them and fails closed for writes. Tools themselves are designed so unsafe actions are impossible, so the model's compliance is never the last line of defense.

</details>

**L3.9 [Principal] How would you safely upgrade the underlying model without breaking production?** (Ch 17, Ch 24, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Treat it as a change through the ledger. Pin the current version; run the full eval suite — per agent, with pass^k and intervals — on the new model, including harness and prompt adjustments specific to it; compare cost and latency; run shadow traffic; canary a slice with online evals and user-signal monitoring; then widen gradually with instant rollback by version. Fallback models get the same evaluation. Watch for silent alias changes by recording the served model on every call.

</details>

**L3.10 [Principal] How do you prove that an agent is safe enough to operate autonomously?** (Ch 20, Ch 39)

<details markdown="1"><summary>Model answer</summary>

With accumulated evidence against criteria agreed in advance: evals from production data with intervals and pass^k above threshold; zero forbidden actions in red-teaming and production; shadow-mode agreement with experts; a sustained low override rate at act-with-approval; tested containment, rollback and kill switch; and a threat model with residual risks accepted by the right authority. Autonomy is granted within limits, with sampled QA continuing and automatic step-down triggers.

</details>

## 7. Rapid-fire round (answer in one breath)

| Question | One-line answer |
|---|---|
| RAG vs fine-tuning? | RAG for changing knowledge and citations; fine-tuning for style, format or narrow skills |
| TTFT vs TPOT? | Time to first token (prefill + queue) vs time per output token (decode bandwidth) — Ch 32 |
| pass@k vs pass^k? | Can it ever succeed vs does it always succeed — Ch 17 |
| MCP vs A2A? | Agent-to-tool vs agent-to-agent — Ch 14 |
| State vs memory? | Current task scratchpad vs what persists across sessions — Ch 2, Ch 9 |
| Why policy outside the model? | Models can be manipulated; deterministic policy can't — Ch 37 |
| Groundedness? | Share of answer claims supported by sources — Ch 33 |
| Prefix caching? | Reusing processed prompt prefixes to skip prefill — Ch 32 |
| Shadow mode? | Running on real inputs without acting, compared with humans — Ch 39 |
| Idempotency key? | One key per logical action so retries don't repeat it — Ch 6 |

## 8. Practice plan

- **Week 1–2**: Level 1 questions until each answer takes under a minute; read the linked chapters for any you can't answer.
- **Week 3–4**: Level 2 — one design question a day, 20 minutes, using the framework; score with the rubric.
- **Week 5–6**: Level 3 and the full case studies (Ch 41) in 45-minute mock sessions; defend rejected alternatives (Ch 42).
- **Ongoing**: keep a personal log of questions you were actually asked, noting company, role, level and round — that becomes your own verified interview intelligence, distinct from representative practice questions like these.

## 🧭 Lead it: for managers and leaders

Use this chapter for **hiring**: the framework and rubric work as an interview guide for AI engineers and architects, and the levels map to role expectations. Use the Level 3 questions as **design-review prompts** for your own teams — a team that can answer them for its own system is ready for production scrutiny.

## Governance & security lens

In regulated-industry interviews, governance and security questions are not a separate round; they're how interviewers test seniority. Every design answer should cover identity and delegation, policy outside the model, autonomy per action, audit and replay, data residency, and incident containment — briefly, but every time.

## Interview-ready lines

- "Lead with the decision, then the reason, then what I rejected."
- "Numbers with assumptions beat adjectives."
- "Every design answer includes how it fails and how we'd contain it."
- "Default to the simplest design that meets the requirements — then justify each addition."
