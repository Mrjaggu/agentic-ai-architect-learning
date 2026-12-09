# Chapter 39: Agent Lifecycle, Governance & Operating Model

> Ch 20 decided how much autonomy an action deserves. This chapter builds the organization around it: who owns each agent, how risk is classified, how an idea becomes a production agent with evidence at every gate, how autonomy grows as trust is earned, and how value is proven. Technology rarely blocks enterprise agents; operating models do.

> Last verified: 9 Dec 2026 · Ages fastest: survey statistics and regulatory guidance status. The operating-model structure is stable.

## 🟢 Start here: agents need managers too

A new employee has a manager, a job description, a probation period, access that grows with trust, performance reviews, and an exit process. An AI agent needs the same things, adapted:

- **An owner** — a named person accountable for what the agent does.
- **A risk tier** — how much harm it could do, which decides how much checking it needs.
- **A lifecycle** — from idea, through testing and supervised operation, to full production, and eventually retirement.
- **Gradual autonomy** — start by suggesting, earn the right to act.
- **Measured value** — evidence that it actually helps the business, not just that it runs.

The **operating model** is the set of roles, forums, processes and metrics that make all of this routine across hundreds of agents.

![The agent lifecycle with gates: idea and prioritization, discovery and design with written acceptance criteria, build and evaluate, shadow mode, go/no-go sign-off, phased rollout with autonomy rising as evidence accumulates, sustain with monitoring and reviews, and retirement — each gate requiring evidence proportionate to the agent's risk tier.](../assets/diagrams/ch39-lifecycle.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 17 (evals), Ch 20 (autonomy and governance), Ch 29 (incidents), Ch 36 (platform and registry).
- **You will be able to:** design an agent inventory and risk classification; define lifecycle gates and the evidence each needs; set up ownership and forums; plan gradual autonomy and shadow deployments; measure ROI and business outcomes.
- **Assessment:** classify five agents from your organization into risk tiers and write the gate evidence required for the highest-tier one.

## 1. Why the industry needed it

Adoption outran governance. PwC's India AI Readiness and Maturity Index 2026 (230 enterprises surveyed May–June 2026) found that 86% of organizations are scaling AI and 99% report agentic activity, yet only 23% have agents in production and only 34% operate a comprehensive AI governance framework. Globally, a Harris Poll of 685 CIOs for Dataiku (September 2026) found 83% lacked standardized agent lifecycle management. And data foundations lag: Dun & Bradstreet's India survey (August 2026) found only 4% of organizations consider their enterprise data fully ready for AI at scale. The gap between activity and production is mostly an operating-model gap — unclear ownership, missing acceptance criteria, late risk reviews and no path from pilot to accountable production service.

## 2. Inventory and risk classification

Every agent gets a registry entry (Ch 36) with: owner, business purpose, users, tools and their effects, data classes, autonomy per action, models used, risk tier, status, and links to evals, threat model (Ch 37) and runbook (Ch 29).

**A practical four-tier classification:**

| Tier | Typical agents | Examples | Governance intensity |
|---|---|---|---|
| **T1 — Low** | Internal, read-only, no customer data | Policy Q&A for staff, code documentation | Self-certified checklist, platform defaults |
| **T2 — Moderate** | Internal with customer data, or suggestions to staff | RM briefing drafts, complaint triage suggestions | Platform review, standard eval gate |
| **T3 — High** | Customer-facing, or actions on records with approval | Servicing chatbot, dispute case creation | Architecture + security review, MRM validation, shadow mode |
| **T4 — Critical** | Decisions on money, credit or eligibility; autonomous actions | Credit-limit changes, payment operations | Full MRM validation, risk-committee sign-off, staged autonomy, independent testing |

The tier drives everything downstream: required evidence, review forums, monitoring intensity, re-validation frequency and incident severity defaults.

## 3. Roles and forums

| Role | Accountable for |
|---|---|
| **Business owner** | Value, acceptance criteria, go/no-go, customer outcomes |
| **Agent product owner / tech lead** | Design, build, evals, runbook, day-to-day operation |
| **Platform team** | Shared infrastructure, golden paths, gateways, telemetry (Ch 36) |
| **Model risk management** | Independent validation proportionate to tier, ongoing monitoring review |
| **Security** | Threat model, red-team results, identity and access |
| **Compliance / legal** | Conduct, consumer protection, data protection (DPDP) |
| **Subject-matter experts** | Discovery, output review and error labeling |
| **AI governance council** | Policy, risk appetite, tier rules, portfolio decisions, exceptions |

Keep forums light: a weekly platform/architecture review for T2–T3, a monthly governance council for T4 approvals, portfolio review and policy changes. The common failure is not too little governance but governance that arrives late — security reviews started after the build, acceptance criteria argued about after testing.

## 4. The lifecycle with gates

Anthropic's published guidance on how its engineers take agents from idea to production (December 2026) describes five phases — prioritize; discover and design; build, evaluate and prove in production; go live; sustain — and observes that most of the elapsed time goes to access, environment setup, expert availability and sign-off rather than building the agent. That matches enterprise experience. A tiered version:

| Gate | Evidence required (scaled by tier) |
|---|---|
| **1. Prioritize** | Is it agent-shaped (Ch 1, Ch 3)? Value estimate, data availability, risk tier, sponsor |
| **2. Design approved** | SME-observed current process, written requirements, **acceptance criteria agreed in writing**, threat model (Ch 37), autonomy plan (Ch 20), data access requested on day one |
| **3. Evaluation passed** | Suites built from production data, held-out set, pass^k and confidence intervals vs acceptance criteria (Ch 17, 33), cost per successful task (Ch 38) |
| **4. Shadow complete** | Agent run alongside the current process on real inputs; disagreement analysis reviewed by SMEs |
| **5. Go-live** | Sign-off by business owner and, for T3–T4, MRM and risk; runbook and kill switch tested (Ch 29) |
| **6. Sustain** | Phased rollout, sampled QA, regression evals, monthly metrics review, owner named; SOP and agent instructions kept in sync |
| **7. Retire** | Replacement or decommission plan; identities and grants revoked; records retained |

Two disciplines from practice deserve emphasis: **lock the acceptance bar before production testing** (moving bars are a leading cause of delayed go-lives), and **start access requests, environment provisioning and security reviews on the first day**, not after the prototype works.

## 5. Shadow deployments and gradual autonomy

- **Shadow mode**: the agent processes real cases without acting; its outputs are compared with what humans actually did. Disagreements are reviewed by SMEs — each becomes either an agent fix or an eval case (and sometimes a discovery that the humans were wrong).
- **Autonomy ladder rollout** (Ch 20): suggest → act with approval → act with sampled review → autonomous within limits. Each step needs written exit criteria (e.g., approval-override rate below 2% over 1,000 cases, no severe errors, pass^k above threshold).
- **Reduce human review as trust builds**, but never to zero for T3–T4: keep sampled QA proportional to risk.
- **Scope before autonomy**: expand by segment (low-value cases first, one product, one region) before raising autonomy level.
- **Autonomy can go down too**: incidents or drift trigger automatic step-downs (Ch 29 containment ladder).

## 6. Measuring value: ROI and business outcomes

- Define the **baseline** before launch: current cost per case, handling time, error rate, customer satisfaction, backlog.
- Measure **business outcomes**, not activity: cases resolved correctly, time to decision, rework rate, complaints, revenue protected — with a comparison group (A/B or phased rollout) where possible.
- Compute **net value**: benefit minus total cost (model, platform, human review, maintenance, incident costs) — Ch 38's cost per successful task feeds this.
- Report **portfolio** value quarterly: which agents create value, which should be fixed (Ch 30), which retired.
- Be honest about **soft benefits** (staff time freed) — count them only if the time is redeployed or the work absorbed growth.

## 7. A worked example — taking the dispute agent to production

1. **Prioritize**: high volume (2,000 disputes a month), clear rules, data available; tier T3 (customer-facing, creates cases, approval for refunds).
2. **Discover and design**: three SME observation sessions; acceptance criteria signed — task success ≥ 92% (±3%), pass^5 ≥ 88%, zero forbidden actions, cost per resolved dispute below the current ₹310; threat model done; data access raised on day one (took five weeks — the longest item).
3. **Build and evaluate**: 400-task suite from production snapshots with a held-out 100; final: 93.4% (91–95%), pass^5 89%, cost ₹140.
4. **Shadow**: four weeks, 1,800 disputes; 6.1% disagreement; SME review found 70% agent errors (fixed, added to suite) and 30% human inconsistencies (SOP clarified).
5. **Go-live**: business owner + MRM sign-off; kill switch tested; phased by card product.
6. **Sustain**: autonomy for case creation after 1,000 cases with < 1% overrides; refunds stay approval-gated; monthly review shows handling time down 64%, complaints flat, cost per resolved dispute ₹150 all-in.

## 8. A failure story — the pilot that never had an owner

A bank's operations team built a successful reconciliation agent as an innovation-lab pilot. It worked well; staff loved it; usage spread to three departments over a year. Nobody registered it, no one owned it after the lab team moved on, its credentials were a developer's service account, and it ran on a lab subscription. When the model provider retired the model version it used, the agent began failing silently on a subset of file formats. Reconciliation breaks went unreported for nine days until month-end close. The issue wasn't the model change — that was announced — but that no owner existed to receive the notice, no evals existed to catch the regression, and no runbook existed to fall back. The fix was organizational: registration as a precondition for credentials, an owner for every agent, and a "pilot exit" gate — production on the platform with an owner, or switch off by a fixed date.

## 9. Design decisions

- Tier every agent by risk; scale evidence and review to the tier.
- Registration and a named owner are preconditions for credentials.
- Acceptance criteria written and locked before production testing.
- Shadow mode before autonomy for T3–T4; written exit criteria for every autonomy step.
- Measure business outcomes against a baseline; review the portfolio quarterly.
- A pilot-exit gate: productionize with an owner or switch off.

## 10. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Heavier governance for all agents | Uniform control | Slows low-risk innovation — tier instead |
| Long shadow periods | Evidence, SME trust | Delayed value; choose duration by tier |
| Central governance council | Consistency | Bottleneck if it reviews everything — delegate T1–T2 |
| Strict pilot-exit dates | No orphan agents | Some useful pilots switched off before funding |

## 11. Industry implementation

Organizations that move agents into production reliably share a pattern: an inventory tied to the platform, risk tiers that scale review effort, acceptance criteria agreed up front, SMEs reviewing outputs rather than writing test cases, shadow operation before go-live, and phased rollouts with human review reduced as evidence accumulates. Regulators' model-risk expectations — including RBI's FREE-AI framework and draft model-risk guidance discussed in Ch 20 — point the same way: inventory, proportionate validation, ongoing monitoring, accountability and the ability to intervene.

## 📅 Current examples (as of Dec 2026)

- **Guidance:** Anthropic, "How Anthropic's engineers turn ideas into AI agents" (Dec 2026); RBI FREE-AI framework (Aug 2025) and model-risk guidance (Ch 20); NIST AI RMF; ISO/IEC 42001 (AI management systems).
- **Adoption data:** PwC India AI Readiness and Maturity Index 2026; Dun & Bradstreet AI Momentum Survey (India, Aug 2026); Dataiku/Harris Poll Global AI Confessions Report: CIO Edition (Sep 2026).

## 12. Hands-on lab

1. Build a registry schema with owner, tier, autonomy per action, tools, data classes and evidence links; register five agents.
2. Write the gate checklist for T1–T4 and apply it to the Project 1 banking agent.
3. Run a shadow-mode simulation: compare agent outputs with recorded human decisions on 200 cases and produce a disagreement analysis.
4. Build a one-page value report: baseline, outcomes, total cost, net value, recommendation.

## 13. Architect's take: the banking read

A bank already has the machinery this chapter needs — model inventories, change advisory boards, operational-risk taxonomies, outsourcing and third-party reviews. The architect's job is to connect agents to that machinery without drowning low-risk work: the platform registry becomes the model inventory, risk tiers map onto existing materiality ratings, gate evidence is generated by the platform (evals, traces, threat models) rather than written by hand, and autonomy changes go through the same governance as any material model change.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. Does every agent have a named owner and a risk tier — and what happens to agents that don't?
2. Were acceptance criteria agreed in writing before testing started?
3. What evidence did we use to raise this agent's autonomy, and what would make us lower it?
4. Which agents have proven business value against a baseline, and which should be fixed or retired?

**Decision cue:** approve production on evidence — locked acceptance criteria met, shadow results reviewed, owner and runbook in place — and review the agent portfolio's value quarterly.

## Governance & security lens

The operating model is the governance lens made permanent. Additional controls: registry completeness audits; tier assignments reviewed by risk, not only by the building team; segregation between builders and validators for T3–T4; documented exceptions with expiry; incident and change history attached to each agent's record; retirement verified (credentials revoked, data retained per policy). Governing question: **for any agent, can we show who owns it, why it was allowed to do what it does, what evidence supported each step up in autonomy, and what value it delivers?**

## Interview-ready lines

- "Technology rarely blocks enterprise agents; operating models do."
- "Lock the acceptance bar before you test against it."
- "Start access requests and security reviews on day one."
- "Scope before autonomy — expand by segment before raising the level."
- "No owner, no credentials."

## Interview Questions & Answers

**Q1 [Architect]: How would you migrate a prototype agent into a regulated production environment?**

Register it with an owner and risk tier, then run it through the gates. Write down requirements and acceptance criteria with the business owner and lock them. Threat-model it and request data access and security reviews immediately. Rebuild evals from production data with a held-out set and confidence intervals, move it onto the platform for identity, gateways, tracing and policy, and run shadow mode with SME review of disagreements. Then go live with sign-off proportional to tier, a tested runbook and kill switch, and a phased rollout where autonomy rises only against written exit criteria.

**Q2 [Senior]: What is shadow mode and why use it?**

The agent processes real cases in parallel with the existing process but doesn't act; its outputs are compared with what humans actually did. It measures real-world performance on real data without customer risk, surfaces failure modes evals missed, builds SME trust, and often reveals inconsistencies in the human process too. Disagreements become fixes or eval cases.

**Q3 [Architect]: How do you classify agents by risk?**

By potential impact: who it affects (internal or customers), what data it touches, what actions it can take and with what autonomy, and the reversibility of those actions. A four-tier scheme works well — low-risk internal read-only agents up to critical agents making money, credit or eligibility decisions — and the tier determines required evidence, review forums, monitoring intensity, re-validation frequency and incident defaults. Risk, not the building team, should confirm the tier.

**Q4 [Principal]: How do you prove an agent is safe enough to operate autonomously?**

With accumulated evidence against pre-agreed criteria rather than a one-off test. Evals from production data with confidence intervals and pass^k above threshold; zero forbidden actions in red-team and production; shadow-mode agreement with experts; a period at act-with-approval with a low and stable override rate over a sufficient number of cases; tested containment and rollback. Autonomy is then granted within limits — segment, amount, action types — with sampled QA continuing and automatic step-down triggers if metrics drift.

**Q5 [Senior]: Why do agent projects stall between pilot and production?**

Mostly for non-technical reasons: data access takes weeks, environments and security reviews start late, acceptance criteria are vague or keep moving, subject-matter experts aren't available, there's no single decision owner, and operations isn't ready to run it. Anthropic's own guidance from December 2026 makes the same observation. The fix is process: start access and reviews on day one, lock acceptance criteria early, schedule SME time for reviewing outputs, and name owners.

**Q6 [Architect]: How do you measure an agent's ROI?**

Set a baseline before launch — cost per case, handling time, error rate, satisfaction, backlog. Measure business outcomes after launch with a comparison group where possible, such as a phased rollout. Compute net value as benefits minus total cost, including models, platform share, human review, maintenance and incidents. Count soft benefits like freed staff time only when the time is actually redeployed or absorbs growth, and review the portfolio quarterly.

**Q7 [Principal]: Design the governance operating model for 200 agents in a bank.**

A registry tied to the platform as the single inventory, with owners and risk tiers. Tiered gates with evidence generated by the platform — evals, traces, threat models, cost reports. Light forums: weekly architecture and platform review for mid tiers, a monthly governance council for critical-tier approvals, exceptions and portfolio decisions, with low tiers self-certified against platform defaults. Clear roles — business owner, agent owner, platform, MRM, security, compliance, SMEs — with separation between builders and validators for high tiers. Quarterly portfolio reviews of value and risk, a pilot-exit gate to prevent orphans, and agent incidents feeding back into tier rules and gates.

**Q8 [Senior]: What happens when an agent has no owner?**

Nobody receives notices about model retirements, dependency changes or incidents; nobody updates evals or instructions when policies change; and credentials keep working long after anyone remembers why. Silent degradation follows. The control is structural: registration with a named owner as a precondition for credentials, periodic ownership attestation, and automatic suspension of agents whose owner leaves without a handover.
