# Chapter 42: Architecture Decision Lab, ADRs & Technical Defence

> Ch 27 gave you the decisions with verdicts. This lab hides the verdicts. Each challenge gives you a business situation; you choose, justify, name the failure scenario and face the follow-up questions — then compare with the recommended design. Then you write it up as an Architecture Decision Record and defend it.

> Last verified: 9 Dec 2026 · Ages fastest: named products in the options. The reasoning patterns are stable.

## 🟢 Start here: how the lab works

*Provenance: all eleven challenges are **[Original]** architecture challenges written for this course (Ch 40's labels).*

Architects are judged on decisions, not on knowing technology names. Each challenge below follows the same seven parts:

1. **Business requirements** — what the bank needs.
2. **Non-functional requirements** — numbers and constraints.
3. **Alternatives** — the realistic options.
4. **Trade-off analysis** — your job, before opening the answer.
5. **Recommended design** — hidden until you click.
6. **Failure scenarios** — how the recommended design breaks, and what protects it.
7. **Follow-up questions** — what a review board would ask next.

Write your choice and one-sentence reason *before* opening the recommendation. Disagreeing with it is fine — if you can defend your choice against the follow-ups.

![The decision lab loop: read the requirements, list alternatives, analyse trade-offs, commit to a choice with a one-sentence reason, compare with the recommended design, stress-test with failure scenarios and follow-ups, then record the decision as an ADR.](../assets/diagrams/ch42-decision-loop.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 27 (decision frameworks), plus the chapters each challenge links.
- **You will be able to:** make and defend architecture decisions under stated constraints; write ADRs; present a design to a CTO or architecture review board.
- **Assessment:** complete all eleven challenges before opening the answers; write ADRs for the three you got "wrong" or found closest; present one to a peer in five minutes and answer three follow-ups.

## Challenge 1 — Orchestration: LangGraph or a custom state machine?

**Business requirements**: a loan pre-approval flow with eight steps, two of which need language understanding (document summary, exception reasoning); auditors must be able to see every path.  
**NFRs**: 2,000 applications/day; p95 end-to-end under 3 minutes; full audit; the team knows Python well.  
**Alternatives**: (A) LangGraph; (B) a custom state machine on an existing workflow engine; (C) a free-running ReAct agent.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B) or (A) — both explicit graphs; choose by organizational fit. If the bank already runs a durable workflow engine with audit and operations support, a custom state machine on it with two model-calling steps is simplest to govern. If not, LangGraph gives typed state, checkpoints and interrupts out of the box. **Reject (C)**: a known eight-step process doesn't need the model choosing the path.

**Failure scenarios**: model step returns malformed output → schema validation and repair-once, then escalate; crash mid-flow → resume from checkpoint; engine upgrade changes behavior → pinned versions and regression evals.

**Follow-ups**: How do you version a flow while applications are in flight? Where do human approvals pause the graph? What does the audit record of a path contain?

</details>

## Challenge 2 — Retrieval: vector RAG or GraphRAG?

**Business requirements**: relationship managers ask "which of my clients are exposed to a supplier that just defaulted?" and "what does our policy say about related-party lending?"  
**NFRs**: answers in under 10 s; citations required; 50,000 corporate clients with group structures.  
**Alternatives**: (A) vector RAG only; (B) GraphRAG only; (C) router over graph + vector + SQL.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (C). The exposure question is multi-hop over relationships — a graph traversal (Ch 11); the policy question is document retrieval — vector/hybrid RAG (Ch 10); exposure amounts belong to SQL (Ch 12). A router sends each question to the right source.

**Failure scenarios**: stale graph after a group restructure → incremental updates with freshness metadata; router misroutes → routing accuracy on a labeled set; entity resolution merges two different companies → confidence thresholds and human review for merges.

**Follow-ups**: What does the graph cost to maintain? How do you evaluate multi-hop answers? How do permissions apply to graph traversals?

</details>

## Challenge 3 — Agent design: single agent or multi-agent?

**Business requirements**: a dispute-handling assistant that reads transactions, checks policy, creates a case and drafts a customer letter.  
**NFRs**: 2,000 disputes/month; cost per resolved dispute below current; customer-facing letters reviewed by staff.  
**Alternatives**: (A) one agent with four tools; (B) four specialist agents with a supervisor; (C) workflow with two model steps.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (A), with parts of (C): a single agent with tools for investigation, deterministic steps for case creation and letter templating. (B) adds handoffs, cost and coordination failures (Ch 15) without a measured benefit; reconsider only if tool sets need separation of duties (e.g., the agent reading untrusted customer uploads shouldn't hold the refund tool — Ch 37).

**Failure scenarios**: wrong dispute category on borderline cases → disambiguation step and pass^k gate (Ch 17 §13); tool timeout → idempotent case creation.

**Follow-ups**: What evidence would make you split it? How would you measure whether a supervisor improves quality?

</details>

## Challenge 4 — Execution: synchronous or asynchronous?

**Business requirements**: an agent that prepares a credit memo draft from 10–40 documents.  
**NFRs**: runs take 2–15 minutes; users work in a web app; must survive deploys and worker crashes.  
**Alternatives**: (A) synchronous HTTP; (B) async job + queue + workers + streaming progress; (C) serverless function per request.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B) (Ch 6). Minutes-long runs break synchronous connections and invite duplicate runs on retry. Serverless (C) works only if the platform's execution limits exceed the longest run and state is checkpointed externally — usually more fragile than dedicated workers for this shape.

**Failure scenarios**: worker crash at document 31 → resume from checkpoint; user closes browser → job continues, notification on completion; duplicate submission → idempotency key returns existing job.

**Follow-ups**: How do you cancel a running job? How do you show meaningful progress? What's the retry policy for a failed document parse?

</details>

## Challenge 5 — Model: 8B or 70B?

**Business requirements**: classify incoming customer emails into 40 intents and extract key fields; route to queues.  
**NFRs**: 200,000 emails/day; p95 under 2 s; data must stay in the bank.  
**Alternatives**: (A) 70B self-hosted for everything; (B) 8B self-hosted, fine-tuned or prompted, with fallback to a larger model on low confidence; (C) frontier API.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B). Classification and extraction at high volume are where small models shine; evaluate the 8B against the 70B on a labeled set (Ch 33) and route only low-confidence cases up (Ch 24). (C) conflicts with residency; (A) costs several times more GPUs for little gain on this task (Ch 32).

**Failure scenarios**: new intent appears → low-confidence routing and monthly relabeling; quality drift on Hindi emails → per-language metrics; fallback model overloaded → queue with SLA, not silent degradation.

**Follow-ups**: What confidence signal do you use? How many labeled examples do you need? What does a 2-point accuracy difference cost in misrouted emails per day?

</details>

## Challenge 6 — Serving: managed API or self-hosted GPUs?

**Business requirements**: an internal assistant for 15,000 staff, with policy documents and some customer data.  
**NFRs**: moderate, spiky usage; some data classes must stay in-country; team has limited GPU operations experience.  
**Alternatives**: (A) managed API only; (B) self-hosted only; (C) hybrid behind a model gateway.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (C). Route requests by data classification: customer-data requests to an in-country self-hosted or in-region managed endpoint that meets residency rules; general policy Q&A to a managed API if approved. Spiky, moderate volume favours pay-per-token for most traffic; self-host only the sensitive slice. Revisit as volume grows (Ch 32 §7).

**Failure scenarios**: misclassified request sends customer data externally → classification at the gateway with conservative defaults and DLP; provider outage → fallback to the self-hosted model for critical flows.

**Follow-ups**: What's the break-even volume for self-hosting? Who operates the GPUs at 2 a.m.?

</details>

## Challenge 7 — Tools: direct API calls or an MCP gateway?

**Business requirements**: 30 agents need access to core banking, CRM, cards and document systems.  
**NFRs**: per-agent permissions; audit of every call; agents built in three different frameworks.  
**Alternatives**: (A) each agent integrates directly with each API; (B) MCP servers per system behind a policy-enforcing gateway; (C) a single "do anything" internal API for agents.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B) (Ch 14, Ch 36). Integrate each system once; every framework speaks MCP; the gateway enforces per-agent grants and policy and produces one audit trail. (A) multiplies integration and security work (N×M); (C) is a privilege-escalation hazard.

**Failure scenarios**: gateway outage → cells and static stability (Ch 36 §3–4); malicious or changed tool descriptions → allowlisting and pinned versions (Ch 37).

**Follow-ups**: How do you keep gateway latency low? How do you version tools without breaking agents?

</details>

## Challenge 8 — Memory: vector store or stateful database?

**Business requirements**: an RM assistant should remember client preferences and open follow-ups across sessions.  
**NFRs**: facts must be correct, current and deletable on request; auditable source for every remembered fact.  
**Alternatives**: (A) embed conversation snippets into a vector store and retrieve by similarity; (B) structured memory records in a database (typed fields, provenance, expiry), with optional semantic search over notes; (C) no long-term memory.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B) (Ch 9). Preferences and follow-ups are facts with owners and lifetimes; they belong in typed records with provenance, confidence and expiry, which make correction and deletion straightforward. A vector store alone (A) recalls similar text but can't guarantee currency, consistency or clean deletion. (C) is a valid choice for some agents — memory must earn its place.

**Failure scenarios**: stale preference → expiry and confirmation prompts; poisoned memory via untrusted content → write policies (Ch 37).

**Follow-ups**: How do you handle a customer's deletion request? Who can see another RM's notes?

</details>

## Challenge 9 — Deployment: serverless or dedicated workers?

**Business requirements**: three agent workloads — a chat assistant (seconds), a document pipeline (minutes), and a nightly batch (hours).  
**NFRs**: cost-efficient; reliable; workloads have very different durations.  
**Alternatives**: (A) serverless for everything; (B) dedicated workers for everything; (C) match per workload.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (C). Serverless or autoscaled containers fit short, spiky chat turns (with state stored externally); dedicated queue-driven workers fit minutes-long document runs; batch fits scheduled jobs with checkpointing and tranche-based release (Ch 25 §4). One platform, multiple runtime shapes (Ch 36).

**Failure scenarios**: serverless timeout on an unusually long chat turn → hand off to the async path; batch overlaps with business hours → priority pools (Ch 32 §9).

**Follow-ups**: How do cold starts affect chat latency? How do you share code between the three shapes?

</details>

## Challenge 10 — Side effects: checkpoint-and-retry, or action records with reconciliation?

**Business requirements**: a servicing agent raises card disputes, sends customer emails and books branch appointments — all through other teams' APIs. A customer must never get two disputes or two emails for one request.  
**NFRs**: 30,000 write actions/day; workers are pre-emptible and restart without warning; every write needs an audit trail an auditor can read without the debug traces.  
**Alternatives**: (A) rely on the workflow engine's checkpoints and retry failed steps; (B) a durable action record per logical write — intent persisted first, idempotency key, unknown outcomes reconciled before retry; (C) make every write synchronous and never retry.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (B). Checkpoints record the workflow's state, not the provider's, so (A) duplicates any write that commits after the last checkpoint — and both runs look normal in isolation. (C) trades duplicates for lost work and silent failures whenever a worker dies mid-call. (B) makes each write a first-class object: `intended → attempting → confirmed`, with `unknown` when an attempt's outcome wasn't recorded, reconciliation by idempotency key, and a human review queue when the provider can't answer. Read-only steps stay on plain retry.

**Failure scenarios**: worker killed after the provider commits → resume marks unknown, finds the receipt by key, no second call ([Ch 16's lab](#ch16/crash-after-commit)); provider ignores idempotency keys → reconcile by business key (charge ID and time window) or route to review, and raise it as a provider requirement; approval given, then the worker dies before the call → intent exists, no receipt, provider confirms nothing — safe to call.

**Follow-ups**: Which of your tools need action records and which are safe to retry? What does an auditor see if the trace was sampled out? Where does the review queue go, and who owns it?

</details>

## Challenge 11 — In-flight runs: when tool v2 ships, do paused workflows pin, migrate or re-plan?

**Business requirements**: the disputes API moves to v2, which requires evidence attachments and changes how the disputed amount is calculated for partial refunds. 300 dispute workflows are paused waiting for a reviewer's approval; some have been waiting three days.  
**NFRs**: no customer loses their place in the queue; every execution must be attributable to the contract version that ran it; v1 will be switched off in 30 days.  
**Alternatives**: (A) switch every run to v2 immediately; (B) pin each run to the versions it started with and let all of them drain on v1; (C) decide per run — migrate at a safe point when the v2 contract accepts the run's state and nothing the approver saw changes, otherwise re-plan and re-approve; v1 serves only the remaining population until the deadline.

<details markdown="1"><summary>Recommended design and analysis</summary>

**Recommended**: (C). (A) executes approvals against inputs the approver never saw — v2 calculates partial-refund amounts differently — and fails on runs with no evidence attachments. (B) is safe but keeps v1 alive indefinitely for slow runs and ignores the fact that some v1 runs would now produce an answer the bank no longer considers correct. (C) treats the version as part of each run's state: runs whose approval digest is unaffected migrate between steps after a contract check; runs whose material inputs change go back to the reviewer; the rest drain on v1 with a hard deadline, after which they re-plan.

**Failure scenarios**: the gateway silently falls back from v2 to v1 under load → requested and executed versions on every span, and a contract error instead of an unsafe fallback (Ch 13 §3c); a migrated run is missing a v2 field → the contract check before migration routes it to re-plan; v1 is switched off with runs still pinned to it → a drain dashboard and an owner for the deadline.

**Follow-ups**: How do you prove after the fact which contract each dispute used? Who decides that a change is "immaterial" to an approval, and is that rule written down before the release? What does the customer see while their run re-plans?

</details>

## Workflow design worksheet

Use this before you write a prompt or choose a framework. List every agent, tool and handoff in the workflow as a column, and answer every question for each. A blank cell is a decision you haven't made yet — and an empty **failure test** cell is a failure you will meet in production first.

| Column | The question it answers |
|---|---|
| **Contract** | What goes in and what comes out — typed, with the errors it can return, and which version? |
| **Source of truth** | Which system is authoritative for each input, and how old may its value be when this node acts? |
| **State transition** | Which state does this node move the workflow (or the action) from and to? |
| **Permission** | Which identity calls it, with which scope, on whose behalf — and what must it never be able to do? |
| **Deadline** | How long before it counts as failed, and what is the end-to-end budget it eats into? |
| **Retry behaviour** | Is it safe to retry? If it writes, what happens when the outcome is unknown? |
| **Completion evidence** | What authoritative evidence moves this node to done — and what is the customer told before then? |
| **Observable evidence** | Which span, action record, audit entry or external receipt proves what happened? |
| **Failure test** | Which injected fault proves the design works — and does it run in CI? |

```markdown
| Question            | Node 1 | Node 2 | Node 3 |
|---------------------|--------|--------|--------|
| Contract            |        |        |        |
| Source of truth     |        |        |        |
| State transition    |        |        |        |
| Permission          |        |        |        |
| Deadline            |        |        |        |
| Retry behaviour     |        |        |        |
| Completion evidence |        |        |        |
| Observable evidence |        |        |        |
| Failure test        |        |        |        |
```

The worksheet runs through the course as one learner journey: [Ch 16 §5b](#ch16/design-the-workflow) shows a completed example for the dispute-and-EMI request, [Ch 16's lab](#ch16/crash-after-commit), [Ch 4's green-spans lab](#ch04/green-spans) and [Ch 29's game day](#ch29/hands-on-lab) supply the broken executions, and [Ch 40's Simulation 5](#ch40/simulation-5) asks you to defend every row in front of a panel. Attach the filled worksheet to the ADR for any workflow that writes to another system.

## Architecture Decision Records

Record every significant decision so future teams — and auditors — know what was decided, why, and what was rejected.

```markdown
# ADR-017: Use a router with graph, vector and SQL retrieval for the RM knowledge assistant

**Status:** Accepted (2026-12-09) · **Deciders:** platform architect, RM product owner, MRM reviewer
**Context:** RMs ask relationship questions (exposure through group structures), policy questions,
and numeric questions. Vector-only retrieval failed 41% of relationship questions in evaluation.
**Decision:** A knowledge router sends questions to a graph (relationships), hybrid RAG (policy) and
SQL (amounts), combining results with citations.
**Alternatives considered:** vector RAG only (rejected: multi-hop failures); GraphRAG only
(rejected: weak on long policy text); fine-tuning (rejected: no citations, stale).
**Consequences:** + relationship-question success 41% → 88%; − graph maintenance and entity
resolution cost; routing accuracy becomes a monitored metric.
**Risks and mitigations:** stale graph → incremental updates + freshness checks; misrouting →
labeled routing suite in CI.
**Review trigger:** routing accuracy < 95%, or graph freshness lag > 24 h.
```

Good ADRs are short, dated, list rejected alternatives with reasons, state consequences honestly (including costs), and name the trigger that would reopen the decision.

## Technical defence: presenting to a review board

- **Five-minute structure**: problem and constraints (1 min) → decision and architecture (2 min) → why not the alternatives (1 min) → risks, failure handling and cost (1 min).
- **Anticipate the four standard questions** (Ch 41): why not simpler; worst case and what stops it; how you know it works; cost per outcome.
- **Separate facts, assumptions and opinions** explicitly; reviewers trust architects who label which is which.
- **Concede real weaknesses** and show the mitigation — it signals judgement, not insecurity.
- **Close with the decision you need** from the board, the evidence you'll bring back, and the review trigger.

## 🧭 Lead it: for managers and leaders

Make ADRs a required output of architecture work and keep them in the repository next to the code. In review boards, ask for rejected alternatives and review triggers on every proposal — they reveal whether a decision was made or merely adopted. Use the lab challenges as calibration exercises when promoting engineers to architect roles.

## Governance & security lens

ADRs are governance artifacts: they document why a design is acceptable, which risks were accepted and by whom, and when the decision must be revisited. Link them from the agent registry (Ch 36, Ch 39) and to the threat model (Ch 37), so model-risk and audit reviews can trace each control back to a decision.

## Interview-ready lines

- "A decision isn't made until the rejected alternatives are written down."
- "Every ADR needs a review trigger — the condition that reopens it."
- "Separate facts, assumptions and opinions when you defend a design."
- "Choose the simplest option that meets the constraints, then justify each addition."
