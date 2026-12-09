# What's New in the Course

> The field moves monthly; this page is how the course keeps up. Every quarter the Radar (Ch 28 §3b) is reviewed, affected chapters get updated "Current examples" boxes and freshness stamps, and the changes are logged here — newest first.

> Last verified: 9 Dec 2026 · This page is the changelog; it is updated with every content release.

## 🟢 Start here: how to read this page

If you've read the course before, this page tells you exactly what changed and where to look. If you're new, skip to the **Primer (Ch 0)** and use the **Reading path** selector at the top of each chapter to follow the sections meant for your role. Every chapter now opens with a freshness stamp: *Last verified* means the facts were re-checked against current sources on that date; *Last reviewed* means the chapter was last edited then, and named products or figures should be double-checked.

## December 2026 — release 3.0: Operate & Recover, multi-audience, visuals

**New**
- **Ch 0 — Primer: Agentic AI From Zero.** Seven ideas in plain language, a glossary, and a reading plan for each role.
- **Module H — Operate & Recover:**
  - **Ch 29 — Agent Incident Response.** A seven-step playbook (detect, contain, preserve, diagnose, remediate, verify, learn), the containment ladder, change-ledger bisection, a runbook template, and Indian regulatory reporting clocks.
  - **Ch 30 — Rescuing a Broken Agentic System.** A 90-day rescue plan, smell checklist, error analysis, the fix ladder, and keep / rebuild / retire criteria.
  - **Ch 31 — Coding Agents in the Enterprise.** Threat model, seven control layers, environment separation, prompt injection for coding agents, quality at scale, and a phased rollout.
- **Reading paths** for Beginner, AI Engineer, Senior, Principal, Architect and Manager / Leader — sections outside your path fold up but stay available.
- **🟢 Start here** (plain-language intro) and **🧭 Lead it** (questions, metrics and decisions for managers) in every chapter.
- **28 new diagrams** in one consistent visual style, generated from editable specs (`reader/diagram_specs.py`) so they can be updated as quickly as the text.
- **Freshness stamps** on every chapter and **📅 Current examples** boxes that separate fast-ageing product names from stable concepts.

**Rewritten to full depth**
- **Ch 16 — Agent Observability & Traceability.** OpenTelemetry GenAI conventions as they actually stand in Dec 2026 (still Development status; separate repository since June 2026), traceability and the change ledger, observing agents you didn't build (coding agents), slice-shaped regressions, and a public failure story: the April 2026 Claude Code quality postmortem.
- **Ch 17 — Evals.** Task / trial / transcript / outcome vocabulary, grading outcome state rather than transcripts, pass@k vs pass^k, trajectory checks without over-specifying the path, capability vs regression suites, evaluating harness changes, coding-agent and conversational evals, and a new failure story about consistency.

**Updated**
- **Ch 28** renamed *The Agentic AI Ecosystem & Radar*: new coding-agents category, OTel status correction, and the first quarterly **Radar** (Adopt / Trial / Assess / Hold).
- **Reader:** links now use stable chapter IDs (old bookmarks such as `#ch05` still work), saved progress migrates automatically, and diagrams work offline.

## How updates are made

1. **Quarterly review** of tracked sources: OpenTelemetry GenAI releases; engineering blogs and postmortems from model providers and framework vendors; OWASP agentic guidance; RBI and CERT-In circulars; major public agent incidents.
2. **Radar moves** proposed with a one-line reason each (Ch 28 §3b).
3. **Chapter updates** limited to "Current examples" boxes, freshness stamps and any section whose facts changed; concept sections change only when the concept does.
4. **Diagrams** updated by editing their specs and re-running the build.
5. **Logged here**, newest first.
