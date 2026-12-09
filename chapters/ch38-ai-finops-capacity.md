# Chapter 38: AI FinOps, Capacity Planning & Optimization

> Agent costs don't grow like web-app costs. A change in prompt length, a retry loop, or one team's new agent can triple spend in a quarter without any increase in customers. FinOps for agents is the discipline of knowing, per agent and per business outcome, what you pay — and having the levers to change it.

> Last verified: 9 Dec 2026 · Ages fastest: model and GPU prices, cloud discount programmes. The unit economics and the levers are stable.

## 🟢 Start here: the electricity bill for thinking

Every time an agent thinks, it uses tokens — and tokens cost money, whether paid to a model provider or as GPU time in your own data centre. Agents make this tricky: one customer request may cause ten model calls, each re-reading a long context, plus tool calls, plus retries when something fails.

FinOps answers three questions:

- **Where is the money going?** Cost broken down by agent, team, business unit, model and step type (**attribution**).
- **What do we get for it?** Cost per successful task and per business transaction — not just total spend.
- **How do we control it?** Budgets, alerts and the technical levers: shorter context, caching, routing to cheaper models, fewer retries, better tools.

**Capacity planning** is the other side: making sure enough model and GPU capacity exists for peaks (salary day, month-end, campaign launches) without paying for idle hardware the rest of the time.

![Agent cost anatomy: cost per successful task equals model calls per task times tokens per call times price per token, plus tool and infrastructure costs, divided by the success rate — with levers mapped to each term: routing, context engineering, caching, fewer retries, better tools.](../assets/diagrams/ch38-cost-anatomy.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 8 (context), Ch 18 (reliability and cost, §5b FinOps vocabulary), Ch 24 (routing), Ch 32 (inference sizing).
- **You will be able to:** build a cost model per agent; set up attribution, budgets and chargeback; diagnose a cost spike; plan capacity for peaks; prioritize optimization levers by impact.
- **Assessment:** run the §6 diagnosis on a cost dataset (real or synthetic) and present the top three causes with the savings each lever would deliver.
- **📦 Required deliverable — Cost model:** cost per successful task for one agent, attribution by team, and the top three optimization levers with measured savings. Feeds Project 4.

## 1. Why the industry needed it

Agentic systems multiply inference: multi-step loops, re-sent context, sub-agents, retries, reflection passes. Many organizations saw AI spend grow far faster than usage in 2025–26, and the most common reason analysts cite for agentic projects being cancelled — Gartner's widely quoted estimate is over 40% by 2027 — includes cost and unclear value alongside governance. Meanwhile, enterprises surveyed in 2026 report that proving business outcomes is hard: in a Harris Poll of 685 CIOs for Dataiku, 72% said they can't consistently confirm whether their agents deliver the business outcomes they were built for. FinOps for agents connects spend to outcomes so investment decisions can be made on evidence.

## 2. The unit economics

**Cost per successful task** = (model cost + tool cost + infrastructure cost + human review cost) per task ÷ task success rate.

Model cost per task ≈ Σ over calls (input tokens × input price + cached input tokens × cached price + output tokens × output price).

Three implications:

- **Success rate is in the denominator.** Improving success from 80% to 90% cuts cost per successful task by ~11% even if nothing else changes — evals (Ch 17, 33) are a FinOps lever.
- **Calls × context dominates.** A 15-step agent re-sending a 6,000-token context pays for ~90,000 input tokens per task before any output. Context engineering and prefix caching (Ch 8, Ch 32) often matter more than model price.
- **Human review is a cost too.** An agent that needs review on 40% of tasks may cost more end to end than one with higher model spend and 5% review.

Then tie it to the business: **cost per business transaction** (per dispute resolved, per loan application processed) compared with the cost of the current process.

## 3. Attribution, budgets and chargeback

- **Tag every model and tool call** at the gateway (Ch 36) with agent ID, version, team, business unit, environment, step type and task ID. Without attribution, cost reviews become arguments.
- **Budgets** per agent and per business unit, with alerts at forecast thresholds (e.g., 50/80/100% of monthly budget by projected run rate) and hard caps for non-production environments.
- **Per-task budgets** in the harness: maximum tokens, steps and spend per task (Ch 5); tasks hitting the cap fail gracefully and get flagged.
- **Showback first, chargeback later**: show teams their costs for a few months before billing them, so they learn the levers before they feel the pain.
- **Shared-cost allocation**: platform, self-hosted GPU and evaluation costs allocated by usage (tokens or GPU-seconds), not split evenly.

## 4. The optimization levers, ranked

| Lever | Typical effect | Risk |
|---|---|---|
| **Route by difficulty** to smaller models (Ch 24) | Often the largest saving | Quality loss on misrouted hard cases — evaluate the router |
| **Context engineering** (Ch 8): trim history, compress tool results, fewer retrieved chunks | Large input-token reduction | Dropping something needed |
| **Prefix / prompt caching** (Ch 32) | Large discount on repeated prefixes | Requires stable prompt structure |
| **Fewer steps**: deterministic workflow for fixed steps (Ch 4), better tools (Ch 13) | Fewer calls per task | Engineering effort |
| **Typed retries** and loop limits (Ch 18) | Removes wasted spend | None if done right |
| **Batch APIs / off-peak batch** for non-urgent work | Discounted pricing or better GPU utilization | Latency |
| **Response caching** for repeated questions | Skips calls entirely | Staleness; must respect personalization and permissions |
| **Self-hosting high-volume sub-tasks** (Ch 32) | Lower unit cost at steady high volume | Operations burden, idle capacity |
| **Output length limits** and structured outputs | Fewer output tokens | Truncation if set too tight |

Always measure quality alongside cost: a saving that lowers task success can raise cost per *successful* task.

## 5. Capacity planning

- **Forecast in tokens per second** per workload class (interactive, voice, batch), from business drivers: users, sessions, turns per session, tokens per turn (Ch 32 §6).
- **Know your peaks**: salary days, month-end, quarter-end, tax deadlines, campaign launches, market events. Plan for p99 hourly demand, not daily averages.
- **Managed APIs**: rate limits and provisioned-throughput commitments are capacity too; negotiate them ahead of peaks and keep a second provider or self-hosted fallback for critical flows (Ch 24).
- **Self-hosted GPUs**: GPU nodes take minutes to start and may be scarce; keep a warm baseline sized for normal peaks, burst into cloud capacity for extremes, and move batch work out of peak windows.
- **Admission control and priorities**: when capacity runs short, customer-facing and regulated flows win; batch and internal tools queue.
- **Review monthly**: forecast vs actual, utilization, idle cost, and commitments for the next quarter.

## 6. A worked example — spend tripled in three months

*"200 agents; infrastructure spend up 3× in three months. Find the cause and control the cost."*

1. **Decompose the increase** using attribution: by agent, model, step type and environment. Here: 61% of the increase from 9 agents; 22% from non-production environments; the rest spread.
2. **Separate volume from unit cost** for the top agents: tasks per day vs cost per task. Two agents grew because usage grew (good news, check ROI); seven grew because cost per task rose.
3. **Find the unit-cost drivers** with traces (Ch 16): average input tokens per call rose 2.4× after a prompt change that appended full conversation history and raw tool outputs; one agent's retry rate rose to 30% after a downstream API began timing out; a model alias moved to a pricier model (Ch 24).
4. **Non-production**: evaluation suites running on every commit with the most expensive judge, and an abandoned load test still running.
5. **Act**: context budgets and tool-result compression (−55% input tokens on affected agents), typed retries with backoff plus a fix for the timeouts, pinned model versions, a cheaper calibrated judge for CI with the expensive one at release gates, hard caps on non-production spend.
6. **Prevent recurrence**: budget alerts by projected run rate per agent, cost per successful task on every agent dashboard, cost deltas reported in the change ledger for every prompt or model change.

Result in the example: spend back to about 1.4× the starting point, with usage up 1.3× — the remaining increase is real demand.

## 7. A failure story — the reflection loop nobody budgeted

A document-review agent added a "reflect and improve" step that re-read the full document and draft after each section. Quality on the eval suite rose 3 points, and the change shipped. Nobody noticed that long documents now triggered up to 40 reflection passes, each re-reading 60,000 tokens. Monthly cost for that one agent rose from ₹4 lakh to ₹31 lakh before the finance team asked why. There was no per-task budget, no cost metric in the eval report, and no alert on cost per task. The fix: a per-task token cap, reflection only on sections flagged by a cheap checker, prefix caching for the document, and **cost per successful task reported in every eval run** next to quality, so every improvement shows its price.

## 8. Design decisions

- Attribute every call at the gateway; no untagged spend.
- Make cost per successful task a first-class metric on every agent dashboard and in every eval report.
- Enforce per-task budgets in the harness and per-agent budgets with run-rate alerts.
- Optimize in lever order: routing, context, caching, steps, retries — and verify quality each time.
- Plan capacity from business drivers and known peaks; protect critical flows with priorities.

## 9. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Hard budget caps | Spend certainty | Tasks fail at the cap; needs graceful handling |
| Cheaper models via routing | Large savings | Router errors; evaluate per segment |
| Committed / provisioned capacity | Lower unit price, guaranteed capacity | Paying for unused commitment |
| Chargeback | Accountability | Gaming, friction between teams and platform |
| Aggressive caching | Cost and latency | Staleness, privacy risk if keys aren't scoped |

## 10. Industry implementation

FinOps practices from cloud computing (showback, chargeback, budgets, unit economics) are being extended to AI, with model gateways providing per-request attribution and cloud providers adding token-level cost reporting and AI-specific budgets. Mature organizations report AI economics per business outcome — cost per resolved case, per processed application — and review it alongside quality in the same forum, because optimizing either alone moves risk to the other.

## 📅 Current examples (as of Dec 2026)

- **Attribution:** LLM gateways with cost tracking (open-source and commercial), cloud cost tools with AI service breakdowns, OTel `gen_ai.usage.*` attributes (Ch 16).
- **Price levers:** prompt-caching discounts and batch APIs from major model providers; provisioned-throughput offerings; GPU reservations and spot capacity.
- **Practice frameworks:** FinOps Foundation guidance for AI workloads.

## 11. Hands-on lab

1. Add attribution tags at your gateway for every call; build a cost dashboard by agent, model, step type and environment.
2. Add cost per successful task to your Ch 17 eval report; re-run with and without context trimming and prefix caching.
3. Simulate the §6 spike: introduce full-history prompts, a timing-out tool and an alias change; then find all three from the dashboard and traces alone.
4. Build a capacity forecast for a salary-day peak from business drivers and compare it with your current rate limits or GPU pool.

## 12. Architect's take: the banking read

Banks are used to unit economics per transaction; agents should be held to the same standard. Put attribution in the platform (Ch 36), cost per successful task and per business transaction in every review, and run AI cost and quality through the same governance forum. Plan capacity around the banking calendar — salary days, month-end, regulatory deadlines — and keep self-hosted capacity for regulated, high-volume flows that must not depend on a provider's rate limits.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. What is our cost per successful task and per business transaction for each agent — and versus the previous process?
2. Which ten agents account for most of our spend, and is their spend growing from usage or from unit cost?
3. Do we have budgets and run-rate alerts per agent and business unit?
4. Are we ready for our next demand peak, and what happens to customer-facing flows if capacity runs short?

**Decision cue:** approve scale-ups on cost per business outcome, not on monthly spend alone — and require every quality improvement to show its cost.

## Governance & security lens

Cost controls are also risk controls: runaway loops, abuse and compromised agents often show up first as spend anomalies. Budgets and caps must be enforced in the platform, not by convention; cost data reveals usage patterns and should be access-controlled; caches must be scoped so cost optimization never shares one customer's data with another. Capacity planning for critical customer-facing services falls under operational-resilience expectations. Governing question: **can we explain every rupee of AI spend by agent and outcome — and would a runaway agent be stopped by a cap before finance noticed?**

## Interview-ready lines

- "Measure cost per *successful* task — success rate is in the denominator."
- "Calls times context dominates agent cost; fix that before haggling over price."
- "No untagged spend: attribution lives at the gateway."
- "Every quality improvement should show its price."
- "Plan capacity for salary day, not for Tuesday."

## Interview Questions & Answers

**Q1 [Architect]: Spend on 200 agents tripled in three months. How do you find the cause?**

Decompose with attribution: by agent, model, step type and environment, to find where the increase concentrates. For the top contributors, separate volume growth from unit-cost growth. For unit-cost growth, use traces to find drivers — longer prompts, more steps, retries, model changes — and cross-check with the change ledger. Check non-production spend too. Then apply the matching levers, verify quality didn't drop, and add run-rate alerts, cost per successful task on dashboards and cost deltas on every change so it can't recur silently.

**Q2 [Senior]: Why "cost per successful task" rather than cost per task?**

Because failed tasks still cost money and usually cost more — a retry, a human review, an unhappy customer — so cost per attempt hides poor quality. Putting success rate in the denominator ties cost to value and makes quality improvements visible as cost reductions. It also stops misleading optimizations: switching to a cheaper model that lowers success can raise cost per successful task.

**Q3 [Architect]: Which optimization levers would you apply first?**

Routing by difficulty to smaller models, context engineering to cut input tokens, and prefix caching for repeated prompt prefixes usually deliver the most. Then fewer steps through deterministic workflow and better tools, typed retries with loop limits, batch processing for non-urgent work, and response caching where answers repeat. Self-hosting for high, steady volume comes later. Every lever gets an eval check, since a saving that lowers success can backfire.

**Q4 [Principal]: How would you design chargeback for a shared agent platform?**

Tag every model and tool call at the gateway with agent, team, business unit and environment, and allocate direct costs exactly. Allocate shared costs — platform engineering, self-hosted GPUs, evaluation infrastructure — by usage, such as tokens or GPU-seconds, rather than evenly. Start with showback for a few months so teams learn their levers, then move to chargeback. Publish cost per successful task alongside the bill so the conversation is about value, not just spend, and keep an exception process for strategic shared agents.

**Q5 [Senior]: How do budgets work for agents at runtime?**

At two levels. Per task, the harness enforces maximum tokens, steps and spend; a task reaching the cap stops gracefully, returns a partial or escalated result, and is flagged. Per agent and per business unit, the platform tracks spend against monthly budgets and alerts on projected run rate — for example at 50%, 80% and 100% — with hard caps for non-production environments.

**Q6 [Architect]: How do you plan capacity for a demand peak like salary day?**

Forecast from business drivers — users, sessions, turns per session, tokens per turn — at hourly granularity, and size for the peak hour with headroom, not the daily average. For managed APIs, negotiate rate limits or provisioned throughput ahead of time and keep a fallback provider or self-hosted option for critical flows. For self-hosted GPUs, keep warm capacity for normal peaks, burst for extremes, and move batch jobs out of the window. Admission control prioritizes customer-facing and regulated traffic if capacity is short.

**Q7 [Principal]: An improvement raised quality by 3 points and cost by 7×. How do you decide?**

By cost per successful task and business value, not by quality alone. Usually there's a cheaper way to get most of the improvement — applying the expensive step only where a cheap checker flags a problem, caching, or a smaller model for the extra pass. I'd compare the options on cost per successful task and on business outcome, check whether the 3 points matter for the use case — they might for regulated decisions and not for internal drafts — and make the trade-off explicit to the business owner.

**Q8 [Senior]: How can caching reduce cost safely?**

Prefix caching reuses the processed prefix of prompts — system prompt, tool schemas — and is safe as long as caches are isolated per tenant or data class. Response caching skips model calls for repeated questions, but keys must include everything that changes the answer — user permissions, personalization, data versions — and entries need expiry so stale answers don't persist. Without careful scoping, a cache can leak one customer's information to another.
