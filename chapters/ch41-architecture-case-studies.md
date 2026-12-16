# Chapter 41: Enterprise Architecture Case Studies

> Eight full design exercises at the scale real architects face. Four in banking — a customer-service platform for ten million customers, a knowledge platform over ten million documents, a real-time voice platform for 1,500 concurrent calls, and an autonomous financial-operations agent; three in other industries — healthcare prior authorization, retail at sale-day peak, and telecom network operations; and a capstone: the complete AI platform for a large bank. Each states the requirements, asks for deliverables, and gives a reference solution — including what was rejected and why.

> Last verified: 9 Dec 2026 · Ages fastest: named products and prices used in sizing. The designs and reasoning are stable.

## 🟢 Start here: how to use these cases

*Provenance: all eight cases are **[Original]** architecture challenges written for this course (Ch 40's labels).*

Treat each case as a take-home design exercise:

1. Read the **requirements** and write your own answer to the **deliverables** first — on paper or a whiteboard, 45–90 minutes.
2. Then open the **reference solution** and compare. It's one good answer, not the only one; where yours differs, check whether you can defend the difference.
3. Finally, answer the **follow-up questions** out loud — that's where interviews and design reviews actually probe.

Beginners can read the reference solutions as worked examples of how the course's chapters fit together; architects should attempt the design first. All examples use synthetic scenarios — no real customer or employer data. Case 8 is the one to finish with: it pulls the whole course into a single design.

![Eight case studies and what each exercises: four banking cases — customer service (platform, autonomy, sizing), knowledge intelligence (retrieval, permissions, evaluation), real-time voice (latency, GPUs, streaming) and financial operations (state machines, transactions, approvals); three cross-industry cases — healthcare (clinical safety, citations), retail (peak capacity, live prices) and telecom (blast radius, runbooks); and the capstone bank AI platform.](../assets/diagrams/ch41-case-map.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Modules A–J, especially Ch 10, 21, 24, 26, 32, 34, 36, 37, 40.
- **You will be able to:** produce architecture, component selection, capacity sizing, failure handling and security models for large agentic systems, and defend rejected alternatives.
- **Assessment:** complete one case end to end before reading its solution; score yourself with the Ch 40 rubric; present it to a peer acting as a skeptical review board.
- **📦 Required deliverable — Interview-ready design document:** your own solution to Case 8 (the complete bank AI platform), written before reading the reference, then annotated with what you'd change. Feeds Portfolio.

## Case 1 — Enterprise customer-service platform

**Requirements**: 10 million customers; 5,000 concurrent chat sessions at peak; account, card and loan agents; read and write operations; human approval for sensitive transactions; web, app and WhatsApp channels; English and Hindi.

**Deliverables**: architecture, component selection, capacity sizing, failure handling, security model.

<details markdown="1"><summary>Reference solution</summary>

**Architecture.** Channel adapters → conversation service (session state, streaming) → a **router** (intent classification, rules first, small model for ambiguity) → three **domain agents** (account, card, loan), each a single agent with tools, built as graphs with checkpoints → **tool gateway** with policy-as-code to core banking, cards and loan systems → **model gateway** routing most turns to a mid-size model and complex ones to a larger model → platform services: identity with on-behalf-of tokens, governed memory, tracing, evals, FinOps (Ch 36). Approval service for sensitive actions shows details from systems of record and confirms via app push or OTP.

**Why three domain agents behind a router, not one agent or a multi-agent swarm?** Separate tool sets and permissions per domain (separation of duties), smaller tool lists improve selection accuracy, and independent release cycles per product team. A swarm was rejected: handoffs between peer agents add cost and coordination failures without a measured benefit; cross-domain questions route sequentially through the router.

**Sizing (assumptions stated).** 5,000 sessions, a turn every 40 s → 125 turns/s. Per turn: ~2.5 model calls (router + agent steps), 3,000 prompt tokens (60% cached prefix), 200 output tokens → ~310 calls/s, ~940k prompt tokens/s (~375k uncached), ~62k output tokens/s. With 80% of calls on a mid-size model and 20% on a large one, that's a managed-API spend or a self-hosted fleet of the order of ~100 GPUs (Ch 32 method); the gateway lets you mix. Tool backends: ~2 tool calls per turn → 250 calls/s to core systems — rate limits and caches protect them. **Sensitivity:** the fleet scales roughly linearly with turn rate and calls per turn, and with uncached prompt tokens — a 40% cache hit rate instead of 60% adds about half again to prefill; confirm what "5,000 sessions" means (open vs actively typing) before anything else (Ch 32 §6b).

**Failure handling.** Checkpointed graphs resume after worker failure; idempotency keys on all writes; circuit breakers per backend with graceful degradation ("I can't access card services right now — here's what I can do"); model fallback only to evaluated models; human handoff with context; containment ladder and runbooks per agent (Ch 29).

**Security model.** Customer authentication by channel; agent acts with a token scoped to that customer and session; write tools constrained by design (own accounts, registered payees, limits); policy at the gateway; step-up authentication and customer confirmation for sensitive actions; no account data before identity verification; PII masking in traces; OWASP Agentic Top 10 threat model (Ch 37), with readers of untrusted content (uploaded documents) separated from actors.

**Rejected alternatives.** Fully autonomous refunds (rejected: approval until evidence supports L3); a single giant agent with all tools (tool-selection errors, permission sprawl); synchronous HTTP for long tool chains (timeouts and duplicates — Ch 6).

</details>

**Follow-ups**: How do you handle a customer who asks a card question in the middle of a loan conversation? What happens at 10× peak during a payments outage? How do you prove the card agent is ready for autonomous card blocking?

## Case 2 — Enterprise knowledge intelligence platform

**Requirements**: 10 million documents — PDFs, Excel, email archives and database extracts; permission-aware retrieval; hybrid vector, graph and SQL search; source citations and auditability; 20,000 employee users.

**Deliverables**: ingestion, indexing, retrieval, evaluation and data-isolation architecture.

<details markdown="1"><summary>Reference solution</summary>

**Ingestion.** Connectors per source with change capture; document classification; parsing by type (layout-aware OCR + VLM for complex PDFs, Ch 35; structured parsing for Excel; email threading); **permission metadata captured at ingestion** from source ACLs and kept in sync; freshness and supersession metadata; PII tagging; quarantine for untrusted uploads.

**Indexing.** Chunking by document structure (Ch 10); hybrid index — BM25 + dense vectors — with metadata filters for permissions, product, region, date and version; knowledge graph for entities and relationships (customers, accounts, counterparties, policies) built incrementally with entity resolution (Ch 11); SQL/semantic layer for numeric questions. Sizing: 10M documents × ~30 chunks ≈ 300M chunks; at 1,024-dim float vectors that's ~1.2 TB raw, so use quantized vectors or a disk-based index and shard by business domain.

**Retrieval.** A knowledge router (Ch 12) chooses vector, graph, SQL or a combination; **permission filtering inside the retrieval query**, not after — post-filtering leaks through counts, snippets and timing; reranking; answers generated only from permitted, current sources with sentence-level citations linking to document, version and location.

**Evaluation.** Retrieval recall@k and precision@k per source type; groundedness and citation accuracy; permission-violation tests (must be zero) with synthetic users of different entitlements; freshness violations; segment by department and language (Ch 33).

**Data isolation.** Index partitions per sensitivity tier; regulated data in dedicated partitions with separate keys; caches scoped per user entitlement set; audit log of every retrieval with user, query and documents returned.

**Rejected alternatives.** One giant vector index without metadata (no permissions, no freshness, poor recall on numeric and relational questions); fine-tuning a model on the corpus (no citations, no permission control, stale immediately); post-retrieval permission filtering (leaks).

</details>

**Follow-ups**: An employee changes department — how fast do their permissions apply to retrieval? A policy is superseded — how do you guarantee the old one stops being cited? How do you answer "total exposure to counterparties in sector X" correctly?

## Case 3 — Real-time voice AI platform

**Requirements**: 1,500 concurrent calls; Indian languages with Hindi-English code-switching; streaming transcription; multiple LLM backends; first-audio latency target ~1 s p95; strict infrastructure budget.

**Deliverables**: GPU sizing, concurrency model, streaming architecture, cost model.

<details markdown="1"><summary>Reference solution</summary>

**Streaming architecture.** SIP trunks → media gateway (echo cancellation, recording) → session actor per call → streaming VAD + semantic end-of-turn → streaming code-switch ASR → agent (harness, tools, policy) → streaming TTS → back to caller; barge-in stops playback within 200 ms (Ch 34).

**Concurrency model.** One lightweight session actor per call (async I/O), pinned to a node for media locality; ASR, LLM and TTS as separate GPU pools with their own autoscaling and admission control; session state checkpointed so a node failure transfers the call with context to another node or a human.

**GPU sizing (assumptions to validate).** ~40% caller speech → ~600 concurrent ASR streams typical, 1,500 peak; at ~150 streams per GPU → ~10–12 GPUs with headroom. LLM: one turn per ~10 s per call → 150 turns/s; 1,500 prompt tokens (mostly cached), 80 output tokens → ~12k output tokens/s; most turns on a small or mid-size model (a few replicas), complex turns routed to a larger model or managed API. TTS: ~600 concurrent streams typical at ~75 per GPU → ~8–10 GPUs, more at peak. Total in the order of 30–40 GPUs across pools, sized to peak hour with headroom.

**Latency budget.** Network 50–100 ms; end-of-turn 200–400; ASR finalization 100–200; LLM TTFT 200–400 (short cached prompts, small model); TTS first audio 100–200 → ~0.7–1.3 s. Co-locate everything in one region; pre-fetch account summary on identity verification.

**Cost model.** GPU-hours per pool × price, plus telephony per minute, plus managed-API spend for routed turns, divided by calls handled and by calls *resolved correctly* (Ch 38). Compare against the cost of a human-handled call; include transfer costs for calls the agent can't resolve.

**Rejected alternatives.** Speech-to-speech end to end for all flows (audit and guardrail limitations in regulated conversations); one shared GPU pool for all stages (noisy-neighbour latency spikes, Ch 32 §9); fixed silence timeouts (cut-offs, Ch 34 §9).

</details>

**Follow-ups**: How does the design change for 15,000 calls? What happens when the large-model API slows down mid-call? How do you evaluate ASR on code-switched telephony audio?

## Case 4 — Autonomous financial-operations agent

**Requirements**: reads customer information; checks eligibility and business policies; executes approved operations (e.g., limit changes, fee reversals); maintains audit evidence; supports rollback and escalation.

**Deliverables**: state machine, authorization model, human approvals, transaction boundaries, recovery strategy.

<details markdown="1"><summary>Reference solution</summary>

**State machine (deterministic, Ch 4).** `RECEIVED → CONTEXT_GATHERED → ELIGIBILITY_CHECKED → PROPOSAL_DRAFTED → POLICY_VALIDATED → (APPROVAL_PENDING) → EXECUTING → EXECUTED → RECONCILED`, with `REJECTED`, `ESCALATED`, `COMPENSATING`, `FAILED` branches. The model participates only in `CONTEXT_GATHERED` (summarizing) and `PROPOSAL_DRAFTED` (structured proposal with reasons and evidence); every other transition is code.

**Authorization model.** Agent identity plus delegated authority of the requesting channel; policy at the tool gateway checks eligibility rules, limits per operation type, velocity per customer, segment restrictions; four-eyes rules above thresholds; autonomy tiers per operation (fee reversal below ₹X autonomous after evidence; limit increases always approval-gated, Ch 20).

**Human approvals.** Approval requests show the proposal *and* system-of-record data, with the evidence the agent cited; timeouts escalate, never auto-approve; approver identity recorded.

**Transaction boundaries.** Each execution step is a single idempotent operation against the system of record with a key derived from the case ID; multi-step operations run as a saga with compensation per step (reverse fee reversal, restore previous limit); outbox pattern for events; reconciliation job compares intended and actual state.

**Audit evidence.** Decision record per case: inputs, retrieved policies with versions, proposal, policy decision, approver, execution results, configuration fingerprint (Ch 16 §5); append-only storage.

**Recovery.** Checkpoints after every state; on unknown outcome, query the system of record before retrying; compensation on partial failure; containment ladder and kill switch (Ch 29); batch work released in tranches with anomaly checks (Ch 25 §4).

**Rejected alternatives.** Letting the agent call execution APIs directly from a ReAct loop (unbounded, unauditable); one "god" credential for all operations (no least privilege); auto-approval on timeout (defeats the control).

</details>

**Follow-ups**: How do you roll back 300 limit changes executed overnight from a flawed proposal batch? How do you prove to model risk that the agent's eligibility decisions match policy? What changes if regulators require explanation of each decision to the customer?

## Beyond banking — three cross-industry cases

The same architecture patterns apply outside financial services, but each industry changes which constraint dominates. Interviewers outside banking will test whether you can carry the patterns across without carrying the banking assumptions.

## Case 5 — Healthcare: prior-authorization and clinical documentation agent

**Requirements**: a hospital network processes 20,000 prior-authorization requests a month to insurers; clinicians spend hours assembling evidence from records. The agent must gather evidence from the electronic health record (EHR), draft the submission against each insurer's criteria, and track the outcome. Patient data is protected health information under the applicable law (HIPAA in the US; India's DPDP Act and health-data rules elsewhere).

**Deliverables**: architecture, data access model, human-in-the-loop design, evaluation approach, what the agent must never do.

<details markdown="1"><summary>Reference solution</summary>

**What dominates:** clinical safety and privacy, not cost or latency. A wrong submission delays care; a hallucinated clinical fact is a patient-safety event.

**Architecture.** EHR access through standard FHIR APIs with the clinician's delegated authority (Ch 37 §6b) — the agent sees only the patients the requesting clinician can see. A **workflow with agentic steps** (Ch 3): retrieve criteria for the insurer and procedure (RAG over policy documents with versions), extract the matching evidence from the record (notes, labs, imaging reports, medications) with **per-fact citations to the source record**, draft the submission, and present it to the clinician for review. Submission to the insurer goes through the existing electronic channel after clinician sign-off. Outcome tracking and appeals drafting are separate, later steps.

**Human in the loop.** The clinician approves every submission (autonomy L2 — Ch 20); the agent never makes clinical judgments, only assembles and cites evidence and flags missing criteria. Review UI shows each criterion with linked evidence so review takes minutes, not a re-read of the record.

**Evaluation.** Criteria-coverage accuracy and evidence-citation correctness on a clinician-labelled set; zero tolerance for unsupported clinical facts (every claim must resolve to a record citation — checked automatically); approval rate and turnaround time vs baseline as business metrics.

**Must never.** Invent or infer clinical facts not in the record; submit without clinician sign-off; send PHI to a model or region outside the approved boundary (Ch 7 §8b); retain PHI in logs beyond policy.

**Rejected alternatives.** A fully autonomous submission agent (clinical and liability risk outweighs time saved); fine-tuning on patient records (privacy and governance burden; RAG with citations meets the need).

</details>

**Follow-ups**: How do you handle insurer criteria that change monthly? What do you do when the record contains contradictory information? How would you extend to automated appeals?

## Case 6 — Retail / e-commerce: shopping and service agent at sale-day peak

**Requirements**: an online retailer with 50 million customers wants a conversational shopping and order-service agent across app and web. Normal load is 2,000 concurrent conversations; the annual sale peaks at 40,000 for six hours. Order changes, returns and refunds must follow policy. Catalogue of 5 million products with prices and stock changing by the minute.

**Deliverables**: architecture, capacity plan for the peak, catalogue freshness design, cost model, failure handling.

<details markdown="1"><summary>Reference solution</summary>

**What dominates:** peak capacity and unit cost — a 20× spike for a few hours, on thin margins.

**Architecture.** Router → shopping agent (search, comparison, recommendations) and service agent (order status, returns, refunds), each with its own tools. **Product search is a retrieval system, not a model feature**: hybrid search over the catalogue with structured filters (price, size, availability) and a reranker; **price and stock are always fetched live** from the commerce APIs at answer time, never from the index (Ch 10 §7b — copy for search, call live for exact values). Catalogue changes flow by events into the search index within minutes. Refunds and returns go through policy-as-code tools with limits; anything outside policy hands off to a person.

**Peak plan (assumptions stated).** 40,000 conversations, a turn every 45 s → ~900 turns/s; ~2 model calls per turn; most routed to a small model (Ch 24), with prompts kept short and prefix-cached. Sensitivity: a turn every 30 s instead raises load by 50% (Ch 32 §6b). Capacity through provisioned throughput or reserved capacity booked weeks ahead, a second provider or region as fallback, and **graceful degradation modes** decided in advance: under pressure, shorten responses, switch recommendations to a cheaper non-LLM ranking, queue order-status questions to an FAQ path, and protect checkout-related flows first (Ch 38 §5). Load-test at 1.5× forecast peak before the sale.

**Cost model.** Cost per resolved conversation and per assisted order, compared with human contact cost and with conversion uplift measured by A/B test (Ch 43 §8b). Cache answers to identical high-volume questions ("where is my order" templates) keyed by customer.

**Failure handling.** If the model tier saturates, degrade before failing; if commerce APIs slow down, say so and stop rather than guessing prices or stock; refunds idempotent with keys.

**Rejected alternatives.** Putting prices in the vector index (stale prices are wrong answers and possibly consumer-law issues); a single large model for every turn (cost at peak).

</details>

**Follow-ups**: How do you prevent the agent from promising a delivery date the logistics system can't meet? How do you stop prompt injection via product reviews? What's your plan if the model provider has an outage at hour two of the sale?

## Case 7 — Telecom: network-operations (NOC) agent

**Requirements**: a telecom operator's network operations centre handles thousands of alarms a day across radio, transport and core networks. Engineers want an agent that correlates alarms, diagnoses probable causes from topology, logs and past tickets, and proposes — and for low-risk cases executes — remediation (restart a card, reroute traffic). An outage can affect millions of subscribers.

**Deliverables**: architecture, knowledge design, autonomy model, safety controls, evaluation.

<details markdown="1"><summary>Reference solution</summary>

**What dominates:** blast radius of actions on live infrastructure, and noisy, high-volume telemetry.

**Architecture.** Alarm stream → deterministic correlation and deduplication (rules and classical ML, not an LLM on raw alarms — volume and latency rule that out) → incident objects → diagnosis agent with tools: **network topology graph** (Ch 11 — which elements depend on which), log and metric queries, change calendar ("what changed?" — Ch 29 §4), similar past tickets (RAG), vendor runbooks. The agent produces a diagnosis with evidence and a remediation proposal drawn from an approved runbook catalogue.

**Autonomy model (Ch 20).** L3 autonomous only for runbook actions classified low-risk (restart a single non-redundant-path card during a maintenance window, clear a known transient alarm), within rate limits (no more than N actions per region per hour) and never during an active major incident; everything else proposed to an engineer with one-click execution through the same gated tool. Actions affecting redundancy or many subscribers always need approval.

**Safety controls.** Pre-execution checks in code: verify current state, check redundancy is healthy before touching a path, confirm no conflicting change in flight; post-execution verification with automatic rollback; a global kill switch for agent-initiated actions (Ch 29); full decision records.

**Evaluation.** Replay historical incidents with recorded telemetry (Ch 29 replay): diagnosis accuracy vs the engineer's root cause, time to diagnosis, proposed-action correctness; shadow mode in the live NOC for months before any L3 action.

**Rejected alternatives.** An LLM reading raw alarm streams (cost, latency, noise); free-form command generation instead of a runbook catalogue (unbounded actions on critical infrastructure).

</details>

**Follow-ups**: How do you stop an agent remediation loop from amplifying an outage? How do you keep the topology graph accurate? What changes when the agent must operate across two vendors' equipment?

## Case 8 — Capstone: the complete AI platform for a large bank

This is the question the whole course builds toward, and a realistic Principal / Staff AI Architect interview:

> *"You have been asked to architect the AI platform for a large bank. It needs to support GenAI, voice AI, document intelligence, autonomous workflows and traditional ML. You have a limited infrastructure budget, strict data-residency requirements and multiple business teams. Design the complete platform."*

**Deliverables**: take it from requirements through eight areas — (1) architecture and technology choices, (2) data and model infrastructure, (3) agent orchestration and platform design, (4) GPU and capacity calculations, (5) security and regulatory controls, (6) evaluation and production reliability, (7) cost and business ROI, (8) deployment and operational ownership. Allow 60–90 minutes; present it in 20.

<details markdown="1"><summary>Reference solution</summary>

**0. Clarify first (5 minutes).** Which workloads are first and what volume (contact-centre calls, document volumes, number of agents)? What does "strict residency" mean — in-country cloud allowed, or on-prem only for some data classes? Existing estate (cloud contracts, on-prem GPUs, data platform)? Budget envelope and timeline? Regulatory anchors (RBI RAAI guidance, final model risk guidance, DPDP, outsourcing and cloud guidelines)? State assumptions where answers aren't available. Assume here: in-country cloud regions allowed for most data, an on-prem zone required for the most sensitive classes, ~20 business teams, 3-year horizon.

**1. Architecture and technology choices.** One platform, layered (Ch 21): experience (channels, voice, approval surfaces) → agents and workflows → orchestration and harness → knowledge (RAG, graph, semantic layer, live APIs) → tools via gateway → enterprise systems; cross-cutting identity, policy, observability, evaluation, cost. **Hybrid deployment**: in-country cloud for most workloads, an on-prem zone for restricted data, one control plane across both (Ch 36). Key choices and why: a **model gateway** with a portfolio of models (managed in-country APIs plus self-hosted open models for restricted data and high-volume tasks — Ch 24); **MCP behind a tool gateway** for enterprise tools; graph-based orchestration with checkpoints for durable workflows; OpenTelemetry GenAI tracing. Rejected: single-vendor end-to-end platform (lock-in and residency gaps); every team bringing its own stack (ungovernable).

**2. Data and model infrastructure.** Lakehouse (Iceberg or Delta) with bronze/silver/gold, CDC from core banking, events from digital channels, data contracts, lineage, quality gates (Ch 10 §7b); entity resolution for customer and account; semantic layer with row-level security; feature store shared by classical ML and agents; document platform with OCR + VLM extraction and provenance (Ch 35); permission-aware indexes. One **model registry** for classical models, fine-tuned LLMs and prompts (Ch 24 §7b); classical credit, fraud and propensity models exposed to agents as tools.

**3. Agent orchestration and platform design.** Control plane: registry (owners, risk tiers), policy as code, identity and delegation, lifecycle gates, budgets (Ch 36, Ch 39). Data plane in **cells by risk tier**, statically stable. Golden-path templates so business teams build agents themselves; workflows by default, agents where the path varies (Ch 3); multi-agent only with a named justification. Voice as a separate real-time path (Ch 34) sharing the same agents, tools and policies.

**4. GPU and capacity.** Size each workload from business drivers with assumptions and sensitivity (Ch 32 §6b): e.g. voice at 1,500 concurrent calls (ASR, small LLM, TTS pools — Ch 34 §6), document intelligence as batch on the same GPUs off-peak, chat on managed in-country APIs with provisioned throughput for peaks. Self-host only where residency, volume or latency demands it; route most turns to small models; prefix caching and context budgets as first-class capacity levers. Plan the banking calendar peaks (Ch 38 §5) and DR capacity in a second in-country region (Ch 7 §8b). Present a range and a load-test plan, not one number.

**5. Security and regulatory controls.** OWASP Agentic Top 10 threat model per agent (Ch 37); delegation with attenuation for every tool call (Ch 37 §6b); policy at gateways, not in prompts; separation of readers and actors; egress control and DLP; customer-managed keys; residency enforced by org policy and gateway rules; autonomy per action class with approvals (Ch 20); one model-risk framework covering classical and GenAI (§M5 in Ch 40); decision records and audit trails; kill switches per agent and per tier; regulatory incident reporting built into the runbooks (Ch 29).

**6. Evaluation and production reliability.** Evaluation as a platform service: offline gates with pass^k and calibrated judges (Ch 17, Ch 33), shadow and canary releases with release manifests (Ch 7 §8c), online monitoring of task success and business outcomes, incident response and rescue playbooks (Ch 29, Ch 30), game days. SLOs per agent tier covering correctness as well as availability — task success, grounded answers and incorrect-action rate, with error budgets that freeze releases and lower autonomy when burned (Ch 18 §5c); graceful degradation designed in.

**7. Cost and business ROI.** Cost per successful task and per business transaction for every agent, attributed to teams with budgets and chargeback (Ch 38). Portfolio sequencing: early use cases chosen to build platform capabilities (internal assistants, document processing with review), autonomous high-risk use cases later (Ch 43). Business cases with ranges and sensitivity; realized benefits measured with comparison groups. Platform cost justified as shared capability — the alternative is 20 teams each paying for their own partial version.

**8. Deployment and operational ownership.** Platform team owns the control plane, gateways and golden paths; business teams own their agents, prompts, evals and outcomes; a risk forum approves tiers and residual risk (Ch 39). Infrastructure as code for both cloud and on-prem; one CI/CD path with evaluation gates; on-call for platform and for each critical agent; quarterly review of the model portfolio, radar and regulatory changes.

**Phasing (what you'd say last).** Months 0–6: platform foundation (identity, gateways, tracing, evals, data foundations for the first domains) plus two low-risk use cases. Months 6–18: voice and document intelligence, classical models as tools, first approval-gated actions, self-hosted capacity where residency requires. Months 18–36: higher autonomy where evidence supports it, broader team onboarding, cost optimization. Each phase has exit criteria.

**What the interviewer listens for.** Clarifying questions before boxes; numbers with assumptions; named rejected alternatives; security and evaluation designed in, not added at the end; a realistic phasing that admits what you'd defer.

</details>

**Follow-ups**: The budget is cut by 40% — what do you drop first? A regulator asks you to show every action an agent took for one customer last March — walk through how. A business unit refuses to use the platform and buys a vendor agent — what do you do? Two years in, the bank must be able to leave its main model provider within six months — what in your design makes that possible (Ch 36 §7b)?

## How to defend a case

For each case, be ready to answer four questions a review board will ask:

1. **Why this and not the simpler option?** (Ch 27)
2. **What's the worst thing that can happen, and what stops it?** (Ch 37, Ch 29)
3. **How do you know it works — today and next month?** (Ch 17, Ch 33)
4. **What does it cost per successful outcome, and what's the biggest lever?** (Ch 38)

## 🧭 Lead it: for managers and leaders

Use these cases as **templates for real proposals**: ask teams to present new agent initiatives in the same structure — requirements, architecture, sizing, failure handling, security model and rejected alternatives. Proposals that can't fill in each section aren't ready for funding.

## Governance & security lens

Every reference solution follows the same governance pattern: autonomy per action, policy outside the model, identity with delegation, decision records, evaluation before and after release, containment and recovery. When you design your own variant, check that you haven't dropped any of the six — that's the most common gap in interview answers and real proposals alike.

## Interview-ready lines

- "I separate deciding from executing: the model proposes, the state machine disposes."
- "Permission filtering belongs inside the retrieval query, not after it."
- "Size from turns and tokens, then show which assumption matters most."
- "Every write is idempotent and every multi-step operation has a compensation."
