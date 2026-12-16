# What's New in the Course

> The field moves monthly; this page is how the course keeps up. Newest release first.

> Last verified: 16 Dec 2026 · Updated with every content release.

## 16 December 2026 — Architecture interview practice

Choose from [30 design rounds](#system), [regulated AI architecture](#governance) and [inference engineering](#inference). Start with a brief, compare the reference design and defend a changed constraint. The [readiness dashboard](#readiness) stores self-assessments in your browser. Use [calculators](#calculators) for sizing and [incident drills](#failures) for recovery decisions.

The [source tracker](#tracker) separates final RBI model-risk guidance from the voluntary RAAI reference. Check current applicability before using any example as policy.

## 🟢 Start here: how to read this page

**Read the course before?** The table below shows what changed and where. **New here?** Start with the **Primer (Ch 0)**, then pick your role in the **Reading path** selector at the top of each chapter.

Every chapter now shows a freshness stamp:

- **Last verified** — facts re-checked against current sources on that date.
- **Last reviewed** — chapter last edited then; double-check named products and figures.

## December 2026 — Release 3.12: When may an agent act?

Start with [Chapter 4](#ch04) and run `python -m bankagent milestone 1` from the bank-agent directory. Compare a charge lookup with an explicit dispute request. Resume before and after a pending charge posts, then inspect what happened at the provider.

- [Chapter 13](#ch13) maps customer wording to permitted operations. [Chapter 15](#ch15) contrasts an EMI date lookup with a proposed purchase conversion.
- The evaluation now checks provider records, corrects five complaint labels and adds five cases covering negation, questions and withdrawal. On these 41 synthetic cases the offline baseline passes 25 and the revised router passes 39. The earlier 36-case scores used different labels.
- [Chapter 40](#ch40) adds a timed design defence. Bring evidence of zero unintended writes and one submission after valid authorization.

## December 2026 — Release 3.11: Build the Enterprise Banking Agent

The course's labs now add up to **one application you build**. An external comparison with a build-first course found the topics covered but the build experience scattered; this release ties the architecture depth to a single, deployable project.

- **[`bank-agent/`](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent)** — a Python application grown over six milestones: design the workflow, ground it in policy, add tools, memory and approval, trace and break it, evaluate and tune it, deploy and defend it. Each milestone has a starting point, a design decision, a failure to reproduce and an observable result that `python -m bankagent milestone N` checks. Nine acceptance tests run in about three seconds.
- **Runs anywhere**: standard library only, offline by default with a deterministic model, or any OpenAI-compatible LLM through three environment variables. **[SETUP.md](https://github.com/Mrjaggu/agentic-ai-architect-learning/blob/main/bank-agent/SETUP.md)** has a Colab path (a ready notebook) and a local path.
- **What the application includes**: a workflow with explicit action states; versioned, permission-filtered retrieval; the bank's tools behind a small MCP server (2026-07-28 and 2025-11-25); memory with an authority map; approvals bound to their inputs, with expiry and revalidation; reconciliation after a timeout; OTel-shaped traces and a hash-chained audit log; an HTTP service with separate approver identity.
- **Experiments**: the retrieval ladder (filters take superseded or staff-only results from 55% of queries to 0%; rewrite and reranking take section MRR from 0.67 to 1.00), a hand-written router versus an optimised one on held-out messages (DSPy with the optional extras and an LLM), and latency-first versus quality-first with time split into retrieval, tools and model.
- **Evaluation from the same app**: a before-and-after report (task success 56% → 94% on 36 cases, driven by the top failure mode) and a judge checked against 24 human-labelled answers — with the answers it wrongly passes listed.
- **Deployment**: a Dockerfile, an AWS ECS on Fargate guide (task definition, secrets, circuit-breaker rollback, an OIDC pipeline) and an Azure Container Apps appendix (revisions, traffic splitting, rollback).
- The homepage now leads with the build path, Project 1 links to the code, and the chapters each milestone draws on say so in their opening checklist.

## December 2026 — Release 3.10: Green spans, wrong outcome

One level deeper than routing and crashes: **the agent picks a valid tool, the tool returns successfully, every span is green — and the customer is still let down.** The same evolving dispute workflow now teaches learners to design state, contracts, approvals and completion before they draw the graph.

| What | Where |
|---|---|
| **Design before the graph**: five steps (flow, transition contracts, failure branches, evidence, break it), an authority map per field, accepted / pending / confirmed states tied to what the customer may be told, approvals bound to a digest of their inputs with expiry and revalidation, constraints in typed state rather than context, a version policy for in-flight runs and a partial-completion rule for parallel branches | Ch 4 §3b |
| **New lab: green spans, wrong outcome** (`labs/green-spans.py`). Five traces — false confirmation, stale approval, stale memory, silent tool-version fallback, untyped error — where every span reports OK. Find the first incorrect transition, then run the fixed designs; the regression checks are real assertions over the recorded spans and the script exits non-zero when one fails | Ch 4 §9b |
| **Contracts that tell the truth about outcomes**: requested and executed versions, typed failure outcomes with valid next transitions, acknowledgement versus completion | Ch 13 §3c |
| **Memory is not a system of record**: an authority map, and re-reading mutable state before consequential actions | Ch 9 §8b |
| **Three more pieces of evidence**: contract versions, context composition by ID and hash, and action states — plus walking back from a provider receipt when the trace was sampled out | Ch 16 §5b |
| **Six more failures from practitioner accounts**, each with a banking exercise (reported, not verified), and **game day incident 5: every span is green** | Ch 29 §6d, §11 |
| **Timed round: ten minutes, then one assumption changes** — eight new scenarios (W7–W14) with model answers. The bank now holds 98 graded questions | Ch 40 §6h |
| **Two new worksheet questions** — source of truth and completion evidence — and **Challenge 11: pin, migrate or re-plan in-flight runs when tool v2 ships** | Ch 42 |

## December 2026 — Release 3.9: Design the flow and its evidence

One banking case now runs through four chapters — learners design it, instrument it, break it and defend it. The request: *"Raise a dispute for this card charge and tell me when my loan EMI is due."* One branch only reads; the other changes another system's state and must happen exactly once.

| What | Where |
|---|---|
| **Design the workflow and its evidence together**: for every agent, tool and handoff — what can go wrong, what the workflow does next, what proves what happened. Workflow IDs and span links, routing decision records, one action versus its attempts, safe resume through an *unknown* state and reconciliation, and audit records that survive trace sampling — with a completed worksheet for the case | Ch 16 §5b |
| **New lab: crash after commit** (`labs/dispute-workflow.py`). A real worker process is killed after the dispute API commits and before the workflow saves the result; a second worker resumes. The safe design proves exactly one dispute from the action record, the audit record and a linked trace; `--naive` creates a duplicate and fails its acceptance test; `--no-lookup` routes the unknown outcome to a person. Standard library only | Ch 16 §12b |
| **PocketOS as a design review**: a staging task that deleted a production volume and its backups (April 2026) — where environment identity, tool permissions, approvals and independent recovery would each have blocked it, and what the audit record shows | Ch 29 §6b |
| **Five production failures to design for**: a crash after a tool commits, the repeated tool call, the expensive correct path, evals passing while users fail, and staging reaching production — the first four marked as reported, not verified | Ch 29 §6c |
| **Game day, incident 4**: responders get only the naive run's trace and audit output and must find the first incorrect transition | Ch 29 §11 |
| **Six workflow-evidence scenarios** (W1–W6) from Senior to Principal, with model answers — two paraphrased from individual candidate accounts, four original — and **Simulation 5: defend the dispute workflow**. The bank now holds 90 graded questions | Ch 40 §6g, §6b |
| **A reusable workflow design worksheet** — contract, state transition, permission, deadline, retry behaviour, observable evidence and failure test for every node — and **Challenge 10: checkpoint-and-retry or action records** | Ch 42 |

## December 2026 — Release 3.8: One clear next step

The course now has a runnable flagship exercise, and the reader makes it — and every other exercise — easy to find.

- **New lab: routing across 50 agents** (Ch 15 §8b, with `labs/agent-routing.py`). Run an offline benchmark over 50 synthetic banking capabilities, register an overlapping capability, and explain from the output whether discovery or selection failed. Python 3's standard library only — no model or API key. The section now reads like a lab: what you'll do and produce, the pattern, a worked example, the commands to run, the expected output, what to notice, and the deliverable. Ch 29, 33, 36 and 40 link straight to it — a game day, an evaluation note, a platform note and an interview simulation.
- **The homepage has one primary action** — start or continue, based on your progress — and a compact card for the flagship exercise: what you'll do, what you'll produce, the time it takes and one button that opens the lab itself, not the top of the chapter.
- **Links can now land on a section**, not just a chapter (for example `#ch15/routing`), even when your reading path has folded that section away.
- **"On this page" on tablets and phones**: a button in the bottom bar opens the chapter's section list, so the lab, worked example and interview questions are one tap away on any screen.
- **The course map names its chapters.** Each module has "Show chapters", which lists every chapter by name with what you've read — no more guessing from squares on a touch screen.
- **One visual language.** Leftover emoji on labels and headings are gone, as are the all-caps diagram badges. Code blocks say what they are — Terminal, Output, Python, YAML — instead of "Snippet", and in-text links use the accent colour.

## December 2026 — Release 3.7: Built for reading

A typography and chapter-layout release, modelled on how the best technical course sites present long lessons. Still no chapter content changes.

- **Serif for reading, sans for everything you operate.** Chapter prose is now set in IBM Plex Serif at a comfortable size, in a column of about 66 characters a line. Headings, navigation, tables, buttons and code stay in IBM Plex Sans and Mono.
- **A clearer chapter header**: the module, "Chapter 2 of 6 in this module" and a segmented bar showing which chapters of the module you have finished; then the title; then the reading time, whether there is a hands-on lab and how many interview questions there are.
- **"What you'll learn" as a checklist**, split from the chapter's own outcomes, with buttons that jump to the diagram, worked example, failure story, lab, interview questions and takeaway.
- **Calmer sections.** The coloured cards and emoji icons are gone: most sections are now plain headed prose. Only three keep a distinct look — the hands-on lab, the failure story and the takeaway — so they stand out when you scan.
- **Try first, then check.** In the interview Q&A of 38 chapters, each answer is now behind "Show answer", with a "Show all answers" button for review. Search still finds text inside folded answers.
- **Every chapter ends with a takeaway**: the interview-ready lines now sit in a single box at the end, just before "Up next".
- Tables have a quieter frame, and the opening quote and "last verified" note are lighter.

## December 2026 — Release 3.6: Reading experience

A second visual pass, from a review of Release 3.5. Still no chapter content changes.

- **Every chapter now opens with an at-a-glance panel**: what you will be able to do afterwards (taken from the chapter's own outcomes) and buttons that jump straight to the architecture diagram, worked example, failure story, hands-on lab and interview questions.
- **Every chapter now ends with "Up next"**: the next chapter and its module, with one button to mark this chapter complete and continue.
- **"On this page" now lists every section**, including the lab, worked example and interview Q&A cards.
- **The homepage shows the system you will design** — a compact reference architecture of the bank's AI platform: channels, tools, agents, models, knowledge and platform, with governance and observability running alongside. Each layer opens the chapters that teach it, and turns amber when you have finished them.
- **Milestones instead of empty progress bars.** A new reader sees "Your learning journey starts here" and the first milestone (the Primer). After that, the homepage names the next milestone — the module you are in and how many chapters are left.
- **Quieter chrome**: lighter module labels in the sidebar and a slimmer previous/next bar.

## December 2026 — Release 3.5: The course, as a system

A visual release. **No chapter content changed and the 44-chapter structure is the same** — this release changes how the course is presented and navigated.

- **The homepage is now a learning dashboard.** It opens with what the course teaches, a continue button that takes you to your next unread chapter on your path, and your progress (chapters read, labs and deliverables, interview-ready).
- **Reading paths are visible up front.** Six paths — Beginner, AI Engineer, Senior, Principal, Architect, Manager — each with its starting chapters. Choosing one sets the same filter as the reading-path menu in every chapter.
- **A course map.** The 11 modules are drawn as layers of one platform — build agents, knowledge and tools, run in production, scale the platform, prove it — with a square per chapter that fills in as you finish it.
- **The five portfolio projects get their own section**, each with what it is, what it proves to a hiring panel and the chapters that build it.
- **Interview practice in one place**: graded questions, live-build and project deep-dive drills, case studies, decision challenges, quick-recall answers and executive communication.
- **Sidebar modules collapse**, with a done-of-total count for each, and the current module opens automatically.
- **Every chapter shows its module** above the title and, on wide screens, an "On this page" list that tracks where you are.
- **A calmer visual system**: IBM Plex type, one accent for navigation and one for your progress, in both dark and light themes. The full module-by-module curriculum description is still on the homepage, folded under the dashboard.

## December 2026 — Release 3.4: Interview intelligence

**Theme:** a review of public 2026 interview reports from LinkedIn, Reddit and interview guides found the course covers most technical themes. The gaps were in *how* candidates are tested: live builds, project interrogation, multimodal problems and classical ML. No new chapters.

### At a glance

| What | Chapter | Type |
|---|---|---|
| 21 interview-report questions: framework selection, RAG and multimodal, production debugging, platform and security, CV and local-model optimization (bank now 84) | Ch 40 §6d | 🆕 New |
| Live build / POC round: a 75-minute exercise with a timed plan and rubric | Ch 40 §6e | 🆕 New |
| Project deep-dive simulator: five rounds for each of the five portfolio projects | Ch 40 §6f | 🆕 New |
| Interview-intelligence log and provenance rules; "[Verified — public self-report]" label; frequency kept local | Ch 40 §8b | 🆕 New |
| Seven interview formats (adds live build and project deep dive) | Ch 40 §1b | 🔄 Updated |
| Interview exercise: Q&A over 200-page PDFs with tables, charts and images | Ch 35 §6b | 🆕 New |
| Eight classical ML and computer-vision interview questions | Ch 24 Q13–Q20 | 🆕 New |
| Worker sizing and CI-testing summaries brought in line with Ch 7 | Overview, Ch 6, Ch 22 | 🔧 Fixed |
| Monthly interview-bank refresh added to the update process | Overview | 🔄 Updated |

### A note on provenance

The external review cited first-hand LinkedIn and Reddit posts. We couldn't re-open those posts to check them, so the questions are labelled **[Paraphrased]**, not Verified. The Verified label is reserved for accounts you've read and linked yourself (Ch 40 §8b).

### Where to start, by role

| You are… | Read first in this release |
|---|---|
| Beginner | Keep to Ch 0–3; then try §6d G1 ("walk me through a RAG pipeline") |
| AI Engineer | Ch 40 §6e live build → Ch 35 §6b |
| Senior AI Engineer | Ch 40 §6d debugging questions (B1–B5) → Ch 24 Q13–Q20 |
| Principal AI Engineer | Ch 40 §6f deep dives for Projects 1 and 4 |
| Architect | Ch 40 §6f for Project 2 → §6d S4–S5 |
| Manager / Leader | Ch 40 §1b (seven formats) and §6f — use them as interview guides when hiring |

## December 2026 — Release 3.3: Correctness, operations and evidence

**Theme:** a third review found the curriculum complete enough and asked for correctness fixes, four targeted technical additions, and a delivery standard that turns reading into evidence. No new chapters — the list stays frozen at 44.

### At a glance

| What | Chapter | Type |
|---|---|---|
| Agent SRE: correctness SLIs, SLOs and error budgets (task success, correct tool use, grounded answers, incorrect actions, escalation band, cost per success) | Ch 18 §5c; links in Ch 16 §8, Ch 29 §3 | 🆕 New section |
| AI supply chain security: model provenance, signing, AI bills of materials, malicious MCP packages, weight integrity | Ch 37 §5b | 🆕 New section |
| Data poisoning and retrieval security: index poisoning, stale permissions, malicious metadata, cache leakage | Ch 37 §5c; Ch 10 §7b | 🆕 New section |
| AI platform migration: legacy ML, coexistence, vendor exit, decommissioning | Ch 36 §7b; links in Ch 7, Ch 41 | 🆕 New section |
| Worker sizing derived from arrival rate, run duration, memory and queue SLO (2× is now an illustrative starting point) | Ch 7 §1 | 🔧 Fixed |
| CI testing vs model evaluation: stubs, contract tests and versioned eval suites | Ch 7 §4, Ch 17 §14 | 🔧 Fixed |
| 📦 Required deliverable for 18 major chapters, plus the Architect competency assessment table | 🎯 sections; Overview | 🆕 New |
| Question provenance labels: Verified, Paraphrased, Representative, Original | Ch 40 (all 63), Ch 22, 41, 42 | 🆕 New |
| Project 2 renamed *Enterprise Knowledge Intelligence Platform*; project titles render as headings | Overview, Ch 12, Ch 21 | 🔧 Fixed |
| Beginner reading path starts at the Primer | What's New | 🔧 Fixed |

### Where to start, by role

| You are… | Read first in this release |
|---|---|
| Beginner | Ch 0 → Ch 1 → Ch 2 → Ch 3 — nothing in this release is needed yet |
| AI Engineer | Ch 7 §4 (the testing layers) → Ch 17 §14 |
| Senior AI Engineer | Ch 18 §5c (agent SLOs) → Ch 29 §3 |
| Principal AI Engineer | Ch 37 §5b–5c → Ch 18 §5c |
| Architect | Ch 36 §7b (migration and exit) → the competency assessment in the Overview |
| Manager / Leader | Ch 18 §5c (error budgets as a release policy) → Ch 36 §7b exit plans |

## December 2026 — Release 3.2: Depth, not more chapters

**Theme:** a second external review found the remaining gaps were in breadth around the agents — enterprise data, classical ML, multi-cloud, identity delegation, change management and the business side. This release deepens existing chapters instead of adding new ones, and **freezes the chapter list at 44 (Ch 0–43)**.

### At a glance

| What | Chapter | Type |
|---|---|---|
| Enterprise data architecture for AI: ingestion, data contracts, lineage, lakehouse, feature stores, data mesh, permission-aware retrieval | Ch 10 §7b, Ch 21 §3c | 🆕 New section |
| Traditional ML and MLOps: lifecycle, registries, drift, validation, fine-tuning vs RAG, LoRA, distillation | Ch 24 §7b | 🆕 New section |
| Cloud-neutral AWS / Azure / GCP map; private networking, DR, KMS, GPU quotas, residency | Ch 7 §8b | 🆕 New section |
| Production change management: release manifests, shadow, canary, A/B, blue-green, rollback, MCP compatibility | Ch 7 §8c | 🆕 New section |
| Diagnosing a 12% quality drop after a model upgrade | Ch 29 §4b | 🆕 New section |
| Identity delegation across agent chains; confused deputy; revocation | Ch 37 §6b | 🆕 New section |
| Agent product management and adoption; the "automate 80%" question | Ch 43 §8b | 🆕 New section |
| Assumptions and sensitivity table for GPU sizing (and sizing notes in Ch 34, Ch 41) | Ch 32 §6b | 🆕 New section |
| Five interview formats; architecture review simulations; 33 new graded questions (bank now 63) | Ch 40 §1b, §6b, §6c | 🔄 Updated |
| Cross-industry cases (healthcare, retail, telecom) and the capstone: the complete AI platform for a bank | Ch 41 Cases 5–8 | 🔄 Updated |
| Ch 22 and Ch 23 now listed in the overview; Project 2 description and framework map fixed | Overview | 🔧 Fixed |
| Four new or redrawn diagrams | Ch 7, 10, 37, 41 | 🆕 New |

### Where to start, by role

| You are… | Read first in this release |
|---|---|
| Beginner | Ch 0 (Primer) → Ch 1 → Ch 2 → Ch 3. Come back to Ch 10 §7b and Ch 24 §7b once Modules A–C feel comfortable |
| AI Engineer | Ch 10 (incl. §7b) → Ch 24 (incl. §7b) → Ch 40 Level 1 |
| Senior AI Engineer | Ch 29 (incl. §4b) → Ch 32 (incl. §6b) → Ch 40 Level 2 |
| Principal AI Engineer | Ch 36 → Ch 37 (incl. §6b) → Ch 40 Level 3 |
| Architect | Ch 21 → Ch 41 Case 8 (design it first!) → Ch 42 |
| Manager / Leader | Ch 39 → Ch 43 (incl. §8b) |

### Curriculum freeze

From here the chapter count stays at 44. Future releases deepen chapters, grow the interview bank toward 100–120 quality questions, refresh the radar and current examples, and build out the five portfolio projects.

## December 2026 — Release 3.1: Enterprise AI Architect

**Theme:** from an agentic-AI curriculum to an enterprise AI architect programme — platform, inference, security, economics, and interview and leadership practice.

### At a glance

| What | Chapter | Type |
|---|---|---|
| Course renamed: *Enterprise AI Architect — GenAI, Agentic Systems & AI Platforms* | All | 🔄 Updated |
| Inference Engineering & GPU Architecture | Ch 32 | 🆕 New |
| Advanced Evaluation & Reliability Engineering | Ch 33 | 🆕 New |
| Voice AI & Real-Time Agent Systems | Ch 34 | 🆕 New |
| Multimodal & Computer-Use Agents | Ch 35 | 🆕 New |
| Enterprise Agent Platform & Control Plane | Ch 36 | 🆕 New |
| Agent Security Engineering — Threat Modelling (OWASP Agentic Top 10) | Ch 37 | 🆕 New |
| AI FinOps, Capacity Planning & Optimization | Ch 38 | 🆕 New |
| Agent Lifecycle, Governance & Operating Model | Ch 39 | 🆕 New |
| AI System Design Interview & graded question bank | Ch 40 | 🆕 New |
| Enterprise Architecture Case Studies (4 full designs) | Ch 41 | 🆕 New |
| Architecture Decision Lab & ADRs | Ch 42 | 🆕 New |
| AI Strategy, ROI & Executive Communication | Ch 43 | 🆕 New |
| Agentic software engineering section | Ch 31 §8b | 🔄 Updated |
| Prerequisites, outcomes and a practical assessment | Every chapter | 🆕 New |
| Separate progress for labs and interview readiness | Reader | 🆕 New |
| Portfolio projects 4 (Control Plane) and 5 (Voice AI Platform) | Overview | 🆕 New |

### Where to start, by role

| You are… | Read first in this release |
|---|---|
| Beginner | Ch 0 (Primer) → Ch 1–3 first; then the Ch 32 and Ch 34 🟢 Start here boxes |
| AI Engineer | Ch 33 §2–5 (metrics and statistics) → Ch 35 §6 → Ch 40 Level 1 |
| Senior AI Engineer | Ch 32 §4–6 (memory and sizing math) → Ch 37 §4 → Ch 40 Level 2 |
| Principal AI Engineer | Ch 36 (control plane) → Ch 38 §6 → Ch 40 Level 3 |
| Architect | Ch 41 case studies (design first!) → Ch 42 decision lab |
| Manager / Leader | Ch 39 and Ch 43 → the 🧭 Lead it sections in Ch 36–38 |

### How the new modules fit

- **Module I — Advanced AI Engineering (Ch 32–35):** the infrastructure behind production AI.
- **Module J — Enterprise Agent Platform Engineering (Ch 36–39):** operating hundreds of agents as a platform.
- **Module K — AI Architect Interview & Leadership Lab (Ch 40–43):** turning knowledge into decisions you can defend.

Interview questions in the new chapters are labelled **[Senior]**, **[Architect]** or **[Principal]**. Model answers in Ch 40–42 are hidden until you click, so you can try first.

## December 2026 — Release 3.0

**Theme:** operating and recovering live agent systems, one course for six audiences, and visuals throughout.

### At a glance

| What | Chapter | Type |
|---|---|---|
| Primer: Agentic AI From Zero | Ch 0 | 🆕 New |
| Agent Observability & Traceability | Ch 16 | ✏️ Rewritten |
| Evals | Ch 17 | ✏️ Rewritten |
| The Agentic AI Ecosystem & Radar | Ch 28 | 🔄 Updated |
| Agent Incident Response | Ch 29 | 🆕 New |
| Rescuing a Broken Agentic System | Ch 30 | 🆕 New |
| Coding Agents in the Enterprise | Ch 31 | 🆕 New |
| Reading paths, Start here and Lead it sections | All chapters | 🆕 New |
| 28 diagrams, freshness stamps | All chapters | 🆕 New |

### Where to start, by role

| You are… | Read first in this release |
|---|---|
| Beginner | Ch 0 Primer → the 🟢 Start here box in Ch 16 and Ch 17 |
| AI Engineer | Ch 17 §5–8 (outcome grading, pass^k, trajectory checks) → Ch 31 §5 |
| Senior AI Engineer | Ch 16 §5–6 (traceability, the Claude Code postmortem) → Ch 29 |
| Principal AI Engineer | Ch 30 (rescue playbook) → Ch 16 §7 (agents you didn't build) |
| Architect | Ch 29 §4 (playbook) → Ch 31 §4 (control layers) → Ch 28 Radar |
| Manager / Leader | The 🧭 Lead it sections in Ch 16, 17, 29, 30 and 31 |

### 🆕 New chapters

#### Ch 0 — Primer: Agentic AI From Zero
Seven core ideas in plain language, a worked end-to-end example, a glossary, and a reading plan for each role.

#### Ch 29 — Agent Incident Response
What to do when a running agent system breaks:

- A seven-step playbook: detect → contain → preserve → diagnose → remediate → verify → learn
- The containment ladder (reduce autonomy before diagnosing)
- Finding the cause by bisecting the change ledger
- A runbook template and Indian regulatory reporting clocks

#### Ch 30 — Rescuing a Broken Agentic System
For agents that work badly rather than failing outright:

- A 90-day rescue plan and a smell checklist
- Error analysis: reading 100 transcripts in a day
- The fix ladder, and when to keep, rebuild or retire

#### Ch 31 — Coding Agents in the Enterprise
Governing Claude Code, Codex and Copilot:

- Threat model and seven control layers
- Environment separation and prompt injection
- Quality at scale and a phased rollout

### ✏️ Rewritten to full depth

#### Ch 16 — Agent Observability & Traceability

- OpenTelemetry GenAI conventions as they actually stand (still "Development" status; own repository since June 2026)
- Traceability: the change ledger and the chain from any output back to its approver
- Observing agents you didn't build, such as coding agents
- Failure story: the April 2026 Claude Code quality postmortem

#### Ch 17 — Evals

- Task, trial, transcript and outcome — grade the final state, not what the agent claims
- pass@k vs pass^k: capability vs consistency
- Trajectory checks without over-specifying the path
- Evaluating prompt and harness changes, coding-agent and conversational evals
- Failure story: the 96% agent that gave customers different answers

### 🔄 Updated

#### Ch 28 — The Agentic AI Ecosystem & Radar

- New coding-agents category and a correction on OpenTelemetry's status
- The first quarterly Radar: Adopt / Trial / Assess / Hold

#### Every chapter

- 🟢 Start here (plain language) and 🧭 Lead it (questions, metrics and decisions for managers)
- Freshness stamps and 📅 Current examples boxes that keep product names apart from stable concepts

#### The reader

- A Reading path selector for six roles; other sections fold away but stay one tap from view
- 28 diagrams in one style, built from `reader/diagram_specs.py`
- Stable chapter links (old bookmarks like `#ch05` still work) and saved progress carried over

## What's Changing in AI Architecture — monthly review

Each month, every notable development gets five answers: **What emerged? What production problem does it solve? What are companies actually adopting? What new problems does it bring? Adopt, wait or avoid?** Proven production practice is kept separate from emerging concepts — a new protocol or framework doesn't become a core recommendation until it earns a Radar move (Ch 28 §3b).

### Watchlist (2026–27)

| Area | What to follow |
|---|---|
| Agent protocols | MCP, A2A, AG-UI, emerging interoperability |
| Agent runtimes | Managed agent services, sandboxed runtimes |
| Agent engineering | Harness engineering, skills, computer use |
| Context | Compaction, memory, long-running sessions |
| Models | Reasoning models, small language models, multimodal models |
| Inference | vLLM, SGLang, TensorRT-LLM, KV-cache techniques |
| Evaluation | Trajectory evals, simulation, online evals |
| Security | OWASP agentic guidance, agent identity, supply chain |
| Enterprise | Agent registries, control planes, AI governance |
| Economics | Cost per task, model routing, GPU economics |

### December 2026

| Development | Problem it solves | Adoption signal | New problems | Stance |
|---|---|---|---|---|
| Agent platforms add **policy and evaluation services** (e.g., AWS AgentCore Policy GA Mar 2026, Evaluations GA Mar 2026) | Deterministic control of tool calls; managed quality checks | Bundled into managed agent platforms | Lock-in; policies tied to one provider's language | **Adopt the pattern** (policy outside the model, Ch 37); assess the products |
| **OWASP Top 10 for Agentic Applications (2026)** | Shared risk vocabulary for agents | Used in security reviews and vendor questionnaires | Checklist thinking without threat modelling | **Adopt** as a required reference (Ch 37) |
| **OpenTelemetry GenAI conventions** move to their own repository (v1.42.0, June 2026), still Development status | Standard agent telemetry | Broad vendor ingestion | Attribute renames | **Adopt, pinned** (Ch 16 §3b) |
| Published **production-agent playbooks** (e.g., Anthropic, Dec 2026: prioritize → design → build/eval/shadow → go-live → sustain) | The pilot-to-production gap | Converging with enterprise practice | None new | **Adopt** the lifecycle (Ch 39) |
| India adoption data: PwC (86% scaling AI, 23% with agents in production, 34% with comprehensive governance); D&B (4% fully AI-ready data, Aug 2026) | Calibrating ambition | — | Data readiness is the bottleneck | Fund data readiness inside the roadmap (Ch 43) |

## How the course stays current

1. **Every quarter**, review the tracked sources: OpenTelemetry GenAI releases, provider and framework engineering posts and postmortems, OWASP agentic guidance, RBI and CERT-In circulars, and major public incidents.
2. **Move Radar items** between rings, with a one-line reason each (Ch 28 §3b).
3. **Update only what changed**: Current examples boxes, freshness stamps, and any section whose facts moved.
4. **Update diagrams** by editing their specs and rebuilding.
5. **Log the release** on this page, newest first, and add the month's row to the review above.
6. **Every month, refresh the interview bank**: review newly published interview experiences and your own interview log; add a question only if it tests a decision the bank doesn't cover, with a model answer, chapter link and provenance label; map near-duplicates to existing questions (Ch 40 §8b).
