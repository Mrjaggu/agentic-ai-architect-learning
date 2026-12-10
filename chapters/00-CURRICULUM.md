# Enterprise AI Architect — GenAI, Agentic Systems & AI Platforms

**Positioning goal:** Enterprise AI Architect — someone who can **design, implement, scale, secure, evaluate and defend an enterprise AI platform**: GenAI and LLM engineering, RAG and knowledge systems, agentic and multi-agent platforms, model serving and inference infrastructure, enterprise AI governance and production platform engineering. Not another framework developer, and not a 100-chapter encyclopaedia — every chapter earns its place by answering a question a senior architect is actually asked.

**The questions this course is built around:** Should this agent exist at all? How do we stop it making a wrong financial transaction? How do we operate 10,000 agents across business functions? How do we measure reliability of a non-deterministic system? How do we manage agent identities, permissions and credentials? How do we cut inference cost substantially without losing quality? How do we move a prototype into a regulated production environment? How do we prove an autonomous system is safe enough to operate?

**Who it's for (since Dec 2026):** six readers share one course — **Beginner, AI Engineer, Senior AI Engineer, Principal AI Engineer, Architect, and Manager / Leader**. Every chapter opens with a plain-language **🟢 Start here** and closes with a **🧭 Lead it** section for decision-makers; the **Reading path** selector at the top of each chapter folds away sections outside your path (nothing is removed). New to the field? Start with **Ch 0 — the Primer**.

> Last verified: 9 Dec 2026 · Ages fastest: chapter list and module scope as new chapters are added — see **What's New** for the changelog.

**Running thread:** every chapter adds a layer to one evolving design — **"An Enterprise Agentic AI Platform for a Bank"** — so by the end there is both deep conceptual confidence and a reference architecture you can defend in interviews, leadership discussions, and on LinkedIn.

**How we work each chapter (agreed):**
1. Interactive deep-dive discussion in conversation first
2. Then distilled into a polished chapter file in this folder before moving on
3. Labs are **multi-framework**: LangGraph as the primary reference stack, with comparative exposure to CrewAI, OpenAI Agents SDK, and MCP — because an architect compares frameworks; a developer marries one
4. No fixed timeline — the progress tracker below tracks where we are

**Per-chapter format (8-part template):** conceptual foundation → architecture and internals → industry adoption → trade-offs → production failure scenarios → interview preparation (Q&A, labelled by level in newer chapters) → hands-on lab → architect's defence — wrapped by 🟢 Start here, 🎯 Prerequisites/outcomes/assessment and 🧭 Lead it.

**Original per-chapter format:**
🟢 Start here (plain language, for every reader) → Concept → Why the industry needed it → Architecture → Design decisions → Trade-offs → How companies actually implement it → Hands-on lab → **Architect's take: how would you design this for a regulated bank?** → **Governance & security lens** — every chapter, not just Module F, closes by asking what can go wrong at this layer, which controls apply, and what question a risk review would ask — so governance and security are design-time habits, weighed in the same breath as scaling → **🧭 Lead it** (questions, metrics and decisions for managers). Every chapter carries a **freshness stamp** (*Last verified* = facts re-checked on that date; *Last reviewed* = last edited) and fast-ageing product names live in dated **📅 Current examples** boxes, so the concepts stay stable while the examples are refreshed quarterly. Chapters stay architect-level but each core concept carries a small code/config snippet to visualize it; full runnable implementations live in the labs (specs in each chapter) and in Gulli's book (see Reference Shelf).

---

**Build the Enterprise Banking Agent.** The course's flagship project is [one Python application](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) you grow over six milestones, from a designed workflow to a deployed service: (1) design the workflow, (2) ground it in bank policy, (3) add tools, memory and approval, (4) trace and break it, (5) evaluate and tune it, (6) deploy and defend it. Each milestone has a starting point, a design decision, a failure you reproduce on purpose and an observable result a command checks — `python -m bankagent milestone N`. It runs offline with Python's standard library, in Colab or locally, and deploys to AWS or Azure. The [50-agent routing exercise](#ch15/routing), the [crash-after-commit lab](#ch16/crash-after-commit) and the [green-spans lab](#ch04/green-spans) are the focused drills alongside it.

## Start Here

### What's New
The changelog: what changed in each release and how the course is kept current (quarterly Radar review, freshness stamps, Current-examples boxes).

### Chapter 0: Primer — Agentic AI From Zero
Seven ideas in plain language — model, token, context, prompt, tool, loop, evaluation — a worked end-to-end example, a glossary, and a reading plan for each of the six audiences.

---

## Module A — Foundations & Agent Design

### Chapter 1: The Evolution of AI Systems
GenAI → LLM apps → RAG → Agents → Agentic workflows → Agentic systems → Enterprise agent platforms. Why RAG alone wasn't enough; what actually makes something an agent; agent vs workflow vs chatbot vs autonomous system; where agents should NOT be used. The architectural limitation that forced each generation to emerge.

### Chapter 2: Anatomy of an AI Agent
The agent loop: reasoning, planning, tool selection, action, observation, reflection. Memory and state as first-class components. LLM ≠ agent — the LLM generates intelligence; the agent uses it to act. Lab: build a minimal agent loop from scratch (no framework) so every framework afterwards is demystified.

### Chapter 3: Agent Design Patterns — and When NOT to Use Them
ReAct, Plan-and-Execute, Reflection, Router, Supervisor, Hierarchical, Human-in-the-loop, Event-driven, Parallel, Sequential pipelines. The architect-level content: a decision framework for choosing patterns — and the strong default of *one good agent + tools* over premature multi-agent. Lab: same task implemented as ReAct vs Plan-and-Execute; compare cost, latency, failure modes.

---

## Module B — Orchestration, Harness & Backend Systems

### Chapter 4: Agent Graphs & State Machines
Nodes, edges, conditional routing, loops, checkpoints, interrupts, retries, durable execution. The central design question: should intelligence control the workflow, or should deterministic software control the workflow? Lab: LangGraph deep dive; then the same orchestration sketched in OpenAI Agents SDK and CrewAI to compare orchestration philosophies. **Release 3.10:** design state, contracts and completion before the graph — an authority map per field, accepted/pending/confirmed states, approvals bound to their inputs, constraints in state, a version policy for in-flight runs (§3b) — and the runnable "green spans, wrong outcome" lab (§9b).

### Chapter 5: Agent Harness Engineering
The environment around the agent that makes it reliable. Core principle: *put a frontier model into a badly designed agent system and you get a more articulate failure* — model quality matters less than the scaffolding around it. The five harness components as one interconnected design: tools, prompts, memory, orchestration, and human-in-the-loop placement. Plus: context assembly, tool policies, execution sandboxing, permissions, retries, timeouts, state persistence, cost control. Why the industry shifted from "clever prompts" to "reliable agent infrastructure."

### Chapter 6: Backend & System Design for Agent Services
How agent workloads differ from web request workloads — long-running (90s+), asynchronous, iterative, expensive to retry — and why the naive synchronous `POST /agent → agent.run()` pattern fails six ways: held-open connections, jobs lost on client disconnect, expensive retries, spinner-with-no-feedback UX, no cancellation, no progress recovery. The production reference architecture: async job submission API, job queues, worker pools, streaming (SSE/WebSockets) for progress, structured output handling, session management, checkpointing for resume, cancellation, rate limiting and cost controls. Lab: convert a synchronous agent endpoint into a queue + worker + streaming architecture (FastAPI-style, framework-agnostic principles).

### Chapter 7: Deploying Agent Systems — IaC, CI/CD, Cloud Runtime & Change Management
Taking the Chapter 6 architecture to the cloud. The fast-path/slow-path split as deployment shape: three containers (frontend / API / worker) where only the frontend is internet-reachable and the worker has no address at all — it only pulls from the queue; API and worker run the *same image* with different start commands so they can never drift; worker sized from job arrival rate × p95 run duration, memory per run and the queue wait-time target (≈2× the API was only the reference stack's starting guess). Infrastructure as Code: Terraform with workspaces (one config → isolated dev and prod stacks; never copy-paste environment folders — drift is found during incidents), remote state with locking, run-once bootstrap. CI/CD: GitHub Actions → AWS via OIDC (no long-lived cloud secrets anywhere; the environment-vs-branch token-subject trap), checks-then-deploy pipelines, approval gates as the entire promotion policy (`environment: prod` + required reviewer), tag-based prod promotion, never cancel a running deploy (state locks). Identity as the security boundary: execution role vs task role — "if it fails before the first log line, it's the execution role" — and the architect's line: *restricting an agent in the prompt is a request; restricting it in the task role is a fact.* Model access via workload identity (Bedrock-style, zero API keys); choosing models that *converge* in long tool-calling loops, not just emit valid tool calls. Production wiring: structured JSON logs → metric filters → alarms (an alarm on a pattern your logs don't emit can never fire), budget alarms because agent stacks spend quietly, tracing with spans + callbacks + explicit flush in background workers, and the verification rule — a green pipeline is not proof; run one real job end-to-end, because nothing before a real job ever calls the model. Testing agent apps in CI, in three layers: unit tests with deterministic model stubs for the machinery (state transitions, parsing, truncation), contract tests for tool, MCP and output schemas and SDK imports in the built image, and a versioned evaluation suite as the release gate for model behaviour — no brittle exact-string assertions on live model output. Lab: deploy the Chapter 6 stack to ECS/Fargate with Terraform + GitHub Actions across dev and prod. Ties forward to Ch16 (tracing), Ch17 (evals vs CI testing), Ch19 (identity-based agent security). **Release 3.2:** a cloud-neutral AWS / Azure / GCP capability map with private networking, landing zones, DR, encryption boundaries, GPU quotas and residency (§8b), and production change management — release manifests, shadow, canary, A/B, blue-green, rollback, MCP compatibility testing and reproducibility (§8c).

### Chapter 8: Context Engineering
The successor to prompt engineering: what should the agent see at this exact moment? Context selection, prioritization, compression, pruning, summarization, token budgets, long-context strategies, sub-agent context isolation. Lab: instrument a real agent's context window and optimize it.

### Chapter 9: Memory Architecture
Short-term, working, long-term, episodic, semantic memory — and when agents should NOT remember. The 2026 memory-framework landscape (Mem0, Letta, Zep, LangMem, Cognee) as an architect's comparison, not a tool tour. Privacy, staleness, wrong personalization, and security risks of bad memory design. Architect's take: memory design under RBI/DPDP constraints in a bank.

---

## Module C — Knowledge Architecture (your named focus area)

### Chapter 10: Enterprise RAG, Properly
Beyond naive RAG: chunking strategy as a design decision, hybrid search, reranking, metadata filtering, freshness, evaluation of retrieval quality, re-indexing without downtime. Where RAG sits as ONE knowledge source among several. **Release 3.2:** the data underneath — CDC, streaming and batch ingestion, data contracts and schema evolution, quality, lineage and provenance, lakehouse (Iceberg / Delta), feature stores, semantic layers, data mesh, freshness, and permission-aware retrieval with row-level security (§7b).

### Chapter 11: Knowledge Graphs & Graph RAG
Ontologies, entity relationships, graph databases, when a graph beats a vector store, Graph RAG and hybrid vector+graph retrieval. How to structure graph knowledge efficiently: schema design, entity resolution, incremental graph construction, cost of maintenance. Lab: build a banking-domain graph (Customer–Account–Transaction–Loan–Collateral–Merchant) and run graph-augmented retrieval against pure vector retrieval.

### Chapter 12: Agentic Retrieval & Knowledge Routing
The agent decides which knowledge source to use: vector DB vs knowledge graph vs SQL/semantic layer vs live APIs. Query planning, multi-hop retrieval, self-correcting retrieval. This chapter turns Modules B+C into one system — the Knowledge Router that becomes Portfolio Project 2.

---

## Module D — Tools, MCP & Multi-Agent

### Chapter 13: Tools, Function Calling & Agent Skills
Tool schemas as API design, structured outputs, tool selection failure modes, idempotency, tool result design (what the model should see back). Designing tools an LLM can actually use well. Plus Agent Skills (the SKILL.md open standard): packaged procedural knowledge with progressive disclosure — MCP connects, skills instruct — and their governance as a capability class. **Release 3.10:** contracts that tell the truth about outcomes — requested and executed versions, typed failure outcomes with valid next transitions, and acknowledgement versus completion (§3c).

### Chapter 14: MCP, A2A & the Agent Protocol Stack
MCP architecture: servers, clients, resources, tools, prompts, discovery, auth. Then the wider 2026 protocol stack an architect must be able to map: A2A (agent-to-agent), plus the emerging edges — AG-UI/A2UI (agent-to-user-interface), WebMCP, ACP/ANP — and which will matter for enterprises vs which are noise. The enterprise pattern: an MCP gateway in front of CRM / core banking / data platforms, with authentication, authorization, and audit at the gateway. Lab: build an MCP server for a mock core-banking API and put a policy-enforcing gateway in front of it.

### Chapter 15: Multi-Agent Systems
Supervisor, specialization, delegation, shared state, communication, conflict resolution, parallel execution — and the honest question first: do you actually need multiple agents? Framework comparison lab: the same multi-agent design in LangGraph vs CrewAI vs OpenAI Agents SDK, with an architect's evaluation matrix.

---

## Module E — Production AI (the credibility module)

### Chapter 16: Agent Observability & Traceability
Beyond logs/metrics/tracing: agent trajectories, spans across model calls, tool calls and sub-agents, token/cost/latency accounting, convergence and cache metrics. OpenTelemetry GenAI conventions as they actually stand (still Development status — pin versions). **Traceability**: the chain from an output back through context, sources, config version, the change that introduced it and its approver — built on a change ledger, decision records, replayable traces and tamper-evident storage. Observing agents you didn't build (coding agents' native telemetry, gateways, hooks). Slice-shaped regressions and the April 2026 Claude Code postmortem as a failure story. Lab: instrument the banking agent, build the change ledger, and catch a regression that only appears in long-idle sessions. **Release 3.9:** designing the workflow and its evidence together — workflow and action IDs, routing decision records, actions versus attempts, safe resume and audit records that survive trace sampling (§5b), with a runnable crash-after-commit lab that proves exactly one dispute after a worker dies mid-write (§12b).

### Chapter 17: Evals
The biggest missing skill in the market. Task / trial / transcript / outcome / grader vocabulary; grading the outcome state, not the transcript; code, model and human graders and LLM-as-judge calibration; **pass@k vs pass^k** (capability vs consistency); trajectory checks without over-specifying the path; capability suites graduating into regression suites; building suites from real failures and error analysis; evaluating harness and prompt changes per model; coding-agent and conversational (simulated-user) evals; CI, release and canary gates. Directly extends what you already built for Siddhi's quality scoring.

### Chapter 18: Reliability & Cost Engineering
Deterministic boundaries, structured output validation, retries, fallback models, circuit breakers, idempotency, error recovery, graceful degradation, model routing for cost, caching, prompt caching economics. Making an agent something an SRE team will accept in production. **Release 3.3:** agent SRE — correctness SLIs (task success, correct tool use, grounded answers, incorrect actions), SLOs and error budgets alongside availability and latency (§5c).

---

## Module F — Governance, Security & the Platform (capstone)

### Chapter 19: Security & Guardrails
Prompt injection, tool poisoning, data exfiltration, excessive autonomy — anchored to the OWASP Top 10 for Agentic Applications (2026). Agent identity as non-human identity (NHI) governance: credentials, scoping, rotation, and lifecycle for agents as first-class identities. Layered defense: input guardrails → agent → authorization → tools. RBAC/ABAC for tools, least-privilege tool grants (the Ch7 task-role principle generalized), auditability. Written for a regulated-bank threat model.

### Chapter 20: Autonomy Levels, Human-in-the-Loop & Governance
The autonomy ladder (assist → suggest → execute-with-approval → autonomous) and how to assign levels per action class (read customer data vs generate recommendation vs move money). Approval workflows, audit trails, model risk management — including RBI's FREE-AI framework (Aug 2025) and the 2026 draft Model Risk Management guidance (board-level MRMF, AI kill switches, third-party accountability) as the concrete regulatory anchor, plus DPDP and EU AI Act awareness.

### Chapter 21: The Enterprise Agentic AI Reference Architecture
The capstone. Layered architecture — Experience → Agent → Orchestration → Knowledge → Tools → Enterprise systems — with cross-cutting security, observability, evals, governance, and cost. Deliverable: a polished reference-architecture document + diagram set you can use in interviews and internal architecture forums. Extended with the Model Gateway, Agent Gateway, multi-tenancy, and agent lifecycle management as named platform capabilities, and an Agent Runtime layer diagram (Request → Context Builder → Policy Engine → Agent Runtime → Tool Execution → State Store → Checkpoint).

### Chapter 22: Interview Q&A Bank — What They Actually Ask
The short, say-it-first answers to the questions that recur across published 2026 interview banks, mapped to the chapters with the depth. The graded, level-labelled bank lives in Ch 40; this is the quick-recall companion.

### Chapter 23: End-to-End Case Studies — System Design Interview + Real Industry Stack
Part A walks one design question end to end the way you'd answer it live, with the probes interviewers push on; Part B maps a documented production system, element by element, to the course chapters.

---

## Module G — The Architect's Toolkit

Where Module F closes the build (the platform, governed), Module G is the reference material an architect reaches for once the platform exists: how to choose between models, how systems actually fail and what to do about it, how coordination scales past a handful of agents, how to defend a design choice, and how to read a fast-moving ecosystem without the course going stale.

### Chapter 24: Model Strategy & Multi-Model Architecture
Models as a portfolio, not one interchangeable choice. Model routing, multi-model architecture, fallback models, small-vs-large and cost-vs-quality-vs-latency trade-offs, open-source vs closed, self-hosted vs API, and RBI data-residency implications for a regulated bank. **Release 3.2:** traditional ML and MLOps — lifecycle, MLflow and registries, batch vs real-time inference, drift and retraining, model validation, prompting vs RAG vs fine-tuning, PEFT/LoRA, distillation and synthetic data (§7b). **Release 3.4:** eight interview questions on classical ML, feature engineering, imbalanced data, uplift and computer vision.

### Chapter 25: How Agentic Systems Fail
The unified failure taxonomy — reasoning, tool, context/memory, coordination, and infrastructure failures — indexing every failure story already told across Ch5/6/8/9/10/15/18 into one catalog with its mitigation pattern (retry, circuit breaker, timeout, fallback, graceful degradation, kill switch), plus the modes that don't have a home yet: wrong tool selection, agent disagreement, and cascading multi-agent failure.

### Chapter 26: Distributed Agent Systems
What changes when agents span independently-deployed services and teams instead of one backend (Ch6) or a small orchestrated set (Ch15): event-driven coordination, distributed state, message queues and event buses, saga patterns, and eventual consistency.

### Chapter 27: Architecture Decision Frameworks
The architect-vs-developer distinction, made explicit: nine "when do I use X vs Y" decisions (Workflow vs Agent, Single vs Multi-Agent, RAG vs GraphRAG, Vector DB vs Knowledge Graph, SQL vs Vector Retrieval, MCP vs API, Sync vs Async, Stateless vs Stateful, Short- vs Long-term Memory), each a table and a committed verdict cross-linked to where the full reasoning already lives — plus a Reference Architecture Pattern Gallery indexing the eight architecture diagrams already drawn across the course.

### Chapter 28: The Agentic AI Ecosystem & Radar
A consolidated technology-landscape map — orchestration, multi-agent frameworks, observability, evals, knowledge/retrieval, protocols and coding agents — plus the quarterly **Radar** (Adopt / Trial / Assess / Hold) for a regulated bank. Explicitly the fastest-aging chapter: technologies are examples, the concepts taught everywhere else are what's permanent.

---

## Module H — Operate & Recover

What to do once agents are live — when one breaks suddenly, when one underperforms chronically, and when the agents in question are the coding agents your engineers already use.

### Chapter 29: Agent Incident Response
The playbook for a running agent system that breaks: detect → contain → preserve evidence → assess blast radius → diagnose → remediate → verify → learn. The containment ladder (autonomy downgrade, queue pauses, write-tool freezes, credential revocation), the seven change surfaces and change-ledger bisection, trace replay, compensating actions, stepwise re-enablement, a runbook template, and Indian regulatory reporting clocks. Failure story: the July 2025 production-database deletion by a coding agent during a code freeze. **Release 3.9:** the PocketOS staging-to-production deletion as a design review (§6b), five production failures from public discussions as design exercises (§6c), and a crash-after-commit incident in the game day.

### Chapter 30: Rescuing a Broken Agentic System
The 90-day rescue for chronically underperforming agents: triage, *see it* (instrument, baseline, error analysis), *fix what matters* (eval suite, top three failure modes via the fix ladder, simplify), *make it operable* (gates, runbook, ownership), then keep / rebuild / retire. Includes the smell checklist and how to rescue a struggling coding-agent rollout.

### Chapter 31: Coding Agents in the Enterprise
Governing Claude Code, Codex, Copilot and peers as privileged actors in the software supply chain: threat model, seven control layers (managed policy, permission modes, sandboxing, hooks, git review, CI gates, deployment gates), environment separation, prompt injection, quality at scale, telemetry, and a phased bank rollout.

---

## Module I — Advanced AI Engineering

The infrastructure and engineering behind production AI.

### Chapter 32: Inference Engineering & GPU Architecture
Prefill vs decode, continuous batching, PagedAttention, KV-cache and prefix caching, quantization (FP8/INT8/INT4), speculative decoding, parallelism; TTFT/TPOT; GPU memory and throughput math; a worked sizing for 10,000 concurrent users on a 70B model with its assumptions and a sensitivity table; self-hosted vs managed economics.

### Chapter 33: Advanced Evaluation & Reliability Engineering
Metric catalogue per layer (task success, tool selection and argument accuracy, retrieval precision/recall, groundedness), judge calibration with kappa and cost-weighted false passes, pairwise and human evaluation, statistical confidence and sample sizes, offline vs online evals, dataset versioning.

### Chapter 34: Voice AI & Real-Time Agent Systems
Cascaded vs speech-to-speech, latency budgets per stage, end-of-turn detection, barge-in and full duplex, Hindi-English code-switching, a 1,500-call platform design, real-time guardrails and voice evaluation.

### Chapter 35: Multimodal & Computer-Use Agents
Document understanding with OCR + VLMs, tables, charts and units, multimodal RAG, computer-use and browser agents with containment, and a 100-page financial-document reconciliation design. **Release 3.4:** an interview exercise for Q&A over 200-page PDFs — OCR vs layout-aware extraction vs VLM, per element type, with indexing and evaluation (§6b).

---

## Module J — Enterprise Agent Platform Engineering

Operating agents as an enterprise-wide platform.

### Chapter 36: Enterprise Agent Platform & Control Plane
Registry, agent/model/tool gateways, runtime isolation, multi-tenancy, lifecycle, identity and secrets, policy as code, developer golden paths, billing — control plane vs data plane, cells and static stability so there's no single point of failure. **Release 3.3:** platform migration — wrapping legacy ML, strangler-style coexistence, vendor exit and model portability, decommissioning (§7b).

### Chapter 37: Agent Security Engineering — Threat Modelling
A six-step threat-modelling method mapped to the OWASP Top 10 for Agentic Applications (2026), worked through an agent with a payment API; indirect injection, malicious RAG documents, MCP compromise, cross-agent escalation, memory poisoning, exfiltration; zero-trust agent architecture and red-teaming. **Release 3.2:** identity delegation across agent chains — user vs agent identity, delegation vs impersonation, token exchange with attenuation and audience binding, confused deputy, separation of duties, revocation (§6b). **Release 3.3:** AI supply chain security — model provenance, signing, AI bills of materials, malicious MCP packages (§5b) — and data poisoning and retrieval security (§5c).

### Chapter 38: AI FinOps, Capacity Planning & Optimization
Cost per successful task and per business transaction, attribution, budgets and chargeback, ranked optimization levers, capacity planning for banking peaks, and diagnosing a 3× spend increase.

### Chapter 39: Agent Lifecycle, Governance & Operating Model
Inventory and risk tiers, roles and forums, lifecycle gates with evidence, shadow deployments and gradual autonomy, ROI and business-outcome measurement, grounded in 2026 adoption data.

---

## Module K — AI Architect Interview & Leadership Lab

Converting technical knowledge into architect-level decision-making.

### Chapter 40: The AI System Design Interview — Framework & Graded Question Bank
A 45-minute design framework, seven interview formats, a scoring rubric, and 98 graded questions (Senior AI Engineer → AI Architect → Staff/Principal) with model answers to reveal after you try — including a breadth round on data, ML, cloud, identity, change management and product — plus architecture review simulations, interview-report questions from public 2026 accounts (§6d), a 75-minute live build / POC round (§6e), a five-round project deep-dive simulator for each portfolio project (§6f), a rapid-fire round, an interview-intelligence log with provenance rules (§8b) and a practice plan.

### Chapter 41: Enterprise Architecture Case Studies
Eight full design exercises — four in banking (customer service at 10M customers, knowledge intelligence over 10M documents, real-time voice at 1,500 calls, autonomous financial operations), three cross-industry (healthcare prior authorization, retail at sale-day peak, telecom network operations) and a capstone: the complete AI platform for a large bank — each with deliverables, a reference solution, rejected alternatives and follow-ups.

### Chapter 42: Architecture Decision Lab, ADRs & Technical Defence
Eleven decision challenges (requirements → alternatives → trade-offs → hidden recommendation → failure scenarios → follow-ups), a reusable workflow design worksheet, the ADR template, and how to defend a design to a review board.

### Chapter 43: AI Strategy, ROI & Executive Communication
Use-case prioritization, honest ROI models, board-level risk framing, the one-page executive memo, and the questions executives always ask. **Release 3.2:** agent product management and adoption — build vs buy vs partner, process redesign, productivity vs automation ROI, cost of errors, resistance, product vs model metrics, realized benefits (§8b).

---

## Portfolio Projects (built along the way, not at the end)

### Project 1 — Enterprise Banking Agent Platform ⭐ flagship

Router + specialized agents (loan / account / card) with graph orchestration, RAG, MCP tool layer, memory, guardrails, observability, evals — served through the async queue + worker + streaming backend from Chapter 6, deployed with the IaC/CI-CD pipeline from Chapter 7. Starts in Module B, hardened in Modules E–F.

### Project 2 — Enterprise Knowledge Intelligence Platform

Routes each question to vector search, a knowledge graph or SQL. Built in Module C — demonstrates Graph RAG, hybrid retrieval, and knowledge architecture (your named strength area).

### Project 3 — Agent Evaluation & Observability Platform

Answers: which agent failed, why, at which step, with which tool, at what cost — and which approved change made that output possible. Built in Module E (traces, change ledger, pass^k-gated eval suites), extended with Ch 33's metric catalogue and judge calibration, and exercised in Module H's game day.

### Project 4 — Enterprise Agent Control Plane ⭐ platform signal

Registry, agent/model/tool gateways, identity and delegation, policy as code, lifecycle and budgets, deployed as two cells with static stability (Ch 36–39). Demonstrates that you understand the platform *behind* the agents.

### Project 5 — Real-Time Voice AI Platform

Streaming ASR (Hindi-English), LLM inference with routing and prefix caching, streaming TTS, barge-in, latency waterfall per turn, GPU sizing and cost model (Ch 32, Ch 34) — the complete path from raw audio to a real-time AI decision. All projects use synthetic banking data and mock APIs; no employer or customer information.

---

## Architect competency assessment

Every major chapter produces at least one tangible deliverable (listed as **📦 Required deliverable** in its 🎯 section). Together they form the evidence for the five portfolio projects. The test for each: **a reviewer should be able to inspect it and understand what you personally designed and implemented** — not just what you read.

For every topic, the bar is the same five verbs: **can you explain it, implement it, debug it, scale it, and defend the decision in front of an interviewer?** The deliverables below are the evidence for the middle three; Ch 40's question bank and project deep dives test the first and last.

| Chapter | Required deliverable | Feeds |
|---|---|---|
| Ch 4 | Working agent workflow | Project 1 |
| Ch 7 | Deployed stack and release manifest | Project 1 |
| Ch 10 | Retrieval benchmark report | Project 2 |
| Ch 14 | Secured MCP server | Project 1 |
| Ch 16 | Trace dashboard | Project 3 |
| Ch 17 | Evaluation dataset and report | Project 3 |
| Ch 18 | SLO and error-budget policy | Project 3 |
| Ch 21 | Architecture diagram and ADR | Project 1 |
| Ch 29 | Runbook and game-day report | Project 3 |
| Ch 32 | Capacity and cost spreadsheet | Project 5 |
| Ch 33 | Evaluation dataset and report | Project 3 |
| Ch 34 | Latency and concurrency benchmark | Project 5 |
| Ch 36 | Architecture diagram and ADR | Project 4 |
| Ch 37 | Threat model and mitigation matrix | Project 1 |
| Ch 38 | Cost model | Project 4 |
| Ch 40 | Interview-ready design document | Portfolio |
| Ch 41 | Interview-ready design document | Portfolio |
| Ch 43 | Business case and executive memo | Portfolio |

## Framework Exposure Map (multi-framework lab plan)

| Framework / stack | Role in curriculum | Chapters |
|---|---|---|
| No framework (raw loop) | Demystification | 2 |
| LangGraph (+ LangSmith) | Primary reference stack | 3, 4, 12, 15, 16, 17 |
| FastAPI + queue/worker stack | Agent backend reference | 6, and Project 1 |
| Terraform + GitHub Actions + ECS/Fargate + Bedrock | Deployment reference | 7, and Project 1 |
| OpenAI Agents SDK | Orchestration-philosophy contrast | 4, 15 |
| CrewAI | Role-based multi-agent contrast | 15 |
| MCP | Enterprise tool layer | 14, and Project 1 |
| OpenTelemetry GenAI + Langfuse | Tracing, traceability and eval mining | 16, 17, Project 3 |
| Coding agents (Claude Code, Codex) | Governed developer tooling (Ch 31); rescuing a struggling coding-agent rollout (Ch 30 §9) | 31, 30 |
| vLLM / SGLang / TensorRT-LLM | Self-hosted inference and GPU sizing | 32, Project 5 |
| Real-time voice frameworks (LiveKit Agents, Pipecat) + Indic ASR/TTS | Streaming voice agents | 34, Project 5 |
| Cloud agent platforms (AgentCore, Google Agent Platform) vs open components | Platform build-vs-buy comparison | 36, Project 4 |

---

## Curriculum freeze (from Release 3.2)

The chapter list is now **frozen at 44 chapters (Ch 0–43) in 11 modules**. Further releases deepen existing chapters, hold every major chapter to its 📦 required deliverable (see the Architect competency assessment), grow the interview bank toward 100–120 quality questions, refresh current examples and the radar — and, above all, turn the five portfolio projects into working implementations. Depth of implementation and the ability to defend the architecture matter more than more chapters.

## Staying current

- **What's New** — the changelog, plus a monthly **What's Changing in AI Architecture** review answering five questions per development (what emerged, what problem it solves, what companies are adopting, what new problems it brings, adopt / wait / avoid).
- **Interview bank refresh** — monthly: new public interview reports and your own interview log are reviewed; a question is added only if it tests a decision the bank doesn't already cover, with a model answer and a provenance label (Ch 40 §8b).
- **Ch 28 Radar** — quarterly Adopt / Trial / Assess / Hold stances; proven production practice is kept separate from emerging concepts.
- **Freshness stamps** on every chapter and **📅 Current examples** boxes for fast-ageing names.

## Reference Shelf

Two books mapped against this curriculum (both cross-checked 2026-08-29; their unique contributions folded into the chapters noted):

- **Gulli, *Agentic Design Patterns*** (Springer) — 21 hands-on patterns with runnable code; best used as the *implementation companion* to Modules A–D. Unique material absorbed: goal setting & monitoring + reasoning techniques (→ ch2), prompt chaining & prioritization (→ ch3), learning & adaptation (→ ch9), exploration/discovery + GUI agents (→ ch21 watchlist). Its chapters on tool use, MCP, A2A, memory, guardrails, and evals pair directly with ch13, 14, 15, 9, 19, 17.
- **Biswas & Talukdar, *Building Agentic AI Systems*** (Packt) — strongest on classical foundations and trust: deliberative/reactive/hybrid architectures + BDI (→ ch2), knowledge representation & reasoning theory (background for ch11), the Coordinator-Worker-Delegator model (→ ch3/15), and transparency/explainability/bias (→ ch20). Read Part 1 for interview-grade theoretical vocabulary; skim Part 3 alongside Module F.
