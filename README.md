# Hi there 👋 I'm Ajay Jangid

### 🚀 AI Architect | GenAI | Agentic AI | Enterprise AI Systems

An **AI Architect** with **7+ years of experience** across Artificial Intelligence, Machine Learning, NLP, Search, and Information Retrieval. Specializing in designing, architecting, and scaling production-grade **Generative AI, Agentic Workflows, and Multi-Agent Systems** for enterprise platforms.

* 🧠 **Core Focus:** Agentic AI Systems, Multi-Agent Orchestration, RAG Architecture, Knowledge Graphs, Model Context Protocol (MCP), and LLM Observability & Evals.
* 🎯 **Mission:** Building deterministic, reliable, and enterprise-ready AI platforms that solve real-world problems.

📫 **Let's Connect:** [LinkedIn](https://www.linkedin.com/in/ajayjangid21/) | [Medium](https://medium.com/@jangidajay271) | [Email](mailto:jangidajay271@gmail.com)

---

📖 **Read the Chapters in the Interactive Reader:**  
👉 **[Click Here to Open the Live Reader on GitHub Pages](https://mrjaggu.github.io/agentic-ai-architect-learning/)**

---

# 📚 Enterprise AI Architect — GenAI, Agentic Systems & AI Platforms

Welcome to the **Enterprise AI Architect** programme! This repository features a 43-chapter learning program (plus a beginner primer) designed to train Enterprise AI, Agentic AI and AI Platform Architects — people who can design, implement, scale, secure, evaluate and defend an enterprise AI platform — and, since Dec 2026, written for six readers: **Beginner, AI Engineer, Senior AI Engineer, Principal AI Engineer, Architect, and Manager / Leader**. Every chapter opens with a plain-language 🟢 *Start here* and closes with a 🧭 *Lead it* section for decision-makers; the reader's **Reading path** selector folds away sections outside your path. See **What's New** in the reader for the changelog.

---

## 🎯 Positioning Goal
Become an **Enterprise Agentic AI / AI Platform Architect**—someone who designs the complete enterprise ecosystem, not just another framework developer.

Throughout the chapters, we build and refine one evolving design: **"An Enterprise Agentic AI Platform for a Bank."** By the end, you will possess deep conceptual confidence and a robust reference architecture you can defend in technical interviews, leadership discussions, and on LinkedIn.

---

## 🗂️ Repository Structure

```
index.html                # Built reader -- what GitHub Pages serves
Agentic-AI-Reader.html    # Standalone reader with companion course text embedded
chapters/                 # All chapters + curriculum index + What's New (source of truth, plain Markdown)
  00-CURRICULUM.md
  whats-new.md
  ch00-primer.md
  ch01-evolution.md
  ...
  ch43-strategy-roi-executive.md
assets/diagrams/          # SVG visuals, generated from reader/diagram_specs.py
reader/                   # Build tooling for the interactive reader
  build_reader_v2.py      # python3 reader/build_reader_v2.py regenerates diagrams + index.html
  diagrams.py             # SVG renderer (one shared visual style)
  diagram_specs.py        # every diagram, described as editable data
  reader-base.css
  reader-shell.js
  courses.json            # Course catalog and cross-course links
  courses.js              # Shared catalog, topic reader, search and progress
  courses.css
  content/                # Imported lesson snapshots loaded on demand
  import_course.py        # Import the chapter-based handbook HTML format
.github/workflows/        # Auto-deploys index.html to GitHub Pages on push to main
```

Read the chapters as plain Markdown right here on GitHub, or open the built reader above for diagrams, search, and progress tracking.

---

## 📚 Curriculum Modules

### 🟢 Start Here
* **What's New** – The changelog and how the course is kept current (quarterly Radar review, freshness stamps on every chapter).
* **Chapter 0: Primer — Agentic AI From Zero** – Seven core ideas in plain language, a glossary, and a reading plan for each role.

### 🧱 Module A — Foundations & Agent Design
* **Chapter 1: The Evolution of AI Systems** – GenAI, LLM apps, RAG, and the rise of Agentic Workflows.
* **Chapter 2: Anatomy of an AI Agent** – Reasoning, planning, tool selection, action, observation, and reflection.
* **Chapter 3: Agent Design Patterns** – ReAct, Plan-and-Execute, Reflection, Router, Supervisor, and when NOT to use them.

### ⚙️ Module B — Orchestration, Harness & Backend Systems
* **Chapter 4: Agent Graphs & State Machines** – Nodes, edges, loops, interrupts, and durable execution (LangGraph, CrewAI, OpenAI Agents SDK).
* **Chapter 5: Agent Harness Engineering** – Building reliable scaffolds (context assembly, tool policies, sandboxing, cost control).
* **Chapter 6: Backend & System Design for Agent Services** – Async job submission APIs, streaming (SSE/WebSockets), worker pools, and checkpointing.
* **Chapter 7: Deploying Agent Systems** – Infrastructure as Code (Terraform), CI/CD (GitHub Actions), and secure cloud runtimes (ECS/Fargate).
* **Chapter 8: Context Engineering** – Context selection, token budgets, compression, and sub-agent context isolation.
* **Chapter 9: Memory Architecture** – Short-term, working, episodic, and semantic memory under privacy and security constraints (DPDP/RBI).

### 🧠 Module C — Knowledge Architecture
* **Chapter 10: Enterprise RAG, Properly** – Hybrid search, reranking, metadata filtering, and zero-downtime reindexing.
* **Chapter 11: Knowledge Graphs & Graph RAG** – Entity relationships, graph databases, and combining vector & graph retrieval.
* **Chapter 12: Agentic Retrieval & Knowledge Routing** – Intelligent, self-correcting query planning across multi-hop data sources.

### 🔌 Module D — Tools, MCP & Multi-Agent
* **Chapter 13: Tools, Function Calling & Agent Skills** – Tool schema design, structured outputs, idempotency, and the `SKILL.md` standard.
* **Chapter 14: MCP, A2A & the Agent Protocol Stack** – Model Context Protocol (MCP), agent-to-agent (A2A) integration, and enterprise gateways.
* **Chapter 15: Multi-Agent Systems** – Specialization, collaboration, state management, and framework comparisons.

### 📈 Module E — Production AI
* **Chapter 16: Agent Observability & Traceability** – Trajectory tracing, OpenTelemetry GenAI conventions, the change ledger and traceability chain, and observing coding agents you didn't build.
* **Chapter 17: Evals** – Tasks, trials and outcome-state grading, pass@k vs pass^k, LLM-as-judge design, evaluating harness changes, and regression gating.
* **Chapter 18: Reliability & Cost Engineering** – Output validation, model routing, caching economics, SRE metrics, and fail-closed circuits.

### 🛡️ Module F — Governance, Security & the Platform
* **Chapter 19: Security & Guardrails** – Prompt injection, tool poisoning, and Non-Human Identity (NHI) governance (OWASP Top 10 for LLMs).
* **Chapter 20: Autonomy Levels, Human-in-the-Loop & Governance** – Human gatekeepers, kill-switches, and risk compliance.
* **Chapter 21: The Enterprise Agentic AI Reference Architecture** – Designing the complete Blueprint for a regulated banking environment.
* **Chapter 22: Interview Q&A Bank** – What leadership and engineering panels actually ask during architect interviews.
* **Chapter 23: End-to-End Case Studies** – Real-world system design interview blueprints and production stacks.

### 🧰 Module G — The Architect's Toolkit
* **Chapter 24: Model Strategy & Multi-Model Architecture** – Model routing, fallback models, small vs. large, cost/latency/quality trade-offs, and data residency.
* **Chapter 25: How Agentic Systems Fail** – A unified failure taxonomy indexing every failure story in the curriculum, plus the mitigation pattern for each.
* **Chapter 26: Distributed Agent Systems** – Event-driven coordination, distributed state, message queues, saga patterns, and eventual consistency across services.
* **Chapter 27: Architecture Decision Frameworks** – Nine "when do I use X vs. Y" decisions, plus a reference-architecture pattern gallery.
* **Chapter 28: The Agentic AI Ecosystem & Radar** – A technology-landscape map plus a quarterly Adopt / Trial / Assess / Hold Radar, explicitly the fastest-aging chapter in the course.

### 🚑 Module H — Operate & Recover
* **Chapter 29: Agent Incident Response** – Detect, contain, preserve, diagnose, remediate, verify, learn: the playbook for a running agent system that breaks.
* **Chapter 30: Rescuing a Broken Agentic System** – A 90-day rescue plan: error analysis, the fix ladder, and keep / rebuild / retire.
* **Chapter 31: Coding Agents in the Enterprise** – Governing Claude Code, Codex and Copilot: control layers, environment separation, agentic software engineering, and a phased rollout.

### ⚡ Module I — Advanced AI Engineering
* **Chapter 32: Inference Engineering & GPU Architecture** – Prefill vs decode, batching, KV cache, quantization, speculative decoding, and GPU sizing for 10,000 concurrent users.
* **Chapter 33: Advanced Evaluation & Reliability Engineering** – Per-layer metrics, judge calibration, pairwise and human evaluation, and statistical confidence.
* **Chapter 34: Voice AI & Real-Time Agent Systems** – Latency budgets, turn-taking, barge-in, Hindi-English code-switching, and a 1,500-call platform.
* **Chapter 35: Multimodal & Computer-Use Agents** – Document understanding with provenance, multimodal RAG, and contained computer-use agents.

### 🏗️ Module J — Enterprise Agent Platform Engineering
* **Chapter 36: Enterprise Agent Platform & Control Plane** – Registry, gateways, runtime isolation, multi-tenancy, lifecycle, and no single point of failure.
* **Chapter 37: Agent Security Engineering — Threat Modelling** – A threat-modelling method mapped to the OWASP Top 10 for Agentic Applications (2026).
* **Chapter 38: AI FinOps, Capacity Planning & Optimization** – Cost per successful task, attribution, chargeback, optimization levers, and peak planning.
* **Chapter 39: Agent Lifecycle, Governance & Operating Model** – Risk tiers, lifecycle gates, shadow deployments, gradual autonomy, and ROI.

### 🎤 Module K — AI Architect Interview & Leadership Lab
* **Chapter 40: The AI System Design Interview** – A 45-minute framework, scoring rubric, and 30 graded questions (Senior → Architect → Principal) with model answers.
* **Chapter 41: Enterprise Architecture Case Studies** – Four full designs: customer service, knowledge intelligence, real-time voice, financial operations.
* **Chapter 42: Architecture Decision Lab, ADRs & Technical Defence** – Nine decision challenges with hidden recommendations, and the ADR template.
* **Chapter 43: AI Strategy, ROI & Executive Communication** – Use-case prioritization, honest ROI, board risk framing, and the one-page memo.

## 🧪 Portfolio Projects
1. **Enterprise Banking Agent Platform** — multi-agent, orchestration, MCP, governance
2. **Knowledge Intelligence Platform** — GraphRAG, SQL, vector and hybrid retrieval
3. **Agent Evaluation & Observability Platform** — tracing, evaluation, reliability
4. **Enterprise Agent Control Plane** — registry, gateway, identity, policy, lifecycle
5. **Real-Time Voice AI Platform** — ASR, LLM inference, streaming, concurrency, GPU sizing

## Maintaining the course catalog

[Courses](https://mrjaggu.github.io/agentic-ai-architect-learning/#courses) lists every entry in `reader/courses.json`. The Agentic AI reader retains its chapter links and progress. Other courses use `#course-id/lesson-id/topic-id`. For example, `#rag/17/17-2` opens retrieval metrics. Keep these IDs stable because bookmarks and browser-local progress depend on them.

To refresh RAG, rebuild the original handbook in its own repository, then run these commands from this repository.

```bash
python3 reader/import_course.py rag /path/to/RAG-learning/index.html
python3 reader/build_reader_v2.py --catalog-only
```

All courses use the same full-width reading layout. The left sidebar lists modules, the center holds the reading material, and the right outline links to sections or topics. On smaller screens, use the sidebar menu and the outline button in the bottom bar. Keep new course content inside this shared frame.

To add another course, add a catalog entry with a unique lowercase ID, title, description and highlights. Optional fields include the original source URL, related Agentic chapter IDs mapped to lesson numbers, and an interview practice link. Use the importer for trusted local HTML with the same chapter format. For other formats, supply `reader/content/<id>.json` with the same lesson and topic structure as the RAG snapshot. Topic bodies are rendered as HTML, so review imported markup before publishing.

Use a full build after editing Agentic Markdown or diagrams. The catalog-only build reuses the existing Agentic chapter HTML. Publish the updated JSON with both reader outputs. Both HTML outputs embed the catalog and lesson bodies together so a stale JSON response cannot break lesson links. Mermaid diagrams and web fonts still use external resources.

### RAG deep dives

The RAG import applies the editorial additions in `reader/rag_depth.py` after parsing the companion handbook. Edit that file for the integrated course, then repeat the import and catalog build above. Existing topic links remain stable. The standalone RAG repository retains its original content.

For a practical starting point, open the [evidence lab](https://mrjaggu.github.io/agentic-ai-architect-learning/#rag/17/evidence-lab). Use the Deep dive filter on the course overview to find the extended topics.

### Part IX · Production RAG engineering

Lessons 29–34 cover vector indexing, retriever training, GraphRAG, distributed ingestion, capacity planning and a policy assistant. The integrated reader adds them from `reader/rag_engineering.py` during import. The original companion repository stays independent.

Run `python3 labs/rag-platform.py` with Python 3.10+ for the synthetic, package-free evidence and replay lab. The import embeds this file in Lesson 34. Re-import and rebuild after editing it. The sample sizes are assumptions, not measured production results.

## Interview academy

The [design library](https://mrjaggu.github.io/agentic-ai-architect-learning/#system) has 30 scenario briefs. Each has a 60-minute mock, worked design and 15-minute review board. Each knowledge check includes two choices and an explanation that can be opened directly. Scores, learning progress and checklists stay in browser storage on the current device. Clearing site data removes them. The rubric is self-assessed.

- Maintain the matching scenario in `reader/design-checks.txt` with the case title, correct branch (yes or no), question and explanation. Two optional final fields override the yes and no labels for that scenario.
- Edit the ordered rows of `reader/design-cases.txt` to maintain cases. The ten pipe-separated fields are title, brief, clarification, flow, design, sizing, constraint change, recovery, measures and related chapter. Append new cases to preserve numeric bookmarks and update the count check in `reader/academy.py`.
- Edit `reader/academy.py` for governance and inference lessons. The build embeds `labs/approval-gate.py` and regenerates the three JSON snapshots. Commit the snapshots and both HTML outputs.
- The tracker is editorial. Check sources, document changes and update the review date and checklist key in `reader/practice.js` at each review. Confirm entity-specific applicability with your compliance team.
- Run `python3 reader/build_reader_v2.py` with Markdown and Beautiful Soup installed. Run `python3 labs/approval-gate.py` for the offline synthetic exercise.
- For DOM regression checks, install jsdom 26 in a development environment and run `node tests/reader-smoke.cjs` from the repository root. The checks exercise both builds without network or live model calls. Browser layout and Mermaid rendering require separate visual checks.

### System design walkthroughs

Each reference solution combines a request path, a decision map, a worked scenario, a failure view, a runnable Python exercise and a capacity challenge. The map is rendered with HTML and CSS, including in the standalone reader.

Keep the case order aligned in `reader/design-cases.txt`, `reader/design-decisions.txt`, `reader/design-stress.txt` and the numbered examples in `labs/design-examples.py`. The build checks the case names, counts and example IDs. Run `python3 labs/design-examples.py` for all 30 synthetic examples and the normal reader build to publish the updated exercises.
