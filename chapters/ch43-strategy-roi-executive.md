# Chapter 43: AI Platform Strategy, ROI & Executive Communication

> The last skill an AI architect learns is often the one that decides their impact: turning a technical roadmap into a business case a CFO funds, a risk committee approves and a CEO can explain. Good architecture that nobody funds doesn't ship.

> Last verified: 9 Dec 2026 · Ages fastest: adoption statistics and analyst forecasts. The strategy and communication frameworks are stable.

## 🟢 Start here: speaking the language of the room

Engineers talk about models, tokens and latency. Executives talk about revenue, cost, risk, customers and competitors. Neither is wrong; they're different questions about the same system. An architect who can translate — "this platform cuts the cost of each dispute from ₹310 to ₹150 and halves resolution time, with every decision auditable" — gets decisions made.

This chapter covers four things:

- **Strategy**: which AI use cases to pursue, in what order, on what platform.
- **ROI**: how to estimate and then prove the value, honestly.
- **Risk framing**: how to present risk so it can be accepted or mitigated, not just feared.
- **Communication**: the one-page memo, the board slide, and the answers to the questions executives always ask.

![From use cases to portfolio: candidate use cases are scored on value, feasibility (data, process, technology) and risk; the best become a sequenced roadmap on a shared platform, with value tracked per use case and reported to leadership.](../assets/diagrams/ch43-portfolio.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 36 (platform), Ch 38 (FinOps), Ch 39 (operating model).
- **You will be able to:** prioritize a use-case portfolio; build an ROI model with honest assumptions; frame AI risk for a board; write a one-page executive memo; answer the standard executive questions; test whether an automation target is achievable and measure realized benefits.
- **Assessment:** write the §6 one-page memo for a real or synthetic use case and have someone outside engineering explain it back to you.
- **📦 Required deliverable — Business case and executive memo:** an ROI model with ranges and sensitivity plus the one-page memo for one use case. Feeds Portfolio.

## 1. Why the industry needed it

Enterprise AI moved from experimentation to scaling, but value proof lagged. PwC's India AI Readiness and Maturity Index 2026 found 86% of surveyed enterprises scaling AI and 76% reporting that returns had started — yet only 23% with agents in production and 34% with comprehensive AI governance. Dun & Bradstreet's 2026 surveys found Indian businesses planning to raise AI investment while very few — 4% in its August 2026 India release, 3% in its Q4 report — described their enterprise data as fully ready for AI at scale, and globally found that data-ready firms were far more likely to report broad returns. In the Dataiku/Harris Poll CIO survey (September 2026), 72% of CIOs said they couldn't consistently confirm whether their agents deliver the intended business outcomes. Funding is no longer the constraint; **credible value and controlled risk are.**

## 2. Use-case prioritization

Score every candidate on three axes, then sequence.

| Axis | Questions |
|---|---|
| **Value** | Volume × value per case; revenue, cost, risk reduction, customer experience; strategic fit |
| **Feasibility** | Is it agent-shaped or workflow-shaped (Ch 1, Ch 3)? Is the data available and ready? Is the process documented? Are SMEs available? Does the platform support it? |
| **Risk** | Risk tier (Ch 39), customer impact, regulatory sensitivity, reversibility of actions |

Anthropic's December 2026 guidance describes the same first step — deciding whether a candidate is agent-shaped, worth building and ready to build, then routing it to build, delay, redirect or backlog. Practical sequencing rules:

- **Start with high-value, high-feasibility, moderate-risk** use cases that exercise the platform (internal servicing assistants, document processing with human review).
- **Use early wins to build platform capabilities** that later, higher-risk use cases need (identity, gateways, evals, tracing).
- **Put critical-tier autonomous use cases later**, once the platform, operating model and evidence base exist.
- **Fix data readiness as part of the roadmap**, not as a precondition nobody funds.

## 3. The ROI model

**Annual net value = Σ benefits − Σ costs**, with explicit assumptions and a baseline.

**Benefits** (choose the ones that are real for the use case):
- Cost reduction: (baseline cost per case − new cost per case) × volume — new cost includes residual human review.
- Capacity: backlog cleared, growth absorbed without hiring — count only if the capacity is used.
- Revenue: conversion, retention, cross-sell — attribute carefully with a comparison group.
- Risk reduction: fewer errors, losses, penalties, complaints — estimate from historical rates.
- Customer experience: resolution time, satisfaction — link to retention where evidence exists.

**Costs**:
- Build: engineering, SME time, data work.
- Run: model and infrastructure (Ch 38), platform share, human review, monitoring, maintenance and evals.
- Risk: incident reserve, governance and validation effort.

**Honesty rules**: show a range (conservative, expected, optimistic); state the three assumptions the answer is most sensitive to; separate hard savings from soft benefits; include the cost of the human review the agent still needs; measure against a baseline after launch (Ch 39 §6).

## 4. A worked example — the dispute-resolution business case

| Item | Assumption | Annual value |
|---|---|---|
| Volume | 24,000 disputes/year | — |
| Baseline cost per dispute | ₹310 (staff time, rework) | ₹74.4 lakh |
| New cost per dispute | ₹150 all-in (model, platform share, review) | ₹36.0 lakh |
| **Cost saving** | | **₹38.4 lakh** |
| Rework reduction | Rework rate 12% → 5% at ₹200 per rework | ₹3.4 lakh |
| Faster resolution | Complaints to ombudsman down from 60 to 40/year at ~₹15,000 handling each | ₹3.0 lakh |
| Build cost (one-off) | 4 engineers × 4 months + SME time | ₹60 lakh |
| **Total annual benefit** | Expected case | **₹44.8 lakh** |
| **Payback** | ₹60 lakh ÷ ₹44.8 lakh per year | **~1.3 years on this use case alone; faster once the platform is shared** |
| Sensitivity | Biggest risks: review rate stays above 30%; volume lower than forecast; platform share allocation | Conservative case (₹22 lakh/year): ~2.7 years |

The strategic point to make to the board: the first use case carries much of the platform cost; the second and third reuse it, so portfolio ROI is much better than single-use-case ROI. That's why the platform (Ch 36) should be funded as shared infrastructure.

## 5. Framing risk for a board

Executives don't need the OWASP list; they need to know **what could go wrong, how likely it is, what we've done about it and what residual risk we're asking them to accept.**

| Risk | Plain statement | Controls | Residual |
|---|---|---|---|
| Wrong decisions | The agent could categorize a dispute wrongly | Evals with intervals, pass^k gate, staff review of letters, monitoring | Low; errors caught before customer impact in most cases |
| Manipulation | Someone could try to trick it into an action | Actions constrained by design; policy outside the AI; approvals for money | Very low for financial loss; monitored |
| Data exposure | It handles customer data | In-country models for customer data; masking; access controls | Low |
| Outage / degradation | It could slow down or fail | Fallback to manual process, kill switch, runbook | Low; manual process remains |
| Regulatory | Model-risk and conduct expectations | Inventory, validation, audit trail, explainability per decision | Aligned with current guidance |

Use the bank's existing risk taxonomy and appetite statements; present AI risk as an extension of operational, model, conduct and technology risk — not as something new and unknowable.

## 6. The one-page executive memo

```markdown
**Decision requested:** Approve production rollout of the dispute assistant (phase 1: debit cards).

**Why now:** Dispute volumes up 18% YoY; backlog 9 days; complaints rising.

**What it does:** Investigates disputes and drafts case decisions and letters; staff approve every letter.
Refunds stay manual in phase 1.

**Evidence:** 400-case evaluation: 93% correct (±2%); consistent across 5 runs on 89% of cases.
Four-week shadow trial on 1,800 real disputes; differences reviewed by dispute specialists.

**Value:** ₹38 lakh/year saving on this product (range ₹22–45 lakh); resolution time −60%.
Platform reused by two more use cases next quarter.

**Risks and controls:** Wrong categorization (caught by staff review); manipulation (cannot issue
refunds); outage (manual process remains; kill switch tested).

**Ask:** Go-live approval; ₹25 lakh for phase 2 (credit cards, refund automation under ₹2,000 with
evidence gate).

**Next review:** 90 days — outcomes vs baseline, override rate, complaints.
```

Rules: decision first; numbers with ranges; evidence before claims; risks with controls in plain language; a specific ask; a review date.

## 7. Questions executives always ask — and good answers

| Question | What a good answer contains |
|---|---|
| "What's the ROI?" | Net value range, payback, the assumption that matters most, how you'll measure it |
| "What if it makes a mistake?" | How mistakes are caught, who is accountable, how customers are made whole |
| "Are competitors doing this?" | Market context briefly — then why *our* data, processes and platform make it worth doing |
| "Why not just buy a product?" | Build vs buy on differentiation, data residency, integration and lock-in |
| "Will this replace staff?" | Honest answer on capacity, redeployment and the human roles that remain |
| "What does the regulator think?" | How it maps to current guidance and existing risk frameworks |
| "Can we stop it?" | Yes — kill switch, fallback process, tested on a date |

## 8. Platform strategy and build-vs-buy

- **Buy** commodity capabilities (models, managed services where residency allows, horizontal tools).
- **Build** the parts that encode your differentiation and control: your platform's policies, registry, evaluation suites, domain tools and knowledge.
- **Stay portable**: open standards (MCP, A2A, OTel) and a model gateway keep switching costs manageable.
- **Revisit annually**: the build/buy line moves as vendors mature.

## 8b. Agent product management and adoption

Most AI programmes that fail don't fail technically: they automate the wrong thing, keep the old process around the new agent, measure model accuracy instead of business results, or meet resistance nobody planned for. The architect doesn't own all of this, but has to design for it — and is often the person in the room who can tell the business what's actually achievable.

### Build, buy or partner — per use case

| Option | Choose when | Watch for |
|---|---|---|
| **Buy** (SaaS agent, vendor product) | The process is common across the industry (IT helpdesk, HR queries, generic contact-centre QA); speed matters; you don't differentiate on it | Data residency, lock-in, whether the vendor's agent can use your identity and policy controls, pricing per conversation at your volume |
| **Partner** (vendor platform + your team, or a systems integrator) | You need the capability soon but must own the domain logic and data; skills are thin internally | Knowledge transfer written into the contract; who owns the prompts, evals and IP |
| **Build** (on your platform) | The process encodes your differentiation, risk appetite or proprietary data; volume makes unit cost decisive; regulators expect explainable control | Total cost of ownership including evals, operations and upgrades; time to first value |

The same company usually does all three. The architect's contribution is making sure bought and partner agents still pass through *your* identity, gateway, logging and evaluation (Ch 36), so they can be governed like your own.

### Redesign the process, don't decorate it

Putting an agent into an unchanged process caps the benefit: if every agent output still goes through the same three approvals, cycle time barely moves. Map the current process, find the steps that exist only because information was hard to gather or check (which agents make cheap), and redesign — fewer handoffs, review by exception rather than by default, humans moved to the decisions that need judgment. Do it with the process owners, because they know the reasons behind steps that look redundant (often a regulatory one).

### Productivity vs automation ROI

Two different business cases that are often mixed up:

- **Augmentation (productivity)**: the human stays in the loop and gets faster — an RM drafts letters in minutes, an analyst reviews a credit file in half the time. Value = time saved × what that time is used for. It's real only if the freed time is redeployed (more customers served, backlog cleared); otherwise it's an anecdote.
- **Automation**: the agent completes the task without a human for some share of cases. Value = (cost per case before − cost per case after) × automated volume, where cost after includes residual review, exceptions and errors.

Augmentation is lower risk and faster to deliver; automation has bigger savings and a much higher evidence bar. Most successful programmes start as augmentation and move cases to automation as evidence accumulates (Ch 39 §5).

### The cost of errors

Accuracy alone isn't a business metric. Price the errors: for each error type, estimate frequency × cost (refund, rework, complaint handling, regulatory exposure, customer churn). A 95%-accurate agent can be worth less than an 85% one if its 5% of errors are the expensive kind. This is also how you set autonomy: automate only the segments where expected error cost is below the saving, and send the rest to people.

### Adoption and resistance

People resist tools they think will replace them, can't trust, or that make their day harder. What works:

- **Involve the users early** — frontline staff shape the design and spot failure cases nobody else sees.
- **Be honest about jobs.** Saying "no impact" when the business case counts headcount reductions destroys trust fast. State what will change and what support exists.
- **Make the agent easy to correct and override**, and show that corrections improve it — corrections are your best evaluation data (Ch 30).
- **Train for the new job**, not just the tool: reviewing agent output well is a skill.
- **Measure adoption directly** — active users, share of eligible cases going through the agent, override rate — because low usage hides behind good model metrics.

### Ownership and accountability

Every agent needs a **business owner** accountable for its outcomes and a **technical owner** accountable for its operation (Ch 39 §3). The business owner signs off the success metrics before build, accepts residual risk at go-live and decides retirement. Without one, the agent becomes an IT project with nobody to say whether it's working.

### Product metrics vs model metrics

| Layer | Examples | Who cares |
|---|---|---|
| **Model / component** | Groundedness, tool accuracy, retrieval recall, latency | Engineers |
| **Task** | Task success rate, escalation rate, cost per successful task | Product and platform |
| **Product** | Adoption, resolution without repeat contact, handling time, satisfaction | Product owner |
| **Business** | Cost per case, revenue, losses, complaints, regulatory findings | Executives |

Each layer should explain the next; when they disagree, believe the higher layer and investigate the lower — an eval at 98% with rising complaints means the eval set no longer reflects production (Ch 40 §6b).

### Measuring realized benefits

Agree the baseline and measurement method **before** launch; measure with a comparison group where possible (a pilot branch vs similar branches, or a randomized rollout); report realized vs planned benefits at 3, 6 and 12 months; and stop or redesign agents whose benefits don't appear. Benefits that are never measured after launch are, in practice, assumed.

### Worked answer — "automate 80% of customer service"

*"The business wants to automate 80% of customer-service operations using agents. How would you establish whether that target is technically and commercially achievable?"*

1. **Decompose the 80%.** Pull a representative sample of contacts (several thousand, across channels and months) and classify them by intent, complexity, data needed, actions required and risk. "80% of operations" becomes a distribution: perhaps 35% simple information requests, 25% transactional with low risk, 20% transactional with higher risk or exceptions, 20% complaints, vulnerable customers and complex disputes.
2. **Assess each segment** for agent-fit (Ch 3), data and tool availability (are the APIs there?), regulatory constraints (some actions need a person or explicit consent) and error cost.
3. **Build the evidence, not a slide.** Prototype on the two largest segments with real (anonymized) historical cases; measure task success with pass^k (Ch 17), containment, escalation quality and cost per resolved contact.
4. **Model the achievable range.** Automatable share = Σ segment volume × measured success rate × share where automation is allowed. Typically this lands well below 80% at first — and the honest answer may be "45–60% automated, plus faster handling for the rest, within 18 months".
5. **Model commercials.** Cost per automated contact (models, platform, residual review, errors) vs current cost per contact; include the platform and change costs; show sensitivity to success rate and volume.
6. **Recommend a path.** A phased target tied to evidence gates (Ch 39), with the remaining human work redesigned rather than left as the leftovers — and the risks of chasing 80% (customer harm in complex cases, complaint volume, regulatory scrutiny of vulnerable-customer handling) stated plainly.

The answer to the business isn't "no" — it's "here's what's achievable, on what evidence, by when, and what it's worth."

## 9. A failure story — the business case that promised headcount

An operations team's business case for a document-processing agent claimed savings from "40 FTE freed". The model worked; accuracy met targets. But the freed time was spread across 120 people in small fractions, nobody's role changed, and finance found no reduction in costs a year later. The programme was labelled a failure and the next AI proposal faced heavy scepticism. What went wrong was the value model, not the technology: soft capacity was counted as hard savings, and no plan existed to redeploy capacity. Better: count capacity only where it's used (backlog cleared, growth absorbed, roles redesigned), name the owner of realizing the benefit, and measure it against a baseline.

## 10. Design decisions

- Prioritize by value, feasibility and risk; sequence to build platform capabilities early.
- ROI with ranges, sensitivity and a baseline; separate hard and soft benefits.
- Fund the platform as shared infrastructure; show portfolio ROI.
- Present risk in the bank's existing taxonomy with controls and residual risk.
- Decision-first memos with evidence, a specific ask and a review date.

## 11. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Conservative business cases | Credibility, fewer surprises | Some good projects look marginal |
| Platform-first funding | Cheaper later use cases | Slower first visible win |
| Early high-visibility use case | Momentum, sponsorship | Higher risk if it stumbles publicly |
| Build vs buy | Differentiation and control vs speed | Engineering cost vs lock-in |

## 12. Industry implementation

Organizations that report broad returns from AI tend to share three traits in 2026 surveys: they treat data readiness as part of the programme, they measure outcomes against baselines rather than activity, and they run AI through a portfolio and governance process rather than isolated pilots. Model providers' own guidance on production agents stresses prioritization, written acceptance criteria and sign-off by business sponsors and governance stakeholders — executive communication is built into the lifecycle, not added at the end.

## 📅 Current examples (as of Dec 2026)

- **Adoption research:** PwC India AI Readiness and Maturity Index 2026; Dun & Bradstreet AI Momentum Survey (global quarterly, India releases); Dataiku/Harris Poll Global AI Confessions Report: CIO Edition 2026; Gartner forecast on agentic AI project cancellations by 2027.
- **Practitioner guidance:** Anthropic, "How Anthropic's engineers turn ideas into AI agents" (Dec 2026).

## 13. Hands-on lab

1. Score ten candidate use cases on value, feasibility and risk; produce a sequenced roadmap that builds platform capabilities early.
2. Build the ROI model for your top use case with conservative, expected and optimistic cases and a sensitivity table.
3. Write the one-page memo (§6) and a one-slide risk summary (§5).
4. Rehearse the §7 questions with a colleague playing the CFO; record which answers needed numbers you didn't have.

## 14. Architect's take: the banking read

In a bank, AI strategy is inseparable from risk appetite, regulatory expectations and operational resilience. The architect's leverage is to make the platform the vehicle for all three — so every new use case arrives with evals, audit trails, controls and cost attribution already built in — and to present value in the bank's language: cost per transaction, loss avoidance, complaints, turnaround time and capital efficiency. Funding follows credibility; credibility follows honest numbers and delivered baselines.

## 🧭 Lead it: for managers and leaders

**Questions to ask your AI programme:**
1. Which use cases are in production, and what value has each delivered against its baseline?
2. What share of the investment is platform (reusable) versus use-case-specific?
3. Which assumption in our biggest business case is most likely to be wrong?
4. What data-readiness work is funded, and which use cases does it unblock?

**Decision cue:** fund the portfolio, not projects — and require every proposal to state its baseline, value range, risk tier and review date.

## Governance & security lens

Strategy documents and business cases become governance records: they state the purpose and expected benefits against which model-risk monitoring and post-implementation reviews judge an agent. Benefit claims should be reviewed by finance; risk claims by risk; and post-launch reviews should compare actual outcomes with the case. Governing question: **for every funded agent, can we show the value promised, the value delivered and the risk accepted — and who signed each?**

## Interview-ready lines

- "Funding is no longer the constraint; credible value and controlled risk are."
- "Count capacity as savings only when someone uses it."
- "The first use case pays for the platform; the portfolio pays back."
- "Decision first, evidence second, ask third, review date last."

## Interview Questions & Answers

**Q1 [Principal]: How would you prioritize 50 proposed AI use cases?**

Score each on value — volume times value per case and strategic fit — feasibility — agent- versus workflow-shaped, data readiness, process clarity, SME availability, platform support — and risk tier. Then sequence: start with high-value, feasible, moderate-risk cases that also build platform capabilities, defer critical-tier autonomous cases until the platform and evidence base exist, and route weak candidates to delay, redirect or backlog. Data-readiness work goes into the roadmap explicitly.

**Q2 [Architect]: How do you build a credible ROI case for an agent?**

Establish a baseline first: current cost per case, volume, error and rework rates, turnaround. Model benefits as ranges — cost reduction including residual human review, error and loss reduction, capacity only where it's used, revenue only with a comparison group. Include full costs: build, run, platform share, review, evals and maintenance. Show conservative, expected and optimistic cases, the three most sensitive assumptions, and a measurement plan against the baseline after launch.

**Q3 [Principal]: How do you present AI risk to a board?**

In the bank's existing risk taxonomy — operational, model, conduct, technology — with plain statements of what could go wrong, the controls in place, and the residual risk we're asking them to accept. Lead with the controls that don't depend on the model behaving — constrained actions, policy outside the model, human approval for high-impact decisions, kill switch and fallback — and back them with evidence such as eval results, shadow trials and red-team outcomes.

**Q4 [Architect]: Build or buy for an agent platform?**

Buy commodity capabilities — models, managed infrastructure where residency allows, horizontal tooling. Build what encodes differentiation and control: policies, registry and governance workflows, domain tools and knowledge, evaluation suites. Keep portability with open standards and a model gateway, and revisit the line annually as the market matures.

**Q5 [Senior]: Why do AI business cases often fail to deliver?**

Commonly because soft benefits were counted as hard savings — freed time spread thinly across many people with no redeployment plan — because residual human review was left out of costs, because baselines weren't measured, or because data readiness was assumed. Accuracy targets can be met while value isn't realized. The fixes are honest value models, a named owner for realizing benefits, and measurement against a baseline.

**Q6 [Principal]: How do you justify funding a shared agent platform?**

Show portfolio economics: the first use case carries most of the platform cost, while later ones reuse identity, gateways, evals, tracing and governance, so their cost and time to production fall sharply. Add risk reduction — consistent controls across agents, one audit trail, avoided sprawl — and quantify it with a roadmap of committed use cases. Fund it as infrastructure with a product owner and adoption metrics.

**Q7 [Architect]: An executive asks, "Will this replace staff?" How do you answer?**

Honestly and specifically: describe which tasks the agent takes on, which human roles remain — reviewing, handling exceptions, customer relationships — and how freed capacity will be used: clearing backlog, absorbing growth, improving service or redesigning roles. Avoid promising headcount reductions the organization hasn't planned for, since unrealized promises damage trust in later proposals.

**Q8 [Principal]: How do you keep an AI strategy current when the field changes every quarter?**

Separate what's stable from what moves. Platform principles, governance, evaluation discipline and the use-case portfolio are reviewed annually; technology choices go through a quarterly radar with adopt, trial, assess and hold rings and evidence-based moves; and every business case has a review date that tests its assumptions against results. Open standards and a model gateway keep the cost of changing technology choices low.
