# Chapter 41: Enterprise Architecture Case Studies

> Four full design exercises at the scale real architects face: a customer-service platform for ten million customers, a knowledge platform over ten million documents, a real-time voice platform for 1,500 concurrent calls, and an autonomous financial-operations agent. Each states the requirements, asks for deliverables, and gives a reference solution — including what was rejected and why.

> Last verified: 9 Dec 2026 · Ages fastest: named products and prices used in sizing. The designs and reasoning are stable.

## 🟢 Start here: how to use these cases

Treat each case as a take-home design exercise:

1. Read the **requirements** and write your own answer to the **deliverables** first — on paper or a whiteboard, 45–90 minutes.
2. Then open the **reference solution** and compare. It's one good answer, not the only one; where yours differs, check whether you can defend the difference.
3. Finally, answer the **follow-up questions** out loud — that's where interviews and design reviews actually probe.

Beginners can read the reference solutions as worked examples of how the course's chapters fit together; architects should attempt the design first. All examples use synthetic banking scenarios — no real customer or employer data.

![Four case studies and the chapters each one exercises: customer service (platform, autonomy, sizing), knowledge intelligence (retrieval, permissions, evaluation), real-time voice (latency, GPUs, streaming) and financial operations (state machines, transactions, approvals).](../assets/diagrams/ch41-case-map.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Modules A–J, especially Ch 21, 26, 32, 34, 36, 37, 40.
- **You will be able to:** produce architecture, component selection, capacity sizing, failure handling and security models for large agentic systems, and defend rejected alternatives.
- **Assessment:** complete one case end to end before reading its solution; score yourself with the Ch 40 rubric; present it to a peer acting as a skeptical review board.

## Case 1 — Enterprise customer-service platform

**Requirements**: 10 million customers; 5,000 concurrent chat sessions at peak; account, card and loan agents; read and write operations; human approval for sensitive transactions; web, app and WhatsApp channels; English and Hindi.

**Deliverables**: architecture, component selection, capacity sizing, failure handling, security model.

<details markdown="1"><summary>Reference solution</summary>

**Architecture.** Channel adapters → conversation service (session state, streaming) → a **router** (intent classification, rules first, small model for ambiguity) → three **domain agents** (account, card, loan), each a single agent with tools, built as graphs with checkpoints → **tool gateway** with policy-as-code to core banking, cards and loan systems → **model gateway** routing most turns to a mid-size model and complex ones to a larger model → platform services: identity with on-behalf-of tokens, governed memory, tracing, evals, FinOps (Ch 36). Approval service for sensitive actions shows details from systems of record and confirms via app push or OTP.

**Why three domain agents behind a router, not one agent or a multi-agent swarm?** Separate tool sets and permissions per domain (separation of duties), smaller tool lists improve selection accuracy, and independent release cycles per product team. A swarm was rejected: handoffs between peer agents add cost and coordination failures without a measured benefit; cross-domain questions route sequentially through the router.

**Sizing (assumptions stated).** 5,000 sessions, a turn every 40 s → 125 turns/s. Per turn: ~2.5 model calls (router + agent steps), 3,000 prompt tokens (60% cached prefix), 200 output tokens → ~310 calls/s, ~940k prompt tokens/s (~375k uncached), ~62k output tokens/s. With 80% of calls on a mid-size model and 20% on a large one, that's a managed-API spend or a self-hosted fleet of the order of ~100 GPUs (Ch 32 method); the gateway lets you mix. Tool backends: ~2 tool calls per turn → 250 calls/s to core systems — rate limits and caches protect them.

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
