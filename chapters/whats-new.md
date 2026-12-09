# What's New in the Course

> The field moves monthly; this page is how the course keeps up. Newest release first.

> Last verified: 9 Dec 2026 · Updated with every content release.

## 🟢 Start here: how to read this page

**Read the course before?** The table below shows what changed and where. **New here?** Start with the **Primer (Ch 0)**, then pick your role in the **Reading path** selector at the top of each chapter.

Every chapter now shows a freshness stamp:

- **Last verified** — facts re-checked against current sources on that date.
- **Last reviewed** — chapter last edited then; double-check named products and figures.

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

## How the course stays current

1. **Every quarter**, review the tracked sources: OpenTelemetry GenAI releases, provider and framework engineering posts and postmortems, OWASP agentic guidance, RBI and CERT-In circulars, and major public incidents.
2. **Move Radar items** between rings, with a one-line reason each (Ch 28 §3b).
3. **Update only what changed**: Current examples boxes, freshness stamps, and any section whose facts moved.
4. **Update diagrams** by editing their specs and rebuilding.
5. **Log the release** on this page, newest first.
