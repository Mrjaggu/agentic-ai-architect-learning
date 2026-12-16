# Chapter 40: The AI System Design Interview — Framework & Graded Question Bank

> Senior AI interviews don't test whether you know what ReAct is. They test whether you can take an ambiguous business problem, turn it into requirements, design something that will survive production and a risk review, size it, and defend what you rejected. This chapter gives you a repeatable framework and a graded bank to practise it.

> Last verified: 9 Dec 2026 · Ages fastest: which topics interviewers emphasize this year. The framework is stable. Questions here are **representative practice questions** drawn from recurring themes in public interview guides and role descriptions — not a database of questions verified as asked by specific companies.

## 🟢 Start here: how to use this chapter

Answers here come in three depths:

- **Rapid-fire** — definitions and comparisons ("ReAct vs plan-and-execute?"). Answer in two or three sentences.
- **Deep technical** — internals, debugging and failure analysis ("what happens when the context window is exhausted?"). Answer with mechanism, consequence and fix.
- **System design** — open-ended design ("design an enterprise agent platform for a bank"). Answer with the framework in §1.

A full interview loop also has screening, live-build, project deep-dive, architecture-review and leadership rounds — §1b maps all seven formats. The bank now holds **98 graded questions**: 30 core in §4–6, 33 breadth questions on data, ML, cloud, identity, change management and product in §6c, 21 interview-report questions in §6d, 6 workflow-evidence scenarios in §6g, and 8 changed-assumption scenarios in the timed round (§6h). Alongside them are the **architecture review simulations** (§6b), a **live build round** (§6e) and a **project deep-dive simulator** for each portfolio project (§6f). It will grow toward 100–120 over time, but only with questions that meet the same bar: a real decision, a model answer, and a link to the depth.

For every topic, the test this chapter applies is the same: **can you explain it, implement it, debug it, scale it, and defend the decision in front of an interviewer?** The question bank covers explaining and defending; the live build round (§6e) covers implementing; the debugging questions (§6d) and incident chapters cover debugging; the deep dives (§6f) cover all five against your own work.

Each question below is labelled by level — **Senior AI Engineer**, **AI Architect**, or **Staff / Principal** — and links to the chapter with the depth. Try answering out loud before opening the model answer. A strong answer says *what* you'd do, *why*, what you *rejected*, and *what happens when it fails*.

**Question provenance.** Every question carries a second label so you know how much weight to give it:

| Label | Meaning | In this course |
|---|---|---|
| **[Verified — public self-report]** | A first-hand public account of a real interview (candidate or interviewer) that you have read and linked yourself. It means someone publicly reported it, not that the employer confirmed it | None yet; add your own from the interview log (§8b) |
| **[Paraphrased]** | Paraphrased from public interview material, including reports we couldn't re-open to verify | §6d, two §6g scenarios, Ch 22's bank and the "Common phrasing" questions in chapter Q&A sections |
| **[Representative]** | Representative industry practice question, drawn from recurring themes in interview guides, role descriptions and external reviews | Most questions in this chapter |
| **[Original]** | Original architecture challenge written for this course | Scenario questions here, Ch 41 cases, Ch 42 decision challenges |


![The system design framework: clarify requirements, place the workload on the ladder, define non-functional requirements and numbers, sketch the architecture, deep-dive the riskiest components, cover failure modes and security, size and cost it, and close by defending trade-offs and rejected alternatives.](../assets/diagrams/ch40-design-framework.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** the chapters linked from each question; Ch 27 (decisions) and Ch 21 (reference architecture) for system design.
- **You will be able to:** run a 45-minute AI system design interview end to end; answer graded questions at the right depth; defend rejected alternatives.
- **Assessment:** record yourself answering one question per level without notes; score each against the §3 rubric; repeat after a week.
- **📦 Required deliverable — Interview-ready design document:** a written design for one Level 3 question using the §1 framework — requirements, architecture, sizing with sensitivity, failure handling, security and rejected alternatives. Feeds Portfolio.
- **Build it:** Milestone 6 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — bring the deployed service's traces, audit records and evaluation report to Simulation 5.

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

## 1b. The interview formats

The system design round is one of several. Architect and Staff/Principal loops usually contain most of these, and each rewards different preparation.

| Format | What they test | What to prepare | Where in this course |
|---|---|---|---|
| **Technical screening** | Fundamentals, fluency, can you code | Python (async, retries, typing), SQL (joins, window functions, aggregation), APIs, LLM internals (tokens, attention, KV cache, sampling), RAG basics | Ch 0–2, 10, 32; §6c screening questions |
| **Deep technical round** | Depth on one or two areas, debugging under pressure | Inference and GPU math, evaluation statistics, distributed systems failure modes, "this trace shows X — what's wrong?" | Ch 16, 25, 26, 29, 32, 33 |
| **System design** | End-to-end architecture with numbers | The 45-minute framework (§1), capacity sizing with assumptions and sensitivity (Ch 32 §6b), case studies | §1, Ch 21, Ch 41 |
| **Architecture review** | Judgment: defending trade-offs against pushback on cost, security, complexity and evidence | Rejected alternatives for every choice, cost per transaction, risk framing, knowing when to concede | §6b simulations, Ch 27, Ch 42 |
| **Live build / POC** | Building a working prototype in 60–90 minutes with AI coding tools; problem framing; POC vs production | A practised routine: clarify, write tests first, simplest design, measure, explain the production path | §6e |
| **Project deep dive** | Whether you really designed and measured what's on your resume; drilling into every decision | Your own numbers, rejected alternatives, failures and what you'd change, for each project | §6f, the 📦 deliverables |
| **Leadership round** | Strategy, influence, stakeholder management, conflict, ROI | Stories in situation–action–result form with numbers; a business case; how you handled a disagreement and a failure | Ch 39, Ch 43; §6c product questions |

For Staff and Principal roles, the architecture review is usually decisive: interviewers have already assumed you can draw the boxes and want to see whether you can **defend, adapt and concede** under pressure.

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

**L1.1 [Senior] [Representative] What is the difference between an LLM workflow and an autonomous agent?** (Ch 1, Ch 3)

<details markdown="1"><summary>Model answer</summary>

In a workflow, code defines the steps and calls the model at fixed points; in an agent, the model decides the next step in a loop with tools. Workflows are cheaper, more predictable and easier to govern; agents handle tasks whose path depends on what's found. In production I start with a workflow and add agentic decision-making only where the path genuinely varies — often a workflow with one agentic step.

</details>

**L1.2 [Senior] [Representative] Explain the ReAct architecture.** (Ch 2, Ch 3)

<details markdown="1"><summary>Model answer</summary>

ReAct interleaves reasoning and acting: each turn the model reasons over the goal and observations so far, picks an action (usually a tool call), observes the result, and repeats until it decides it's done. It's flexible for investigative tasks because each observation steers the next step. Its weaknesses are wandering and no reviewable plan, so it needs step limits, stop criteria and good tools.

</details>

**L1.3 [Senior] [Representative] How does an agent decide which tool to call?** (Ch 13)

<details markdown="1"><summary>Model answer</summary>

The model sees tool names, descriptions and input schemas in its context and generates a structured call for the tool that best matches its reasoning about the task. So selection quality depends mostly on tool design: distinct names, one job per tool, precise descriptions with when-to-use and when-not-to-use, and few overlapping tools. For large tool sets, a router or tool search narrows the candidates first. I measure tool-selection accuracy on a labeled set (Ch 33).

</details>

**L1.4 [Senior] [Representative] What happens when a tool returns an invalid response?** (Ch 13, Ch 18, Ch 25)

<details markdown="1"><summary>Model answer</summary>

The harness should validate tool results against a schema before the model sees them. On a retriable error — timeout, rate limit — retry with backoff if the call is idempotent. On a malformed or unexpected result, return an explicit, structured error to the model so it can choose another path, rather than passing garbage or a silent default. Repeated failures trip a circuit breaker and the run degrades gracefully or escalates. Silent defaults are the dangerous case: the agent reasons correctly over a lie.

</details>

**L1.5 [Senior] [Representative] How do you prevent infinite agent loops?** (Ch 5, Ch 25)

<details markdown="1"><summary>Model answer</summary>

Structurally, not by hoping the model stops: maximum iterations and token or cost budgets in the harness, repeated-action detection, explicit stop criteria, and timeouts per step and per run. Side-effecting tools get their own rate limits so even an undetected loop can't cause repeated harm. Convergence metrics in traces flag loops in production.

</details>

**L1.6 [Senior] [Representative] How do you implement retries without duplicating actions?** (Ch 6)

<details markdown="1"><summary>Model answer</summary>

Make every write idempotent with an idempotency key — generated once per logical action and passed on every attempt — so the downstream system recognizes a retry and returns the original result. At the job level, the submission API uses the same idea so a client retry returns the existing job. Only retry retriable errors, with backoff and a cap, and checkpoint state so a resumed run doesn't redo completed steps.

</details>

**L1.7 [Senior] [Representative] What is the difference between short-term and long-term memory?** (Ch 9)

<details markdown="1"><summary>Model answer</summary>

Short-term memory is the current conversation and task state, living in the context window or checkpointed state for the session. Long-term memory persists across sessions — facts, past events, learned procedures — stored externally and retrieved when relevant. Long-term memory needs governance: what may be stored, provenance, expiry and deletion on request, because a wrong memory keeps influencing future interactions.

</details>

**L1.8 [Senior] [Representative] How does MCP work?** (Ch 14)

<details markdown="1"><summary>Model answer</summary>

MCP is a client–server protocol. An MCP server exposes tools, resources and prompts with schemas; an MCP client inside the agent host connects to it — locally or over HTTP — discovers what it offers, and calls tools on the model's behalf. Messages follow a JSON-RPC style with capability negotiation and authorization for remote servers. The value is integration once per system instead of per agent; in an enterprise I put servers behind a gateway for authentication, authorization and audit.

</details>

**L1.9 [Senior] [Representative] What happens when the context window is exhausted?** (Ch 8)

<details markdown="1"><summary>Model answer</summary>

Depending on the system, the request fails, older content is truncated, or the harness compacts the history by summarizing. Quality usually degrades well before the hard limit, because models reason worse over long, noisy contexts. The fix is context engineering: budgets per section, compressing tool results, pruning resolved history, summarizing at milestones, isolating sub-tasks in sub-agents with their own contexts, and keeping important facts in state or memory rather than raw history.

</details>

**L1.10 [Senior] [Representative] How would you implement human approval in LangGraph?** (Ch 4, Ch 20)

<details markdown="1"><summary>Model answer</summary>

Put the approval step at a node boundary before the side-effecting action, use an interrupt to pause the graph, and persist state with a checkpointer. The application shows the pending action — with data from the system of record — to the approver; on approval or rejection, resume the graph from the checkpoint with the decision in state. Add a timeout policy (escalate or fail closed, never auto-approve above low-risk levels) and log who approved what.

</details>

## 5. Level 2 — AI Architect (architecture and decisions)

**L2.1 [Architect] [Representative] Design an enterprise multi-agent platform for a bank.** (Ch 21, Ch 36, Ch 41)

<details markdown="1"><summary>Model answer</summary>

Clarify channels, actions and risk tiers first. Then a control plane — registry, policy-as-code, identity issuance, lifecycle, budgets — and a data plane deployed in cells by risk: agent runtime with checkpointing, agent gateway, model gateway with routing and pinned versions, tool/MCP gateway with policy evaluated outside the model, governed memory and knowledge services. Cross-cutting: per-agent identities with on-behalf-of delegation, autonomy per action with approvals for money movement, OTel tracing and a change ledger, eval gates, FinOps attribution. Close with failure analysis of each central component and why I'd keep most flows single-agent with tools.

</details>

**L2.2 [Architect] [Representative] When would you choose a deterministic workflow over an agent?** (Ch 3, Ch 27)

<details markdown="1"><summary>Model answer</summary>

When the steps are known in advance, when actions move money or change records and must be auditable and repeatable, when latency and cost matter, and when regulators or auditors need a predictable process. I'd use model calls inside the workflow for the steps that need language understanding — classification, extraction, drafting — and reserve agentic loops for investigation-style tasks where the next step depends on what was found.

</details>

**L2.3 [Architect] [Representative] When should you use a single agent versus multiple agents?** (Ch 3, Ch 15)

<details markdown="1"><summary>Model answer</summary>

Default to a single agent with good tools. Move to multiple agents when there's a measured reason: genuinely different tool sets or permissions that shouldn't be combined (separation of duties, Ch 37), context that's too large for one agent and splits cleanly, or parallel sub-tasks with real latency benefit. Every handoff adds cost and a coordination failure mode, so I'd require a comparison against a single-agent baseline.

</details>

**L2.4 [Architect] [Representative] Design a model gateway supporting multiple LLM providers.** (Ch 24, Ch 36)

<details markdown="1"><summary>Model answer</summary>

A stateless, horizontally scaled service in each cell that exposes one API to agents and routes to providers and self-hosted models by policy: task class, data classification and residency, cost and latency targets. It pins model versions, records requested versus served model, handles fallbacks only to models that passed the same evals, enforces quotas per agent and tenant, redacts or blocks sensitive data for external providers, attributes cost, and emits telemetry. Configuration is cached so it keeps working if the control plane is down.

</details>

**L2.5 [Architect] [Representative] How would you implement tenant isolation in a shared agent platform?** (Ch 36)

<details markdown="1"><summary>Model answer</summary>

Tier it by risk — logical tenancy for low-risk internal agents, separate pools and secret scopes per business unit, dedicated cells for regulated or external-facing ones — and make isolation cover every shared resource: prefix caches, memory, vector indexes with permission-aware retrieval, queues, logs and traces. Quotas act as bulkheads so one tenant can't exhaust capacity. I'd test isolation by trying to retrieve another tenant's data.

</details>

**L2.6 [Architect] [Representative] How do you design an agent that runs for 30 minutes without losing state?** (Ch 4, Ch 6, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Asynchronous job submission with a job ID, a queue and workers; the agent as a graph with checkpoints after every node in a durable store; idempotent side effects so resumption never duplicates actions; progress streamed to the client; heartbeats and leases so a crashed worker's job is picked up and resumed; cancellation support; and a durable-execution engine for very long or multi-service flows. Context is managed for long runs through compaction and state rather than ever-growing history.

</details>

**L2.7 [Architect] [Representative] How do you prevent cascading failures between agents?** (Ch 25, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Bounds and sanity checks at every handoff so downstream agents don't treat upstream output as ground truth; typed contracts; pipeline-level anomaly metrics, not just per-agent ones; blast-radius limits on autonomous batches, releasing work in tranches; circuit breakers and timeouts between services; and kill switches that checkpoint cleanly. The failure that matters most usually lives between agents, where no single span looks broken.

</details>

**L2.8 [Architect] [Representative] Design an evaluation framework for 100 different agents.** (Ch 17, Ch 33, Ch 36)

<details markdown="1"><summary>Model answer</summary>

A shared evaluation service on the platform: common task, trial and grader abstractions; standard metric libraries per layer (tools, arguments, retrieval, groundedness, outcome); calibrated judges as shared assets with documented agreement; versioned suites per agent built from production traces; CI and release gates wired into deployment; online sampling with the same metric definitions; and evidence stored for model-risk review. Each agent team owns its tasks and thresholds; the platform owns the machinery and calibration.

</details>

**L2.9 [Architect] [Representative] How would you implement agent identity and tool-level authorization?** (Ch 19, Ch 36, Ch 37)

<details markdown="1"><summary>Model answer</summary>

Every agent is a registered non-human identity with an owner. At runtime it gets short-lived tokens; when acting for a user it uses token exchange so calls carry the user's delegated authority. Tool grants live in the registry; the tool gateway evaluates policy on every call — agent identity, user authority, tool, arguments, context — deterministically and outside the model, and logs the decision. Credentials for downstream systems are brokered, never exposed to the agent.

</details>

**L2.10 [Architect] [Representative] How would you migrate a prototype agent to a regulated production environment?** (Ch 30, Ch 39)

<details markdown="1"><summary>Model answer</summary>

Register it with an owner and risk tier; lock written acceptance criteria; threat-model it and start access and security reviews immediately; move it onto the platform for identity, gateways, policy and tracing; rebuild evals from production data with intervals and pass^k; run shadow mode with SME review; get tier-appropriate sign-off; launch with a tested runbook and kill switch; and raise autonomy in phases against written exit criteria.

</details>

## 6. Level 3 — Staff / Principal

**L3.1 [Principal] [Representative] Design an enterprise agent platform supporting 10,000 concurrent sessions.** (Ch 32, Ch 36, Ch 38)

<details markdown="1"><summary>Model answer</summary>

Convert sessions to load: turn rate, tokens per turn, tool calls per turn, session duration. Stateless gateways and runtimes scaled horizontally across cells and zones; session state in a fast store with checkpoints; streaming responses; model capacity sized from tokens per second with prefix caching and routing by difficulty, plus provisioned capacity or self-hosted pools for critical flows; tool backends protected by rate limits and circuit breakers. Admission control and priorities protect customer-facing flows at peak. Then failure analysis per component, cost per successful task, and the sensitivity of the sizing to the assumptions.

</details>

**L3.2 [Principal] [Representative] How would you support multiple models, multiple clouds and private deployments?** (Ch 24, Ch 32, Ch 36)

<details markdown="1"><summary>Model answer</summary>

Abstract models behind a gateway with a provider-neutral API and routing policy; keep agent logic, policies, registry, evals and telemetry portable — open standards such as OTel, MCP and A2A — so the platform isn't tied to one cloud's agent service. Route by data classification: regulated data to self-hosted or in-region models, others to managed APIs. Keep at least two qualified models per critical task with evals proving equivalence, and treat any model or provider switch as a gated change.

</details>

**L3.3 [Principal] [Representative] How would you design an autonomous agent with transactional safety?** (Ch 4, Ch 26, Ch 37)

<details markdown="1"><summary>Model answer</summary>

Separate deciding from executing. The agent produces a structured proposal; a deterministic state machine validates it against policy, limits and current system state, then executes through idempotent, transactional APIs. Multi-step operations use sagas with a defined compensation per step; every step is checkpointed and recorded. Autonomy is bounded by amount, segment and velocity, with approval above thresholds, kill switches, and reconciliation jobs that detect any divergence between intended and actual state.

</details>

**L3.4 [Principal] [Representative] How would you guarantee idempotency in a multi-step financial transaction?** (Ch 6, Ch 26)

<details markdown="1"><summary>Model answer</summary>

Assign a transaction ID at the start and derive a deterministic idempotency key per step from it; every downstream call carries its key and the downstream system stores and enforces it. Persist the step state machine durably; on resume, check each step's recorded outcome before acting, and query downstream state when the outcome is unknown rather than retrying blindly. Use the transactional outbox pattern for events so state changes and messages can't diverge, and reconcile at the end.

</details>

**L3.5 [Principal] [Representative] How would you recover from partial failures in a distributed multi-agent workflow?** (Ch 26, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Design for it: each service checkpoints its own state, publishes events through an outbox, and defines compensating actions. An orchestrator or saga tracks overall progress; on failure it either retries idempotent steps, resumes from checkpoints, or runs compensations in reverse order. Unknown outcomes trigger state queries, not blind retries. Observability spans the whole workflow so the failure point is visible, and a reconciliation process catches anything the saga missed.

</details>

**L3.6 [Principal] [Representative] How would you control inference costs across thousands of agents?** (Ch 38)

<details markdown="1"><summary>Model answer</summary>

Attribution for every call at the gateway; cost per successful task on every dashboard and eval report; budgets per agent and business unit with run-rate alerts and per-task caps in the harness. Platform-level levers applied by default: routing by difficulty, prefix caching, context budgets, typed retries, batch processing for non-urgent work, self-hosting for high-volume steady sub-tasks. Showback, then chargeback, and a quarterly review of the top spenders against business value.

</details>

**L3.7 [Principal] [Representative] How do you measure the reliability of a non-deterministic system?** (Ch 17, Ch 33)

<details markdown="1"><summary>Model answer</summary>

Statistically and per layer. Run tasks multiple times and report pass^k for consistency alongside pass@1, with confidence intervals sized to the decisions you need to make. Measure outcome state, not transcripts. Break reliability down into tool selection, arguments, retrieval and groundedness on the same runs, segment by language, channel and customer type, and combine offline suites with online sampling, user signals and SLOs for latency and availability.

</details>

**L3.8 [Principal] [Representative] How would you implement policy enforcement outside the LLM?** (Ch 19, Ch 36, Ch 37)

<details markdown="1"><summary>Model answer</summary>

At gateways in the data plane: every tool call, agent-to-agent call and model call passes through a policy engine evaluating policy-as-code — identity, delegated user authority, tool, arguments, data classes, limits, context — deterministically, with decisions logged. Policies are versioned, tested against recorded traffic and rolled out cell by cell; the data plane caches them and fails closed for writes. Tools themselves are designed so unsafe actions are impossible, so the model's compliance is never the last line of defense.

</details>

**L3.9 [Principal] [Representative] How would you safely upgrade the underlying model without breaking production?** (Ch 17, Ch 24, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Treat it as a change through the ledger. Pin the current version; run the full eval suite — per agent, with pass^k and intervals — on the new model, including harness and prompt adjustments specific to it; compare cost and latency; run shadow traffic; canary a slice with online evals and user-signal monitoring; then widen gradually with instant rollback by version. Fallback models get the same evaluation. Watch for silent alias changes by recording the served model on every call.

</details>

**L3.10 [Principal] [Representative] How do you prove that an agent is safe enough to operate autonomously?** (Ch 20, Ch 39)

<details markdown="1"><summary>Model answer</summary>

With accumulated evidence against criteria agreed in advance: evals from production data with intervals and pass^k above threshold; zero forbidden actions in red-teaming and production; shadow-mode agreement with experts; a sustained low override rate at act-with-approval; tested containment, rollback and kill switch; and a threat model with residual risks accepted by the right authority. Autonomy is granted within limits, with sampled QA continuing and automatic step-down triggers.

</details>

## 6b. Architecture review simulations (Staff / Principal)

These test judgment, not memory. Answer each push out loud before revealing the model answer. A strong answer **concedes what is true, defends what the evidence supports, and changes the design when the challenge is right.** Getting defensive, or abandoning a sound design at the first push, both score poorly.

### Simulation 1 — the 12-agent architecture

**Setup.** You've proposed a customer-servicing platform with 12 specialized agents coordinated by a supervisor.

*Provenance: [Representative] — the three pushes come from recurring architecture-review challenges.*

**Push 1.** *"Your proposed multi-agent architecture has 12 agents. Why can't you achieve the same outcome with two agents and deterministic workflows?"*

<details markdown="1"><summary>What a strong answer does</summary>

Starts by taking the challenge seriously, because it is often right. "Agents" should exist only where there's a named justification — different permissions, different context, different cost tiers, or genuine parallelism (Ch 15, Ch 21 decision #8). Walk the 12: which ones exist because their tool permissions must be separated (card blocking vs loan servicing), and which are really steps in a process with a fixed order (KYC check → eligibility → offer)? The second group should become **deterministic workflow steps** with model calls inside them, not agents. A defensible landing: "You're right that several of these are workflow steps. I'd keep a router plus three domain agents, because each holds different write permissions and is owned by a different product team; the other eight become workflow nodes. That cuts coordination failures and cost, and I'll show the eval comparison." Then commit to evidence: run both designs on the same eval set and compare task success, cost and latency.

</details>

**Push 2.** *"Your architecture costs ₹40 per transaction. The existing vendor solution costs ₹8. Why should we approve your proposal?"*

<details markdown="1"><summary>What a strong answer does</summary>

Doesn't argue that ₹40 is fine. Clarifies what's being compared: is the vendor's ₹8 per *conversation* or per *resolved* case? Does it include human escalations, errors and rework? A fair comparison is **cost per successfully resolved case, including human handling of the cases each one fails** (Ch 38). If the vendor resolves 40% and hands 60% to agents at ₹150 each, its real cost is far above ₹8. Then shows the cost levers already planned — routing most turns to a small model, prefix caching, trimming context, collapsing agents per Push 1 — with a target (e.g. ₹12–15) and the evidence plan. And concedes the possibility: "If, after those levers, the vendor delivers equal resolution and controls at lower total cost, we should buy it for this use case and keep building only where we differentiate" (Ch 43 §8b). Approval should be on total cost and risk, not unit price.

</details>

**Push 3.** *"Your evaluation says 98% accuracy, but the business reports a 5% increase in incorrect decisions. Which number do you trust and why?"*

<details markdown="1"><summary>What a strong answer does</summary>

Trusts the **business outcome** as the signal and treats the eval as the thing to investigate — an offline score is a proxy, and when the proxy and the outcome disagree, the proxy is wrong about production. Then lists the likely reasons: the eval set no longer represents production traffic (new products, segments, seasonal intents); the grader is miscalibrated (an LLM judge passing answers that experts would fail — check against human labels, Ch 33); the eval measures the wrong thing (answer quality per turn, while errors arise across turns or in tool actions); or a change shipped after the eval ran (check the release manifest and ledger, Ch 7 §8c). The action: sample the incorrect decisions, label them, slice by segment, add them to the eval set, recalibrate the judge, and use the business metric as a guardrail in canaries from now on. And name the uncomfortable possibility: "98%" may have been a pass@1 number on an easy set, never a production measure.

</details>

### Simulation 2 — self-hosting

*Provenance: [Original]*

**Setup.** You've proposed a 140-GPU self-hosted inference fleet (Ch 32 §6).

**Push.** *"Why are we buying 140 GPUs when the cloud provider will sell us tokens? And how sure are you about 140?"*

<details markdown="1"><summary>What a strong answer does</summary>

Separates the two questions. **Why self-host**: only for named reasons — data residency or air-gap requirements that managed APIs can't meet in-region, steady high volume where measured unit cost beats API prices including the platform team, or latency control. If none applies, use managed APIs; the burden of operating a GPU fleet is real (Ch 32 §7). Many banks end up hybrid: regulated, high-volume, narrow tasks on self-hosted models; everything else through a gateway to managed APIs. **How sure about 140**: not very, and that's stated up front — it's an estimate under assumptions, most sensitive to the concurrency definition, prompt length after caching and achieved throughput (Ch 32 §6b). Propose a staged commitment: a load test on representative traffic, a first tranche sized to the conservative case, and reserved capacity terms that allow expansion — not a 140-GPU purchase order on paper math.

</details>

### Simulation 3 — the platform team

*Provenance: [Original]*

**Setup.** You've proposed a central agent platform with a control plane (Ch 36).

**Push.** *"Every business unit already has engineers. Why should they wait for your platform team — why not let each team deploy its own agents?"*

<details markdown="1"><summary>What a strong answer does</summary>

Agrees that a central team must not become a bottleneck, then separates **what must be shared** from **what should be local**. Shared and non-negotiable: identity and delegation, the gateways that enforce policy, audit and tracing, evaluation gates for higher risk tiers, cost attribution — because a regulator and an incident responder need one answer across all agents, and every team rebuilding these will build them inconsistently. Local and owned by business units: the agents themselves, their prompts, tools, evals and release cadence. The platform provides golden paths and self-service onboarding so a team can ship a low-risk agent without a ticket queue. Offer a metric for the platform itself — time from idea to production for a tier-1 agent — and accept being held to it. Concede where it's true: in the first months, while the platform is thin, allow teams to proceed with minimum shared controls (gateway + tracing) rather than blocking them.

</details>

### Simulation 4 — defend a 50-agent router

Bring the before-and-after results from [Chapter 15](#ch15/routing). Explain which signal distinguishes a missed shortlist from a wrong selection. Defend how the platform rolls out overlapping capability records, when it asks for clarification, and what quality or latency threshold would justify a simpler router. Score the answer on evidence from a trace and a labelled regression case, a defensible routing decision, and a safe rollout and rollback plan.

### Simulation 5 — defend the dispute workflow

Bring your filled [workflow design worksheet](#ch42/workflow-design-worksheet) for the dispute-and-EMI request and your results from [Ch 16's crash-after-commit lab](#ch16/crash-after-commit). The panel kills the worker at a moment of its choosing — before the call, after the provider commits, after the approval but before the call — and asks what happens next and what evidence proves it. Defend why the EMI branch can retry and the dispute branch can't, what you'd require from a provider that ignores idempotency keys, and which release gate stops a blind retry from shipping. Score the answer on the evidence it can point to, a safe resume decision for each crash point, and a gate that would have caught the naive design.

### Simulation 6 — the router was right and the write was wrong

**Original exercise · 10 minutes.** A customer asks for a charge check and expressly declines a dispute. A model proposes the dispute handler. All tools report success. The provider has issued a dispute ID.

1. **Minutes 0–2.** Identify the first incorrect transition. Which evidence would prove the customer authorized that write?
2. **Minutes 2–5.** Draw the read and write branches. Show how a model-supplied charge ID is checked against the customer's instruction. Explain how an independent EMI lookup can still complete.
3. **Minutes 5–8.** The charge is pending on Friday. On Monday it posts above the review threshold. Show what must be re-read and which effects may run.
4. **Minutes 8–10.** A reviewer asks why the previous evaluation passed. Design a regression case and a release gate.

**Scoring guide, 10 points.** Give two points each for identifying the missing consent check, binding the operation to one charge, protecting the independent branch, revalidating on resume and checking the provider directly. A proposed fix that only changes the wording of the reply earns no credit for preventing the write.

**Answer to defend.** The first error was treating a topic classification as permission to dispatch. The old evaluation labelled several complaints as successful submissions. Correct those labels and assert zero writes for every read-only or withdrawn request. Require a confirmed provider receipt for successful submissions. Reject a release with any unauthorized write, even if average task success improves. Bring a trace and the provider counts from [Chapter 4](#ch04).

### How these are scored

| Signal | Weak | Strong |
|---|---|---|
| Response to pushback | Defends everything, or abandons the design | Concedes specific points, defends others with evidence, changes the design when warranted |
| Use of numbers | None, or false precision | Ranges, assumptions, sensitivity, a plan to measure |
| Business framing | Technology for its own sake | Total cost, risk and outcome compared to the alternatives, including buying |
| Ownership | "The model will handle it" | Named owners, gates, evidence and a fallback |

## 6c. Breadth round — data, ML, cloud, identity, change and product

Thirty-three more graded questions covering the areas architect loops probe beyond agents. Same rules: answer first, then reveal.

### Technical screening

**S1 [Senior] [Original] Write SQL that flags customers whose transaction count today is more than three times their average daily count over the previous 90 days.** (Ch 10 §7b)

<details markdown="1"><summary>Model answer</summary>

```sql
WITH daily AS (
  SELECT customer_id, txn_date, COUNT(*) AS n
  FROM transactions
  WHERE txn_date >= CURRENT_DATE - INTERVAL '90' DAY
  GROUP BY customer_id, txn_date
),
baseline AS (
  SELECT customer_id, SUM(n) / 90.0 AS avg_daily      -- divide by 90, not by active days
  FROM daily
  WHERE txn_date < CURRENT_DATE
  GROUP BY customer_id
)
SELECT d.customer_id, d.n AS today, b.avg_daily
FROM daily d
JOIN baseline b USING (customer_id)
WHERE d.txn_date = CURRENT_DATE
  AND d.n > 3 * b.avg_daily;
```

Point out the two traps: averaging over *active* days inflates the baseline (customers with gaps look normal), and customers with no history fall out of the join — decide explicitly how to treat new customers. In production this is a feature in the feature store, computed point-in-time correctly, not a query an agent writes.

</details>

**S2 [Senior] [Representative] Implement a tool-call wrapper with retries, exponential backoff and jitter. What must the tool guarantee for this to be safe?** (Ch 6, Ch 13)

<details markdown="1"><summary>Model answer</summary>

```python
import random, time

RETRYABLE = (TimeoutError, ConnectionError)

def call_with_retry(fn, *, idempotency_key, max_attempts=4, base=0.2, cap=5.0):
    for attempt in range(1, max_attempts + 1):
        try:
            return fn(idempotency_key=idempotency_key)
        except RETRYABLE:
            if attempt == max_attempts:
                raise
            delay = random.uniform(0, min(cap, base * 2 ** attempt))   # "full jitter"
            time.sleep(delay)
```

Retry only errors that are transient (timeouts, 429/503), never validation or authorization errors. The safety condition is **idempotency**: a write tool must accept an idempotency key so a retry after an ambiguous timeout doesn't execute the payment twice. Also bound total time against the caller's deadline, and record each attempt in the trace.

</details>

**S3 [Senior] [Representative] Explain attention and the KV cache in one minute.** (Ch 0, Ch 32)

<details markdown="1"><summary>Model answer</summary>

Each token is turned into query, key and value vectors; attention lets each new token weigh all previous tokens by comparing its query with their keys and taking a weighted mix of their values. During generation, the keys and values of earlier tokens don't change, so they're stored — the KV cache — instead of recomputed at every step. That makes generation fast but memory-hungry: the cache grows with context length and the number of concurrent sequences, which is why long prompts and many users are limited by GPU memory, and why prefix caching (reusing the cache for shared prompt prefixes) saves both time and memory.

</details>

### Enterprise data architecture

**D1 [Architect] [Representative] Customer information sits in 15 systems with inconsistent schemas and update frequencies. How would you build a reliable, permission-aware AI knowledge platform?** (Ch 10 §7b)

<details markdown="1"><summary>Model answer</summary>

Inventory the systems and decide per attribute what is copied (to search, join, aggregate) versus called live (must be exact now — balances, limits). Ingest with CDC from core databases, events from modern services, batch for legacy files, all under data contracts. Conform in a lakehouse — bronze, silver with entity resolution to one customer ID, gold — with quality gates that quarantine bad batches. Serve agents only through governed interfaces: semantic layer with row-level security, permission-filtered document indexes, feature store, live APIs. Every answer carries source, as-of time and citation; entitlement tests per role run on every rebuild. The trade-off: entity resolution up front takes months, but without it every agent resolves customers differently.

</details>

**D2 [Senior] [Representative] When do you use batch, CDC, streaming events or a live API call to get data to an agent?** (Ch 10 §7b)

<details markdown="1"><summary>Model answer</summary>

Batch for slowly changing reference data and document corpora; CDC to keep a near-real-time copy of operational tables without loading the source; events for real-time triggers and features where services already publish business events; live API calls for anything that must be exact at this moment, like a balance. Rule: copy what you need to search, join or aggregate; call live what must be current. A balance from a nightly copy is a wrong answer.

</details>

**D3 [Senior] [Representative] What is a data contract, and why should an AI team care?** (Ch 10 §7b)

<details markdown="1"><summary>Model answer</summary>

An agreement owned by the producing team that specifies schema, field meaning, freshness and quality guarantees and how changes are announced, enforced in CI and at ingestion. AI teams care because schema changes don't crash agents — they make them confidently wrong (a renamed field, amounts switched to paise). Contracts turn those silent changes into breaking-change reviews, and their versions belong in the change ledger with prompts and models.

</details>

**D4 [Architect] [Representative] Explain a feature store's online and offline stores, point-in-time correctness and training–serving skew.** (Ch 10 §7b, Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

The offline store holds feature history for training and evaluation; the online store serves the latest values with low latency at inference. Point-in-time correctness means training rows only use feature values that were known at that moment — otherwise the model learns from the future and looks great offline. Training–serving skew is when the feature is computed differently in training and production; a feature store prevents it by defining each feature once and materializing it to both stores.

</details>

**D5 [Principal] [Representative] Does data mesh help or hurt an enterprise AI programme?** (Ch 10 §7b)

<details markdown="1"><summary>Model answer</summary>

It helps where domains own data products with contracts and SLAs — the people who know what a field means are accountable for it, which is what agents need. It hurts if "domain ownership" produces 15 incompatible definitions of customer and account. My position: federated ownership with a central platform (lakehouse, catalog, policy, lineage) and a small set of centrally governed shared entities. AI programmes expose mesh weaknesses quickly because an agent joins across domains on every question.

</details>

**D6 [Senior] [Original] A user's access is revoked in the source system. How do you make sure the AI stops showing them that data?** (Ch 10 §7b, Ch 12)

<details markdown="1"><summary>Model answer</summary>

Enforce entitlements at query time against the user's current identity, not baked into the index at ingestion. Sync ACL changes like data changes — through CDC or events — with a freshness SLO measured in minutes. Re-check on any expansion path (parent section, full document). Keep "should not see" test queries per role and run them on every index rebuild and on a schedule. And make sure caches (answer caches, semantic caches) are keyed by entitlement, or they leak across users.

</details>

### Traditional ML and MLOps

**M1 [Architect] [Representative] When should an enterprise fine-tune a model instead of using RAG or a larger foundation model?** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

Match the tool to the gap. Missing knowledge → RAG (updatable, citable, permission-aware). Missing behaviour or format on a narrow task → prompting, then fine-tuning when prompts get long or unreliable. Too slow or expensive at high volume → fine-tune or distil a small model. Missing reasoning → a better model. Fine-tune when the task is stable and narrow, volume is high, you have hundreds to thousands of quality examples, and an eval set shows it beats the prompted baseline — and accept that you now own a model's retraining, validation and drift monitoring.

</details>

**M2 [Senior] [Representative] Explain LoRA and QLoRA. Why do they matter for an enterprise?** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

LoRA freezes the base model and trains small low-rank adapter matrices added to selected layers, so tuning touches a tiny fraction of parameters. QLoRA does the same on a quantized base model, cutting GPU memory so large models can be tuned on modest hardware. For an enterprise: cheaper tuning, small adapter files that are easy to version and govern, and one base model serving many adapters (multi-LoRA serving) — e.g. per-domain variants without a fleet per variant.

</details>

**M3 [Senior] [Representative] Data drift vs concept drift — and how do you monitor a credit model when true labels arrive months later?** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

Data drift: input distributions change. Concept drift: the input–outcome relationship changes. With delayed labels, monitor three clocks: data quality and feature drift immediately (PSI per feature), prediction-distribution drift daily as an early warning, and true performance as labels mature (early-default proxies like 30-days-past-due can come sooner than final default). Set thresholds that trigger investigation, not automatic retraining.

</details>

**M4 [Architect] [Original] Card fraud scoring and monthly cross-sell propensity — batch or real-time inference?** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

Fraud at authorization is real-time: a decision in tens of milliseconds, features from an online store plus streaming aggregates, a highly available endpoint with a safe fallback rule if the model is unavailable. Cross-sell propensity is batch: score the base nightly or monthly, store results, look them up when needed. Defaulting to real-time where batch would do adds always-on cost and operational risk for no benefit.

</details>

**M5 [Principal] [Representative] How would you govern classical ML models and LLM agents under one model-risk framework?** (Ch 24 §7b, Ch 20, Ch 39)

<details markdown="1"><summary>Model answer</summary>

One inventory and one risk-tiering scheme for all models and agents, with tier-proportionate validation. Classical models keep their established validation (performance, stability, fairness, explainability). LLM systems add what's specific to them — validation of the whole system (prompt, retrieval, tools) rather than the model alone, behavioural evals with pass^k, red-teaming, and monitoring of provider model changes. Shared: independent validation, documentation, version pinning, change control, ongoing monitoring and a named owner. RBI's final model risk guidance treats AI models as models — so build one framework, not a parallel one for GenAI.

</details>

**M6 [Architect] [Representative] When is distillation the right move, and what are the risks?** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

When a large model does a narrow, high-volume task well and cost or latency is the problem: train a small student on the teacher's outputs (filtered and validated) and serve it cheaply. Risks: the student inherits the teacher's errors and loses capability outside the task distribution; licence terms of the teacher may restrict using outputs for training; and you now own a model's lifecycle. Keep a routing fallback to the large model for out-of-distribution cases.

</details>

### Cloud-native AI infrastructure

**C1 [Principal] [Representative] Deploy an agent platform across AWS and Azure so regulated customer data never leaves the approved boundary.** (Ch 7 §8b)

<details markdown="1"><summary>Model answer</summary>

Define the boundary including inference, logs, traces and backups. One control plane and one set of policies and pipelines; per-cloud data-plane cells using models, stores and indexes in approved regions through private endpoints; no cross-cloud calls on the request path, only non-regulated metadata over private interconnect. Federated identity from one IdP. Policy in three places — cloud org policies (regions, no public endpoints, no cross-region inference), gateway data-class rules, and default-deny egress with DLP — and tested continuously with synthetic "regulated" data that must be blocked. Name the cost: two clouds double the platform surface, so justify it.

</details>

**C2 [Architect] [Representative] Design disaster recovery for an agent platform. What do teams usually forget?** (Ch 7 §8b, Ch 36)

<details markdown="1"><summary>Model answer</summary>

Set RTO and RPO per agent tier; replicate state stores, checkpoints, memory and indexes to the DR region; active-active cells for critical flows, active-passive for others. Commonly forgotten: model capacity and quota in the DR region (and GPUs if self-hosting), the same pinned model versions being available there, residency rules for the replicated data and logs, in-flight task handling (resume from checkpoints, idempotent writes), and actually testing failover.

</details>

**C3 [Senior] [Representative] Why do prompt logs and traces need the same encryption, residency and retention controls as the source data?** (Ch 7 §8b, Ch 16)

<details markdown="1"><summary>Model answer</summary>

Because they contain it: prompts include retrieved customer records, tool outputs and the conversation itself. A trace store in another region, or with weaker access controls, is a data leak by design. Encrypt with customer-managed keys, keep it in-region, mask or tokenize where possible, restrict access to need-to-know roles, and apply retention that matches the most sensitive data in it.

</details>

**C4 [Architect] [Original] Your launch needs model throughput at a salary-day peak. How do you secure capacity?** (Ch 7 §8b, Ch 38)

<details markdown="1"><summary>Model answer</summary>

Forecast peak tokens per second from business drivers, compare with current quotas and rate limits, and request increases or provisioned throughput weeks ahead. Hold a fallback (second region where residency allows, second provider, or self-hosted capacity for critical flows), set admission priorities so customer-facing and regulated flows win, and move batch work out of the window. Load-test at the forecast peak before the day.

</details>

### Identity and delegation

**I1 [Architect] [Representative] An agent acting for a logged-in user delegates to three sub-agents. How do you ensure no sub-agent gets more authority than the user?** (Ch 37 §6b)

<details markdown="1"><summary>Model answer</summary>

Never share tokens. For each sub-agent, exchange the user-derived token (RFC 8693, delegation mode) for a new short-lived token with a subset of scopes and an audience bound to that sub-agent's service; the token service refuses any scope not in the incoming token and caps it by the sub-agent's registered permissions. Sub-agents authorize data access against the subject, not their own identity. Nested actor claims record the chain; revoking the user's session kills the tree; CI tests prove over-scoped requests are refused.

</details>

**I2 [Senior] [Representative] Delegation vs impersonation in token exchange — which and why?** (Ch 37 §6b)

<details markdown="1"><summary>Model answer</summary>

Impersonation produces a token indistinguishable from the user's; delegation keeps the user as subject and names the agent as actor. Use delegation: the audit trail shows that an agent acted, and resource servers can apply agent-specific rules (agents may view but not change payees).

</details>

**I3 [Architect] [Representative] Give an example of a confused-deputy attack on an agent and the architectural fix.** (Ch 37 §6b)

<details markdown="1"><summary>Model answer</summary>

A support agent with broad CRM read access processes a ticket containing an injected instruction to summarize an unrelated customer's account; using its own service credential, the lookup succeeds. Fix: data access is authorized against the delegated user's token, so the CRM refuses; the agent's own identity can do almost nothing alone; readers of untrusted content are separated from high-privilege tools.

</details>

**I4 [Principal] [Original] A customer's session is revoked for suspected fraud while a multi-agent task is mid-flight. What happens?** (Ch 37 §6b, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Every delegated token derives from the session and is short-lived, so new exchanges fail immediately and existing tokens expire within minutes; high-risk gateways check session status in real time, so pending payments are blocked at once. The orchestrator receives authorization failures, stops the task at its checkpoint, doesn't retry, and routes to fraud operations. Side effects already executed are listed from the trace with the actor chain, and compensations are run under the bank's own authority with human approval.

</details>

### Production change management

**R1 [Architect] [Representative] Quality drops 12% right after a model upgrade. How do you find whether it's the model, prompt, retrieval, tools or orchestration?** (Ch 29 §4b)

<details markdown="1"><summary>Model answer</summary>

Roll back or route the slice to the previous manifest, confirm the drop with enough samples, and diff manifests — often more than the model changed. Localize with per-layer metrics on the same inputs: retrieval recall (affected only if the model writes queries), tool-selection and argument accuracy, parse and termination failures in orchestration, instruction-following. Then controlled replays: fixed recorded context into both models, new model with old and adapted prompts, new outputs through the parser. Slice failures, read transcripts, then fix forward through the full gate or stay pinned.

</details>

**R2 [Senior] [Representative] What goes into an agent release manifest?** (Ch 7 §8c)

<details markdown="1"><summary>Model answer</summary>

Pinned versions of the model snapshot, prompts, agent configuration (graph, tools, limits, routing), tool and MCP server versions with checksums, index and embedding model versions, data contract versions, guardrail and policy versions, and the eval results it passed. The manifest ID goes on every trace, and the previous manifest stays deployable for rollback.

</details>

**R3 [Architect] [Representative] Shadow, canary, A/B or blue-green — which for a model upgrade, and why?** (Ch 7 §8c)

<details markdown="1"><summary>Model answer</summary>

Offline eval gate first, then shadow traffic (real inputs, outputs compared, side-effecting tools stubbed) to catch behaviour changes with zero customer risk, then a canary with automatic rollback on guardrail metrics. A/B only if the upgrade is meant to change a business outcome you want to measure. Blue-green suits infrastructure changes where instant switch-back matters more than gradual exposure.

</details>

**R4 [Senior] [Representative] Why is pointing production at a "latest" model alias dangerous?** (Ch 24 §4, Ch 7 §8c)

<details markdown="1"><summary>Model answer</summary>

The provider can change what the alias resolves to, so behaviour changes with no change on your side, no eval and no record in your ledger — and rollback may be impossible. Pin exact versions, track deprecation dates, and treat each upgrade as a release.

</details>

### Product, adoption and value

**P1 [Principal] [Representative] The business wants 80% of customer service automated by agents. How do you establish whether that's achievable?** (Ch 43 §8b)

<details markdown="1"><summary>Model answer</summary>

Decompose: classify thousands of real contacts by intent, complexity, data, actions and risk. Assess agent-fit, API availability, regulatory limits and error cost per segment. Prototype on the largest segments with historical cases and measure success with pass^k, escalation quality and cost per resolved contact. Model automatable share as Σ volume × measured success × share where automation is allowed, plus commercials with sensitivity. Recommend a phased target tied to evidence gates, with the remaining human work redesigned — and state the risks of forcing 80%.

</details>

**P2 [Architect] [Representative] Build, buy or partner for contact-centre call quality scoring?** (Ch 43 §8b)

<details markdown="1"><summary>Model answer</summary>

Depends on differentiation, data constraints and volume. Generic QA scoring is a common capability, so buying is reasonable if the vendor meets residency, supports your languages (Hindi-English code-switching) and integrates with your identity and logging. Build when calls can't leave your environment, your scoring criteria encode regulatory and product specifics, and volume makes unit cost decisive. Partner when you need it fast but must own criteria and data. Whatever you choose, it passes through your gateway, logging and evaluation.

</details>

**P3 [Architect] [Representative] How do you put a value on an agent's errors?** (Ch 43 §8b)

<details markdown="1"><summary>Model answer</summary>

Classify error types, estimate frequency and cost per type (refund, rework, complaint handling, regulatory exposure, churn), and sum. Use it to compare designs (a less accurate agent with cheap errors can be better), to set autonomy per segment (automate only where expected error cost is below the saving), and to make the business case honest.

</details>

**P4 [Principal] [Original] Your agent's model metrics look great, but adoption is 20%. What do you do?** (Ch 43 §8b)

<details markdown="1"><summary>Model answer</summary>

Treat adoption as the product metric and find out why from the users: shadow sessions, interviews, override and abandonment data. Typical causes: the agent adds steps instead of removing them, users don't trust it (no citations, no easy correction), it doesn't fit the workflow or system they live in, or incentives and job fears work against it. Fix the workflow fit, make correction easy and visible, train for the new task, involve frontline champions, and be honest about job impact. Report adoption and realized benefit, not model scores.

</details>

**P5 [Architect] [Representative] How do you prove an agent delivered the benefits in its business case?** (Ch 43 §8b, Ch 39 §6)

<details markdown="1"><summary>Model answer</summary>

Agree baseline and measurement method before launch; use a comparison group (pilot vs similar units, or randomized rollout); measure cost per case, handling time and quality outcomes, including residual review; report realized vs planned at 3, 6 and 12 months; and stop or redesign when benefits don't appear.

</details>

**P6 [Principal] [Original] How do you handle a business sponsor who wants to go live before the evidence gates are met?** (Ch 39, Ch 43)

<details markdown="1"><summary>Model answer</summary>

Make the risk concrete rather than procedural: what the evals show, the failure modes still open, the expected cost of errors at launch volume. Offer options that move fast with bounded risk — launch as augmentation with human review, to a limited segment, or in shadow mode with a fixed date for the gate review. If the sponsor still wants full launch, the residual-risk acceptance goes to the owner with the authority for that risk tier, in writing. My job is to make the trade-off clear and the fastest safe path available, not to be the blocker or to quietly lower the bar.

</details>

## 6d. Interview-report round — questions candidates and interviewers report

These 21 questions come from themes in public interview reports posted by candidates and interviewers on LinkedIn and Reddit in 2026, which an external review of this course collected. We couldn't re-locate the original posts to check them, so none is labelled [Verified]. Each is marked **[Paraphrased]**, normalized to this bank's format. Questions that already exist elsewhere are mapped rather than duplicated: the Python retry wrapper is §6c S2, the rolling-baseline SQL is S1, and "eval up, complaints up" is §6b Simulation 1, Push 3.

### Framework and architecture selection

**F1 [Senior] [Paraphrased] When would you choose LangGraph over CrewAI or the OpenAI Agents SDK? What are the operational trade-offs?** (Ch 4 §8, Ch 15)

<details markdown="1"><summary>Model answer</summary>

Ask three operational questions of each framework: where does state live, who owns each transition, and what happens on a crash at step 7 of 9? **LangGraph** makes the graph, typed state, checkpoints and interrupts explicit — the best fit when you need durable execution, human approval at declared points and an auditable state machine, at the cost of more upfront design. **OpenAI Agents SDK** keeps control flow in code plus handoffs — simpler, good for small agent sets, but the graph is implicit, so audit and replay need more work. **CrewAI** gets role-based multi-agent prototypes running fastest but gives the least explicit control over state and edges. My production default in a bank is LangGraph (or a durable-execution engine) for anything with side effects, and I keep tools behind MCP so the framework stays replaceable.

</details>

**F2 [Senior] [Paraphrased] An agent has 15 tools and picks the wrong one too often. How do you improve tool discovery and selection accuracy?** (Ch 13, Ch 33)

<details markdown="1"><summary>Model answer</summary>

Measure first: a labelled set of requests with the correct tool, so you know the selection accuracy and the confusion pairs. Then fix in order of cost: rewrite descriptions with when-to-use and when-not-to-use and distinct names; merge or remove overlapping tools; tighten schemas (enums over free strings) so the wrong tool fails fast; narrow the candidate set per step with a router or tool search so the model sees 3–5 tools, not 15; and add few-shot examples for the confused pairs. Re-run the labelled set after each change. Fifteen tools isn't too many by itself — fifteen *overlapping* tools is.

</details>

**F3 [Architect] [Paraphrased] When would you use a multi-agent supervisor architecture instead of one agent with multiple tools?** (Ch 3, Ch 15)

<details markdown="1"><summary>Model answer</summary>

Only with a named justification: different permissions that must not be combined (separation of duties), contexts too large or too different to share, different model or cost tiers per subtask, or real parallelism with a measured latency benefit. Otherwise one agent with well-designed tools is cheaper, easier to debug and has fewer coordination failures. If I do use a supervisor, it holds no credentials of its own, delegates with typed contracts, and I compare against a single-agent baseline on the same eval set before committing.

</details>

### RAG and multimodal intelligence

**G1 [Senior] [Paraphrased] Walk me through a complete RAG pipeline. Why is chunking needed — and can RAG still hallucinate?** (Ch 10, Ch 12)

<details markdown="1"><summary>Model answer</summary>

Ingest and parse (layout-aware for PDFs), chunk by document structure, embed, index in a hybrid store (BM25 + vectors) with metadata (source, version, permissions), then at query time: rewrite the query if needed, retrieve with permission filters, rerank, assemble context under a budget, generate with citations, and check groundedness. Chunking is needed because embeddings of whole documents blur meaning, context windows are finite and costly, and the chunk should be the citable unit. Yes, RAG still hallucinates: retrieval can miss, return stale or partial chunks (a clause split from its condition), or the model can ignore or over-generalize the context. Controls: evidence grading before generation, "not in sources" as a valid answer, citation checks and a groundedness metric.

</details>

**G2 [Architect] [Paraphrased] Design RAG for 200-page PDFs with text, tables, charts and images. When do you use OCR, layout-aware extraction or a VLM?** (Ch 35 §6b)

<details markdown="1"><summary>Model answer</summary>

Classify pages first. Use layout-aware OCR for text and the structure of born-digital or scanned pages (exact characters with coordinates); table-structure extraction for tables, validated by checking totals; and a VLM for charts, diagrams and complex layouts where meaning is visual, with outputs validated or flagged for review. Index text chunks, tables as structured rows plus a text summary, and figures as generated descriptions linked to page images; keep provenance (page, box, method) on everything. Evaluate per element type — table cell accuracy, chart value accuracy, retrieval recall on questions that need tables or charts. Full worked answer in Ch 35 §6b.

</details>

**G3 [Senior] [Paraphrased] Vector search returns irrelevant documents even though the embedding model is good. How do you diagnose and improve retrieval?** (Ch 10)

<details markdown="1"><summary>Model answer</summary>

Build a small labelled set (questions with known relevant passages) and measure recall@k and precision@k, then isolate the stage: parsing (text lost or garbled?), chunking (answers split across chunks, or chunks too large and noisy?), query mismatch (short queries vs long passages — try query rewriting or HyDE-style expansion), missing exact-match signal (IDs, product codes — add BM25 for hybrid), no reranker, wrong or missing metadata filters, stale index, or an embedding model mismatched to the language or domain. Change one thing at a time against the set. "Good embeddings" on a benchmark doesn't mean good for your corpus.

</details>

**G4 [Architect] [Paraphrased] How would you combine BM25, vector search, reranking and SQL in an enterprise search system?** (Ch 10, Ch 12)

<details markdown="1"><summary>Model answer</summary>

Route by question shape: lookups and aggregations ("how many", "total exposure") go to SQL through a semantic layer; document questions go to hybrid retrieval. In the hybrid leg, BM25 and dense vectors run in parallel, results are merged (e.g., reciprocal rank fusion) and a cross-encoder reranks the top 50–100 to the final 5–10. Permission and metadata filters apply inside each retriever. Mixed questions decompose into legs whose evidence is combined with per-claim citations. Measure each leg and the router separately — routing errors are often the cheapest quality fix.

</details>

**G5 [Architect] [Paraphrased] How would you prevent stale document permissions from leaking data through a cached RAG response?** (Ch 10 §7b, Ch 37 §5c)

<details markdown="1"><summary>Model answer</summary>

Never cache across entitlement boundaries: cache keys include the user's entitlement set (or tenant and role) and the index version, so a revoked user can't hit an answer computed for their old permissions. Enforce entitlements at query time against live identity, sync ACL changes by CDC with a freshness SLO, invalidate cached answers whose source documents changed ACL, keep TTLs short for anything sensitive, and test it: revoke a test user and measure how long anything still returns the document.

</details>

**G6 [Senior] [Paraphrased] How do you prove RAG quality actually improved after a change?** (Ch 10, Ch 17, Ch 33)

<details markdown="1"><summary>Model answer</summary>

Use a versioned ground-truth set: questions with known relevant passages and reference answers, including hard and "not in sources" cases. Measure retrieval (precision@k, recall@k, MRR) and generation (groundedness, answer correctness, citation accuracy) before and after, with a calibrated LLM judge for the generation metrics and human spot checks. Report confidence intervals or a paired test, since a 2-point gain on 50 questions may be noise. Then confirm online with a canary — answer acceptance, escalations, complaints.

</details>

### Production debugging

**B1 [Senior] [Paraphrased] Your agent gives different answers to the same question, and nothing in your code changed. How do you find the root cause?** (Ch 16, Ch 17 §7, Ch 29)

<details markdown="1"><summary>Model answer</summary>

"No code change" doesn't mean "no change". Compare traces of the differing runs and check, in order: model version actually served (requested vs response model — alias drift) and sampling settings; retrieved documents and index version (re-index, new or superseded documents); embedding model changes; context truncation or compaction (longer histories pushing content out); tool results (an upstream API returning different data or failing); cache behaviour (a semantic or response cache serving stale or mismatched answers); prompt or config changes outside the code repo (console edits, feature flags). Then quantify inherent variance with repeated trials — if pass^k is low on borderline cases, the fix is disambiguation or lower temperature, not hunting for a change.

</details>

**B2 [Senior] [Paraphrased] An agent makes 47 tool calls for a task that should take five. How do you detect, contain and prevent it?** (Ch 5, Ch 18, Ch 25)

<details markdown="1"><summary>Model answer</summary>

Detect with traces and metrics: tool calls per task, repeated-action detection (same tool, same arguments), cost per task alerts. Contain: hard limits in the harness (max steps, max calls per tool, budget per task) that stop the run gracefully and escalate. Diagnose the cause from the trace: a tool returning an unhelpful error the model keeps retrying, a missing stop condition, a description that invites re-checking, or context compaction that drops the fact it already did the call. Prevent: better tool errors (actionable messages), idempotent and deduplicated calls, explicit completion criteria, and an eval case asserting a call budget.

</details>

**B3 [Principal] [Paraphrased] Inference costs rose 4× with no increase in users. How do you find the cause?** (Ch 38 §6)

<details markdown="1"><summary>Model answer</summary>

Decompose with attribution: cost by agent, model, step type and environment, then calls per task × tokens per call × price. The usual drivers: longer prompts (history or raw tool outputs appended), more steps or retries (a failing downstream API), a model alias resolving to a pricier model, lost prefix-cache hits after a prompt-structure change, and non-production spend (evals on every commit, a forgotten load test). Check each against the change ledger, fix with the matching lever, and add run-rate alerts and cost per successful task to dashboards.

</details>

**B4 [Senior] [Paraphrased] Latency went from 2 to 8 seconds with no code change. What do you check?** (Ch 32 §8–9, Ch 16)

<details markdown="1"><summary>Model answer</summary>

Break latency into stages from traces — queue wait, retrieval, each model call's TTFT and generation time, each tool call — and find which grew. Common causes: provider-side slowdowns or rate limiting (429s with backoff), longer prompts from growing context, prefix-cache misses, a new long-prompt workload sharing the same GPUs (self-hosted), more agent steps, or a slow downstream API. Compare p50 vs p95 to tell systemic slowdowns from queueing under load.

</details>

**B5 [Senior] [Paraphrased] Accuracy is fine in staging but drops in production. Why?** (Ch 17, Ch 33)

<details markdown="1"><summary>Model answer</summary>

Production isn't the staging distribution: real users phrase things differently, use languages and code-switching the eval set lacks, hit edge cases, and bring messier documents. Configuration can also differ (models, flags, index versions, permissions filtering out documents). Compare the eval set against sampled production inputs by intent and segment, check config parity, label a production sample, and grow the eval set from production traces.

</details>

### Platform and security

**S4 [Principal] [Paraphrased] Several teams have each built their own RAG platform. What do you do?** (Ch 36, Ch 39)

<details markdown="1"><summary>Model answer</summary>

Don't start with a mandate; start with an inventory and a comparison — corpora, quality metrics, cost, security posture. Extract the shared parts into a platform service (ingestion, permission-aware indexing, retrieval API, evaluation) with a golden path faster than building your own, and leave domain-specific parts (corpus curation, prompts, evals) with the teams. Migrate the weakest or most expensive first, using the strangler pattern (Ch 36 §7b). Measure success by time-to-production and quality, not by the number of teams forced onto it.

</details>

**S5 [Architect] [Paraphrased] Security requires all customer data to stay inside the VPC. How do you design the LLM stack?** (Ch 7 §8b, Ch 24, Ch 32)

<details markdown="1"><summary>Model answer</summary>

Two options, often combined: managed models reached only through private endpoints in-region (with contractual no-retention terms and cross-region inference disabled), or self-hosted open models inside the VPC for the most sensitive data. Keep vector stores, traces and logs inside the boundary with customer-managed keys; default-deny egress with DLP; a gateway enforcing which data classes may reach which model. Size self-hosting honestly (Ch 32) and route only sensitive or high-volume tasks there.

</details>

**S6 [Senior] [Paraphrased] How would you implement PII masking in an LLM application?** (Ch 16, Ch 19)

<details markdown="1"><summary>Model answer</summary>

Detect PII with a combination of patterns (account numbers, PAN, phone) and an NER model for names and addresses; replace with reversible tokens where the downstream step needs to re-identify (a vault maps tokens back), or irreversible masks for logs and analytics. Mask before external model calls and before traces are stored; unmask only in trusted components that need the real value. Measure recall of the detector on a labelled set — missed PII is the costly error — and handle Indian formats and transliterated names explicitly.

</details>

**S7 [Senior] [Paraphrased] Are LLMs stateful or stateless? How do agents remember?** (Ch 2, Ch 9)

<details markdown="1"><summary>Model answer</summary>

The model itself is stateless: each call sees only what's in its context. Apparent memory comes from the application: conversation history re-sent each turn, state stored by the orchestrator (checkpoints), retrieved long-term memory, and caches (prefix/KV caches are a performance optimization, not memory). So memory is a design decision — what to keep, summarize, retrieve or forget — with privacy and staleness consequences.

</details>

### Coding and ML engineering

**M7 [Architect] [Paraphrased] Design a computer-vision system that counts cars and bikes separately from CCTV footage without double-counting.** (Ch 24 §7b)

<details markdown="1"><summary>Model answer</summary>

Pipeline: decode streams at a sampled frame rate → object detection (a YOLO-class detector fine-tuned on local camera angles, classes car and two-wheeler) → multi-object tracking (ByteTrack/DeepSORT-style) to assign persistent IDs → count when a track crosses a virtual line or leaves a zone, once per track ID and direction. Double counting comes from ID switches and occlusion — mitigate with tracker tuning, minimum track length, and line-crossing rather than per-frame counts. Deploy on edge GPUs near cameras if bandwidth is limited; send counts and events, not video. Evaluate on labelled clips per camera and condition (night, rain, crowding): count error per interval, plus detection precision/recall per class. Monitor drift when cameras move or seasons change.

</details>

**M8 [Senior] [Paraphrased] A local 8B model runs on a GPU with limited memory. How do you optimize context length, quantization, KV cache and concurrency?** (Ch 32 §3–5)

<details markdown="1"><summary>Model answer</summary>

Budget memory: weights (8B at 4-bit ≈ 5 GB, at 8-bit ≈ 9 GB) plus KV cache per token × context × concurrent sequences. Levers: weight quantization (INT8/FP8 or 4-bit AWQ/GPTQ, evaluated on your tasks); KV-cache quantization; a serving engine with paged attention and continuous batching (vLLM-class); cap context length and compress history (Ch 8); prefix caching for shared system prompts; limit max concurrent sequences to what fits and queue the rest. Measure TTFT, TPOT and quality at each step — 4-bit can hurt numeric reasoning and Indic languages first.

</details>

**M9 [Senior] [Paraphrased] What does a SWE-bench score actually tell you — and what doesn't it?** (Ch 17, Ch 31)

<details markdown="1"><summary>Model answer</summary>

SWE-bench-style benchmarks measure the share of real GitHub issues (from a set of Python repositories) for which an agent's patch makes the hidden tests pass; "Verified" subsets have been human-checked for solvability. It tells you something about a model-plus-harness's ability to navigate a repo and produce test-passing fixes. It doesn't tell you about your codebase, your languages, code quality beyond passing tests, security, cost or consistency across runs, and scores depend heavily on the harness used, and contamination is a risk. For selection, build an internal benchmark from your own repositories and incidents (Ch 17 §12).

</details>

## 6e. Live build round — a 60–90 minute POC simulation

More loops now include a round where you're given a problem, a laptop and AI coding tools (Cursor, Claude Code, Copilot) and asked to build a working proof of concept. Interviewers are less interested in the code than in how you get there. They watch whether you understand the business problem, decide whether an agent is even needed, make sensible retrieval and backend choices, and can say what changes between the POC and production.

### The exercise (do it under time pressure)

> *A bank's operations team answers 300 questions a day about fee-reversal policy, using a 40-page policy PDF and a table of past reversal decisions. Build a POC that answers a question with a citation and, where the policy allows, recommends reversal or no reversal. You have 75 minutes and any tools you like.*

Materials to prepare for practice: a synthetic policy PDF (or any public bank fee schedule) and a CSV of 200 synthetic past decisions with columns `case_id, fee_type, amount, customer_tenure_months, prior_reversals_12m, decision, reason`.

### A good use of the 75 minutes

| Minutes | What to do | What the interviewer is checking |
|---|---|---|
| 0–10 | Ask questions: who uses it, what counts as a correct answer, what must never happen (recommending a reversal policy forbids), latency, data sensitivity. Say whether this needs an agent — here, a **workflow with one retrieval step and one rule check** is enough | Problem understanding; not reaching for agents by reflex |
| 10–20 | Write 10–15 test questions with expected answers and citations *before* building, including two "not in policy" questions | Evaluation-first habit |
| 20–50 | Build: parse the PDF by section; chunk by clause; hybrid or simple vector retrieval; a prompt that answers only from retrieved clauses with clause citations and "not in policy" as an option; the eligibility rule (e.g., prior reversals) as **deterministic code against the CSV**, not as model judgment | Sensible decomposition; deterministic where possible; use of AI tools without losing control of the design |
| 50–62 | Run the test questions; show the results table; fix the top failure | Measuring, not eyeballing |
| 62–75 | Explain POC vs production: auth and permissions, audit trail, the eval set growing from production, latency and cost, what breaks first at scale (PDF updates and versioning, ambiguous clauses, rule drift), and the human approval step for reversals | Production thinking; honesty about limits |

### Using AI coding tools in the round

Use them, but stay in charge: state the design before generating code, review every generated block aloud ("this retries non-idempotent calls — I'll fix that"), keep functions small, and never paste anything you can't explain. Interviewers using this format generally care that you can direct the tool and catch its mistakes, not whether you typed the code.

### Self-scoring rubric

| Dimension | Weak | Strong |
|---|---|---|
| Problem framing | Starts coding immediately | Clarifies, states success criteria and constraints |
| Architecture choice | Multi-agent for a lookup | Simplest design that works; justifies each component |
| Evaluation | "Looks right" | Test set written first; results shown |
| Code quality | Monolith, no error handling | Small functions, typed outputs, clear failure paths |
| Production path | Not discussed | Names what breaks first and what changes for production |

Variants for further practice: build a tool-calling customer-support agent with two mock APIs and an idempotent write tool; build a document-extraction pipeline over five scanned invoices with validation (Ch 35); build a small eval harness that scores another team's chatbot with a rubric and an LLM judge (Ch 17).

## 6f. Project deep-dive simulator

Interviewers increasingly start from your resume: *"Explain the platform you built"* — then drill into every decision for 30–45 minutes. Theory you've read doesn't survive this; only decisions you made, measured and can defend do. Each portfolio project gets one five-round simulation. Practise with a partner who keeps asking "why?" and "how do you know?", and answer with numbers from your own project's deliverables (the 📦 items in each chapter).

**The five rounds, for every project:**

1. **Explain it in two minutes** — problem, users, architecture, one result with a number.
2. **Technical interrogation** — why each choice, what you rejected, what you measured.
3. **Production failure** — something breaks; walk through detection, containment and diagnosis.
4. **Architecture challenge** — scale or constraints change by 10–100×; redesign.
5. **Executive challenge** — cost, value or risk is questioned; justify or concede.

### Project 1 — Enterprise Banking Agent Platform

- **R1:** "Explain your agent platform in two minutes."
- **R2:** Why a router plus three domain agents and not one agent? Why LangGraph? How do approvals work technically? What's your idempotency strategy for writes? What was your task-success rate with pass^k, and how did you measure it?
- **R3:** "A model upgrade dropped task success by 12% overnight." (Ch 29 §4b)
- **R4:** "You now have 40 product teams who want agents on your platform." (Ch 36)
- **R5:** "Your platform costs ₹40 per resolved conversation; the incumbent vendor charges ₹8." (§6b, Simulation 1)

### Project 2 — Enterprise Knowledge Intelligence Platform

- **R1:** "Explain your RAG architecture in two minutes."
- **R2:** Why this embedding model? Why this chunk size and strategy? Why not BM25 alone? What was your recall@k and groundedness, on what dataset, before and after which change? How do you route between vector, graph and SQL?
- **R3:** "Retrieval quality suddenly dropped this week." (Ch 10, §6d G3)
- **R4:** "Document volume grows from 1 million to 100 million, with per-document permissions." (Ch 10 §7b, Ch 41 Case 2)
- **R5:** "This costs three times the existing enterprise search vendor. Justify it."

### Project 3 — Agent Evaluation & Observability Platform

- **R1:** "Explain how your platform tells us which agent failed, why, and at what cost."
- **R2:** Why OpenTelemetry? How did you calibrate your LLM judge — what's the agreement with humans? Why pass^k? How do you keep eval sets from going stale? What does your change ledger record?
- **R3:** "Complaints are rising but every eval passes." (Ch 16 Q14, §6b Simulation 1 Push 3)
- **R4:** "Now evaluate 500 agents across 20 business units with different risk tiers." (Ch 33, Ch 36)
- **R5:** "Why should we fund an evaluation team instead of more agent builders?"

### Project 4 — Enterprise Agent Control Plane

- **R1:** "Explain your control plane and data plane in two minutes."
- **R2:** How does delegation work across agent chains — show the token flow (Ch 37 §6b)? Where is policy enforced and how is it tested? What happens when the control plane is down? How are tenants isolated, including caches?
- **R3:** "A policy update just took down tool access for every agent." (Ch 36 §8)
- **R4:** "The bank must be able to leave its main cloud provider within 12 months." (Ch 36 §7b)
- **R5:** "Every business unit wants to deploy its own agents without waiting for you." (§6b Simulation 3)

### Project 5 — Real-Time Voice AI Platform

- **R1:** "Explain your voice pipeline and its latency budget in two minutes."
- **R2:** Why cascaded and not speech-to-speech? How did you measure first-audio p95? How does barge-in work? What's your WER on code-switched Hindi-English audio, and how did you get labelled data? How many streams per GPU did you actually measure?
- **R3:** "Transfers to human agents doubled after a latency optimization." (Ch 34 §9)
- **R4:** "Go from 1,500 to 15,000 concurrent calls, across three languages." (Ch 32 §6b, Ch 34)
- **R5:** "The GPU budget is cut by 40%. What do you change, and what do you refuse to change?"

### What strong answers have in common

They contain **your numbers** (and say how they were measured), name **what you rejected**, admit **what you'd do differently**, and separate **what you built** from what the team built. If a round exposes a gap — no measured recall, no load test — say so plainly and describe how you'd measure it. Interviewers forgive a gap far more readily than a bluff, and the deliverables in each chapter are designed so these numbers exist.

## 6g. Workflow evidence round — design the flow, then prove what happened

Six scenarios built on one idea: a strong candidate designs the workflow **and its evidence** together, so that after any failure they can say what went wrong, what the system did next, and what proves it. They use the dispute-and-EMI case from [Ch 16 §5b](#ch16/design-the-workflow) and its [crash-after-commit lab](#ch16/crash-after-commit). Two are paraphrased from individual candidate accounts on Reddit, which an external review of this course collected and we couldn't open to verify; four were written for this course.

**W1 [Senior] [Original] The agent calls the same tool six times with identical arguments. How do you find the cause?** (Ch 5, Ch 16, Ch 18)

<details markdown="1"><summary>Model answer</summary>

Open the trace and compare the six iterations rather than guessing. Three different causes look identical from outside: **retry behaviour** (the tool or gateway retries on an error the agent never sees — the spans share a parent and differ only in attempt number), **unchanged state** (the tool returns the same result and nothing in the agent's state records that it already tried — the context at each step is the same), and **a repeated model decision** (the model gets new information but keeps choosing the same action — usually an unclear tool result or a missing "done" signal). The fix follows the cause: surface tool errors as structured results, record attempts in state, and make results say what changed. Either way, add an explicit stop condition: a progress check per iteration (new arguments or new information), a cap on identical calls, a deadline and a defined fallback — ask the user, escalate or stop. Then add the six-call trace as a regression case that fails if the loop repeats more than twice.

</details>

**W2 [Architect] [Original] The dispute API times out after committing. The job resumes on another worker. How do you prove the dispute was created exactly once?** (Ch 6, Ch 16 §5b)

<details markdown="1"><summary>Model answer</summary>

A checkpoint can't prove it — the provider committed after the last checkpoint, so the workflow's own state says "not done". The proof comes from four things designed in advance. A **durable action ID and idempotency key** for the logical request, with the intent and the customer's approval persisted *before* the call. An **unknown state**: the resumed worker sees the action was `attempting` and marks it unknown instead of failed. **Reconciliation before retry**: look the dispute up at the provider by idempotency key; retry only if the provider confirms nothing exists, and send it to a person if the provider can't answer. And **evidence on both sides**: the audit record (approval, intent, unknown, confirmed by reconciliation, receipt) and the trace (one span per attempt, a reconcile span, a link from the resumed trace to the first). The proof I'd show is the provider's record count for that charge, the receipt in the action record, and the absence of a second `create_dispute` span.

</details>

**W3 [Architect] [Paraphrased] Design an internal document-search agent for about 100,000 employees with private documents and a latency budget. What do you measure first?** (Ch 10, Ch 18, Ch 38)

<details markdown="1"><summary>Model answer</summary>

Clarify before sizing: peak concurrent users (100,000 employees is perhaps a few hundred queries per second at peak, not 100,000), the latency budget end to end, and — first of all — the **access rules**, because permission-aware retrieval decides the architecture: filter by the user's entitlements at query time, never after generation. Then measure the path against quality, latency and cost: retrieval recall on a labelled set of real questions, answer quality with citations, p95 for retrieval, reranking and generation separately, and cost per answered question. Size the index and the model tier from those numbers — a smaller model often meets the quality bar once retrieval is good — and add caching for repeated questions. The first thing I'd measure is retrieval recall with permissions applied, because a fast, cheap answer from the wrong or forbidden document is worse than none. *(Reported in an individual candidate account of a 2026 phone screen.)*

</details>

**W4 [Architect] [Original] A request spans three agents, a queue, two tools and an approval that happens the next day. Reconstruct who did what.** (Ch 16 §5b, Ch 19, Ch 20)

<details markdown="1"><summary>Model answer</summary>

Draw the trace boundaries first. Everything shares one `workflow_id`. Work done directly for a caller is parent–child inside a trace; the queue hop and the next-day approval are deliberate boundaries, so the consumer and the resumed workflow start new traces with **span links** back to the producer and the approval — links keep causality without pretending one trace lasted a day. The logical write carries an `action_id`, every attempt its own span, and the approval its own record with the approver's identity, what they saw and when. Then I'd walk it: the router's decision (registry version, shortlist, selection, reason), each agent's identity and on-behalf-of user, each tool call's policy decision and version, the approval, and the provider's receipt. The audit record carries the same IDs, so the chain survives even if the debug traces were sampled or expired.

</details>

**W5 [Principal] [Original] A registry release leaves overall routing accuracy flat, but fraud escalations rise. How do you diagnose it, and do you roll back?** (Ch 15 §8b, Ch 17, Ch 29)

<details markdown="1"><summary>Model answer</summary>

Flat overall accuracy with a rising slice means the change hurt a small group of queries while improving or not touching the rest — so slice by intent and by the registry diff. For the fraud-adjacent queries, separate the three stages: **discovery** (did the fraud capability still reach the shortlist — candidate recall), **selection** (was it shortlisted but beaten by an overlapping capability, the way the routing lab's `--overlap` does) and **dispatch** (was it selected but rejected or mis-invoked downstream). The routing decision record with registry version and reason code makes this a query, not an investigation. On rollback: the release should have shipped with a canary and a per-slice gate, and a rise in fraud escalations is a customer-harm signal, so I'd roll the registry back to the prior version first and diagnose on the replay — the decision criterion is pre-agreed per-slice thresholds, not overall accuracy.

</details>

**W6 [Principal] [Paraphrased] The bank requires the whole agent workflow to run in a private environment with no internet egress. What changes?** (Ch 24, Ch 32, Ch 38)

<details markdown="1"><summary>Model answer</summary>

Everything that quietly assumed the internet. **Models**: self-hosted serving on the bank's GPUs (Ch 32) with a model choice driven by what fits and converges on that hardware, and a documented gap against frontier quality. **Retrieval**: embedding and reranking models hosted locally, indexes inside the boundary. **Tools**: internal APIs only, each through the gateway with workload identity — no API keys. **Memory and state**: the bank's own databases. **Telemetry**: a self-hosted OTel collector and backend, with redaction before storage. **Evaluation**: local judge models, calibrated against human labels, because you can't call an external judge. **Operations**: an internal model registry, offline update and vulnerability-patching process, and capacity planning, since you can't burst to an API. The trade-off to state plainly is higher fixed cost and slower access to new models in exchange for data residency and control — and the design should keep a seam so a provider can be added later if policy changes. *(Reported in an individual candidate account of an on-premises agentic AI interview.)*

</details>

## 6h. Timed round — ten minutes, then one assumption changes

**The format.** You get ten minutes to design a multi-agent system and draw the happy path. Then the interviewer changes one assumption and watches what you do with your design. The format comes from an individual candidate's account of a fast GenAI engineering interview on Reddit, which an external review of this course collected and we couldn't open to verify **[Paraphrased]**; the eight scenarios below are **[Original]**, written for this course from the failures in [Ch 29 §6d](#ch29/six-more-failures). Practise with a partner who changes the assumption without warning.

**How to use the ten minutes:** two minutes clarifying (users, actions, which steps change external state), five drawing the happy path with the **source of truth for each field** and **what counts as completion** marked on it, three naming the failure branches. A design that already has states, contracts and evidence absorbs the changed assumption; one that is only boxes and arrows has to be redrawn.

**W7 [Senior] [Original] Two agents return conflicting account statuses. Which one wins?** (Ch 4 §3b, Ch 9 §8b)

<details markdown="1"><summary>Model answer</summary>

Neither agent wins — the **source** wins. Every field has an authoritative system of record; for account status that is core banking, and both agents are only reporting what they read and when. So compare where each status came from and how old it is: an agent quoting memory or a cached summary loses to a fresh read from core banking. Define in advance how old the value may be for each use — any age for conversation, zero for an action, so the action step re-reads it at dispatch. If the source is unavailable, the workflow doesn't guess: consequential actions wait or escalate, and the customer is told the status can't be confirmed right now. The trace records which source and timestamp each decision used.

</details>

**W8 [Architect] [Original] Tool v2 goes live while 300 workflows are paused for approval. What happens to them?** (Ch 4 §3b, Ch 13 §3c, Ch 42 Challenge 11)

<details markdown="1"><summary>Model answer</summary>

Each run was pinned to its workflow version and tool contract versions when it started, so nothing changes silently. Then decide by the nature of the change. If v2 is backward-compatible for the paused step, runs can **migrate at a safe point** — between steps, after checking that their state satisfies the v2 contract. If it isn't, they **drain on v1** until they finish, with v1 kept available for exactly that population and a deadline. If v2 changes what the approver saw — a new field, a different calculation — the approval no longer covers the action, so those runs **re-plan** and go back for approval. The evidence is per call: the contract version requested and executed is on every span and in the action record, so I can list which runs used which contract, and an alert fires on any mismatch.

</details>

**W9 [Architect] [Original] An approval arrives after the customer has changed the requested amount. Can the workflow resume?** (Ch 4 §3b, Ch 20)

<details markdown="1"><summary>Model answer</summary>

Not on that approval. The approver authorized a specific action with specific material inputs — this charge, this amount, under this policy version — so the approval stores a digest of those inputs and an expiry. On resume, the workflow recomputes the digest from current data. The amount changed, so the digests differ: the run moves to `awaiting_reapproval`, the reviewer sees the new amount and what changed, and the customer is told the change is being reviewed. Checks before any resume: the digest matches, the approval hasn't expired, the approver still has authority for this amount, and the policy version is unchanged or the change is immaterial by a rule written in advance.

</details>

**W10 [Architect] [Original] A child agent reports success, but the external system has no matching record. Who owns "done"?** (Ch 4 §3b, Ch 15, Ch 16 §5b)

<details markdown="1"><summary>Model answer</summary>

The orchestrator owns the definition of completion, and the external system owns the evidence. A child agent's "success" is a claim; completion is a state transition the orchestrator makes only when it holds the authoritative identifier — here, a confirmed record ID from the provider. Without it the action is `unknown`, not `done`: reconcile against the provider (by idempotency key or business key), and until that resolves, the user sees an honest pending status — "we've sent this and are waiting for confirmation" — never a completion message. I'd also measure it: the rate of child-agent successes without a matching record is a quality signal for that agent and an alert for the platform.

</details>

**W11 [Architect] [Original] Three branches run in parallel. Two finish; the third exceeds the response deadline. What does the customer get?** (Ch 4 §3b, Ch 6, Ch 18)

<details markdown="1"><summary>Model answer</summary>

Decided in advance, per branch: is it required for a valid answer or additive? If the slow branch is additive — say, a spending insight — answer with the two that finished, say what's still coming, and let the third continue in the background with a deadline of its own. If it's required — say, the dispute itself — the answer must not imply completion; give the two finished results and a pending status for the third. The background result is correlated by the workflow ID and the branch's action ID and delivered through a durable channel (notification, inbox), not the original HTTP response. And a branch that can change external state is never abandoned silently — it either completes, is cancelled with compensation, or goes to review.

</details>

**W12 [Principal] [Original] The answer changed after the context window was compacted. How do you find out why — without logging the customer's full prompt?** (Ch 8, Ch 16 §5b)

<details markdown="1"><summary>Model answer</summary>

Three causes look the same from outside: **lost state** (compaction dropped a fact or constraint), **different retrieval** (the same question pulled different documents), and **a model change** (served model or settings differ). The evidence to tell them apart is designed in: each model call records its context composition — which items were included, summarized or dropped, by ID and hash — plus the retrieval results by document ID and version, and the requested and served model with its settings. Compare the two runs' records: if the constraint's item ID is missing after compaction, it's lost state — and the fix is moving that constraint into typed workflow state enforced at dispatch, not a better summary. If the document IDs differ, it's retrieval; if only the served model differs, it's the model. None of this needs the raw prompt text.

</details>

**W13 [Principal] [Original] Support has a dispute ID, but the original request's trace was sampled out. Reconstruct what happened.** (Ch 16 §5, §5b)

<details markdown="1"><summary>Model answer</summary>

Walk backwards from the provider's receipt through records that are not sampled. The dispute ID is in the **action record**, which holds the action ID, the idempotency key, the state history and the tool contract version executed. The action record points to the **workflow ID** and the **approval record** — who approved, what digest of inputs, when. The workflow record holds the routing decision (registry version, selected agent, reason code) and the agent version and configuration fingerprint. The change ledger explains that configuration. So the evidence that must be retained independently of debug traces is: action records, approvals, routing decisions, and the IDs linking them — with retention set by record-keeping rules, not trace sampling.

</details>

**W14 [Principal] [Original] The agent confirms receipt of every request, yet few reach a confirmed outcome. How do you measure and fix the gap?** (Ch 4 §3b, Ch 17, Ch 43)

<details markdown="1"><summary>Model answer</summary>

Measure two numbers separately. **Conversational success** — the agent acknowledged the request and the customer didn't complain in-session — and **business completion** — the action reached `confirmed` with an authoritative ID within its SLA. The funnel between them (`requested → accepted → pending → confirmed`, with typed rejections) shows where requests stall. I'd investigate first where the drop is largest: requests rejected for a typed reason the agent could have handled (missing information, pending transactions), requests stuck in `accepted` because nobody polls or listens for the result, and requests the agent told customers were done. Then fix the transitions, put business completion on the dashboard next to conversational metrics, and make "said done, not confirmed" an alert.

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
- **Week 7**: the §6c breadth round — one area a day (data, ML, cloud, identity, change, product), plus the three screening questions written out by hand.
- **Week 8**: §6b architecture review simulations with a partner playing the sceptical reviewer, then Ch 41 Case 8 (the full bank AI platform) as a 90-minute mock.
- **Week 9**: §6d interview-report questions, then the §6e live build exercise under a 75-minute timer — twice, with different variants.
- **Week 10 onwards**: §6f project deep dives for each portfolio project you've built, with a partner who keeps asking "why?" and "how do you know?".
- **Ongoing**: keep a personal log of questions you were actually asked, noting company, role, level and round. Those become your own **[Verified — public self-report]**-grade evidence (§8b) — the only kind this chapter can't supply.

## 8b. Interview intelligence: how this bank stays honest

Questions get into this bank only if they meet the quality bar (a real decision, a model answer, a link to depth) **and** carry a provenance label. To keep improving it from real interviews without overstating what we know, log every question you or your peers are asked:

| Field | Example | Why |
|---|---|---|
| Question (as asked, or closest paraphrase) | "How would you prevent an agent from looping?" | The raw material |
| Source type | Own interview · peer report · public post · guide/dataset | Decides the provenance label |
| Source link and date | URL or "own, 2026-12-03" | Lets anyone re-check it |
| Role and level | AI Architect, Principal | Maps to this chapter's levels |
| Company type (optional, no names needed) | Bank, product company, consultancy | Patterns differ by industry |
| Round | Screening, deep technical, system design, live build, architecture review, leadership, project deep dive | Maps to §1b formats |
| Topic tags | RAG, evaluation, cost | For coverage checks against chapters |
| Times seen | 3 | Counts **in your log only** |
| Provenance label | [Verified — public self-report] / [Paraphrased] / [Representative] / [Original] | See the legend at the top of this chapter |

**Label rules:**

- **[Verified — public self-report]** only when you've read the original first-hand account yourself (a candidate or interviewer describing a real interview) and linked it — and even then it means "someone publicly reported this", not "the employer confirmed it".
- Questions relayed second-hand, or whose source you couldn't re-open, are **[Paraphrased]** at most.
- **Frequency is local.** "Seen 3 times in our log" is useful; "the most asked question in the industry" is not something a small social-media sample can support. Aggregated interview datasets published by third parties can guide which themes to practise, but treat their counts as the publisher's own figures, not an audited survey.

**Monthly refresh** (part of What's New): review newly published interview experiences and your own log; add a question only if it adds a decision the bank doesn't already test, write its model answer and link, label it, and map duplicates to existing questions instead of adding near-copies. Retire questions that no longer reflect how interviews are run.

## 🧭 Lead it: for managers and leaders

Use this chapter for **hiring**: the framework and rubric work as an interview guide for AI engineers and architects, and the levels map to role expectations. Use the Level 3 questions as **design-review prompts** for your own teams — a team that can answer them for its own system is ready for production scrutiny.

## Governance & security lens

In regulated-industry interviews, governance and security questions are not a separate round; they're how interviewers test seniority. Every design answer should cover identity and delegation, policy outside the model, autonomy per action, audit and replay, data residency, and incident containment — briefly, but every time.

## Interview-ready lines

- "Lead with the decision, then the reason, then what I rejected."
- "Numbers with assumptions beat adjectives."
- "Every design answer includes how it fails and how we'd contain it."
- "Default to the simplest design that meets the requirements — then justify each addition."
- "When the review pushes back, I concede what's true, defend what the evidence supports, and change the design when they're right."
