# Chapter 30: Rescuing a Broken Agentic System

> Most agent systems that disappoint are not on fire; they are chronically unreliable — 70% good, impossible to explain, feared at every model upgrade. You rescue them the way you rescue any underperforming system: see it, measure it, fix the biggest problems first, and only then decide whether it deserves to live.

> Last verified: 9 Dec 2026 · Ages fastest: tool and file-convention names (e.g., repository instruction files). The 30/60/90 method and the fix ladder are stable.

## 🟢 Start here: renovation, not firefighting

Ch29 is about a fire — something is breaking right now. This chapter is about a house that was built fast without plans: the roof leaks a little, the wiring is a mystery, and every repair seems to cause a new problem somewhere else. You wouldn't tear it down on day one, and you wouldn't keep patching leaks blindly either. You'd inspect it properly, list what's actually wrong, fix the problems that do the most damage first, add safety switches, and then decide whether to renovate or rebuild.

Agent systems end up in this state for understandable reasons: they were built as a demo, they worked well enough to be launched, and nobody added the measuring instruments (Ch16), the tests (Ch17) or the safety controls (Ch19–20) afterwards. The signs are familiar:

- Quality is "pretty good" but has stopped improving, and every prompt fix breaks something else.
- Nobody can explain why a particular run went wrong.
- The team is afraid to upgrade the model.
- Costs creep up and nobody knows which steps cause it.
- It's still a "pilot" after a year.

The rescue takes about ninety days and has three phases: **see it**, **fix what matters most**, **make it operable**.

![The 90-day rescue: Week 0 triage; days 1–30 see it (instrument, baseline, collect failures, error analysis); days 31–60 fix what matters (eval suite, top three failure modes, simplify); days 61–90 make it operable (gates, runbook, ownership) and decide keep, rebuild or retire.](../assets/diagrams/ch30-rescue-timeline.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 16, Ch 17, Ch 25.
- **You will be able to:** run a 90-day rescue; do error analysis on real transcripts; apply the fix ladder and decide keep, rebuild or retire.
- **Assessment:** do the compressed three-day rescue from the lab and present the before/after chart.

## 1. What "broken" looks like

Chronic agent problems have different symptoms from acute incidents:

| Symptom | What it usually means |
|---|---|
| Quality plateau around 60–80%, whack-a-mole fixes | No eval suite; fixes are judged on a handful of examples |
| "We can't tell why it did that" | No traces, or traces without context composition and config fingerprints |
| Fear of model upgrades | No regression suite to accept a change with evidence |
| Cost creep | Loops, retries and oversized context nobody measures per step |
| Stuck in pilot | No owner, no runbook, no autonomy plan the risk team can sign |
| Different answers on different days | Reliability (pass^k) never measured; ambiguous tools or categories |
| PRs from the coding agent nobody trusts | No repo instructions, weak tests, no review gates or provenance |

## 2. Why the industry needed it

Through 2025–26 the industry built far more agent pilots than production systems. Analysts have flagged a large share of agentic initiatives — Gartner's widely cited estimate is on the order of 40% by 2027 — as at risk of cancellation over unclear value and inadequate risk controls rather than model quality (Ch25 §7). The usual organizational response to a disappointing agent is one of two bad options: keep patching prompts, or rewrite it in a newer framework. Both skip the step that actually works — measuring where it fails — and the second one usually reproduces the same failures in new code (§8). A rescue playbook gives teams a third option with a defined end: a system that is measurably better and operable, or a clear decision to retire it.

## 3. The smell checklist

Run this in the first week. Each smell has a first fix that is usually cheap.

| Smell | Why it hurts | First fix |
|---|---|---|
| Prompts edited directly in production | No history, no attribution (Ch16 §5) | Prompts in version control; change ledger |
| One giant system prompt with dozens of rules | Rules conflict; nobody knows which line matters | Split into context sections; ablate (Ch17 §11) |
| 20+ tools, overlapping descriptions | Wrong tool selection (Ch25) | Merge, rename, delete; one clear job per tool (Ch13) |
| Agent does steps that never vary | Paying model cost for deterministic work; extra failure points | Move to workflow code (Ch3, Ch4) |
| Multi-agent where one agent would do | Coordination failures, cost | Collapse to one agent + tools (Ch15) |
| No step limit or budget | Loops, cost spikes | `max_iterations`, token and tool-call budgets (Ch5) |
| Write tools without idempotency keys | Duplicate actions on retry (Ch6) | Idempotency keys at the tool boundary |
| Agent uses a human's token or a shared service account | No attribution, no revocation (Ch19) | Per-agent identity with least privilege |
| No traces, or logs only | Can't debug (Ch16) | OTel instrumentation, verified with a real job |
| No eval suite | Can't accept any change with evidence (Ch17) | 20–50 tasks from real failures |
| Retrieval index with superseded documents | Fluent, wrong answers (Ch8, Ch10) | Freshness metadata; ingestion guardrail |
| Memory written by default | Stale inferences steer future runs (Ch9) | Memory allowlist + expiry |
| No owner or on-call | Nobody acts on signals | Named owner; runbook (Ch29) |
| Dev and prod share data or credentials | Development mistakes become incidents (Ch29 §6) | Environment separation |

## 4. The 90-day plan in detail

### Week 0 — Triage

- If the agent can take consequential actions without approval and you can't see what it does, **contain first** (Ch29 step 2): drop to suggest-only or act-with-approval until phase 1 gives you visibility.
- **Freeze feature work.** A rescue that keeps adding features never finishes.
- **Name one owner** with authority to change prompts, tools, data and the release process.
- **Write down the job**: one paragraph on what the agent is for, who uses it, and what "good" means in business terms. Half of rescues discover the agent's scope had drifted.

### Days 1–30 — See it

1. **Instrument** end to end (Ch16): traces with context composition, config fingerprints, cost per step, outcome signals. Verify with a real job.
2. **Start the change ledger** for prompts, tools, models, harness settings and indexes — from today, nothing changes without an entry.
3. **Baseline** three numbers: task success (judged by humans on a random sample of 100 recent runs), cost per successful task, and an escalation or override rate.
4. **Collect 50–100 failures** from traces, complaints, support tickets and human corrections.
5. **Do error analysis** (§5) and produce a ranked failure-mode inventory.

### Days 31–60 — Fix what matters most

1. **Build the eval suite** from the failures (Ch17 §10): outcome graders, trajectory checks, k trials. This is the instrument that tells you whether each fix works.
2. **Fix the top three failure modes**, ranked by frequency × impact, using the fix ladder (§6) — cheapest, most structural fixes first.
3. **Simplify** while you're there: collapse unnecessary agents, delete unused tools, move fixed steps into code. Simplification usually improves quality *and* cost.
4. **Re-baseline** after each fix; keep a chart of the three numbers over time. The chart is your rescue's evidence.

### Days 61–90 — Make it operable

1. **Gates**: CI eval gate on pass^k, release gate for model/prompt/harness changes, canary for every release (Ch17 §14).
2. **Runbook** (Ch29 §7): autonomy switch, kill switch, write-tool freezes and compensations, fallback, re-enable criteria — tested in a game day.
3. **Ownership**: on-call rotation, budget alarms, a monthly quality review.
4. **Decide** keep, rebuild or retire (§10) — with the numbers from phase 1 and 2.

## 5. Error analysis, worked: reading 100 transcripts in a day

Error analysis is the single highest-leverage activity in a rescue, and the one teams most often skip because it isn't engineering. It is just structured reading.

1. **Sample** 100 runs: mostly failures and corrections, plus some apparent successes (some will turn out to be failures).
2. **Open-code**: for each run, write one or two plain sentences about the *first* thing that went wrong. No categories yet. "Called get_balance when the user asked about a card statement." "Cited the 2024 fee schedule."
3. **Cluster**: group similar notes and name each group. Expect 6–12 groups.
4. **Count** and estimate impact (did it reach the customer? did it cost money?).
5. **Trace each cluster to a layer**: tool design, context/retrieval, missing step, prompt, model limitation, data quality.

![Error analysis: sample transcripts, write plain-language notes on the first thing that went wrong, cluster the notes into named failure modes, count them, and pick the top three by frequency times impact.](../assets/diagrams/ch30-error-analysis.svg)

An example result from a dispute agent:

| Failure mode | Count /100 | Layer | Customer-visible? |
|---|---|---|---|
| Wrong dispute category on borderline cases | 23 | Tool/category design | Yes |
| Cited superseded policy | 17 | Retrieval/data | Yes |
| Asked for information already provided | 14 | Context (history dropped) | Yes |
| Tool timeout → generic apology | 11 | Backend | Yes |
| Looped on missing transaction | 8 | Harness (no stop condition) | Cost only |
| Other (7 small clusters) | 27 | Mixed | Mixed |

Notice what isn't on the list: "the model isn't smart enough." That is rare. The top three here are a category-design fix, an ingestion guardrail and a context-retention bug.

## 6. The fix ladder: cheapest, most structural first

When choosing how to fix a failure mode, work down this ladder and stop at the first rung that fixes it:

![The fix ladder, highest leverage first: remove or reshape tools, move fixed steps into workflow code, fix the context and data, add boundaries and guardrails, then change prompts, and only last change the model.](../assets/diagrams/ch30-fix-ladder.svg)

1. **Remove or reshape tools** — merge overlapping tools, sharpen names and descriptions, return less and clearer data (Ch13).
2. **Move fixed steps into workflow code** — if a step always happens, the model shouldn't decide whether to do it (Ch4).
3. **Fix the context and data** — retrieval quality, freshness, what history is kept, what's in memory (Ch8–10).
4. **Add boundaries and guardrails** — permissions, validation of tool arguments and results, step limits (Ch5, Ch19).
5. **Change the prompt** — clarify instructions, add examples for the specific failure.
6. **Change the model** — last, because it changes everything at once and needs the full eval suite to accept.

Prompt changes sit low on the ladder not because they don't work, but because they are the least durable fix: they are easy to undo accidentally, interact unpredictably with other instructions, and often need redoing when the model changes.

## 7. A worked example — rescuing the KYC document assistant

The bank's KYC document assistant helps operations staff check customer documents against the onboarding checklist. After a year in "pilot", staff trusted it so little that they re-checked everything by hand.

- **Week 0:** Owner named; feature work frozen. The agent was already suggest-only, so no containment needed.
- **Phase 1:** Instrumented in nine days. Human-judged success on 100 recent runs: **68%**. Cost per successful task: ₹11.40. Override rate: 41%. Error analysis on 112 failures: wrong document-type routing (31%), stale checklist version (22%), image-quality failures treated as "document invalid" (18%), tool timeouts (14%), other (15%).
- **Phase 2:** Eval suite of 80 tasks with k=3. Fixes, in ladder order: merged three overlapping document-classifier tools into one with a document-type parameter (rung 1); moved checklist selection into workflow code keyed on product and customer type (rung 2); added a checklist-version freshness check at ingestion (rung 3); added an explicit "image unreadable — request re-upload" outcome instead of "invalid" (rung 4); raised one tool's timeout and added a retry with an idempotency key (rung 4). No model change.
- **Phase 3:** CI gate at pass^3 ≥ 85%, runbook, monthly review.
- **Day 90:** Success **91%**, pass^3 **86%**, cost per successful task **₹6.80** (fewer retries and smaller context), override rate **12%**. Decision: keep, and move from suggest-only to act-with-approval for low-risk document types.

## 8. A failure story — the rewrite that kept every bug

A different team had a customer-servicing agent at roughly 72% success. Convinced the framework was the problem, they spent four months rewriting it on a newer multi-agent framework, without traces or evals on either version. The new system launched at about 70%. When the team finally did error analysis on both, five of the old system's top seven failure modes were still present in the new one — because their causes were tool descriptions, a stale retrieval index, a missing step limit and an ambiguous category scheme, all of which had been carried across unchanged. The rewrite had also added two new failure modes from agent-to-agent handoffs (Ch15). The lesson is not "never rewrite": it is **measure first**. Frameworks are rarely the root cause, and a rewrite without an eval suite has no way of showing it improved anything.

## 9. Rescuing a coding-agent rollout

The same playbook applies when the broken system is the organization's use of coding agents — the case where developers have Claude Code, Codex or Copilot but the results are disappointing or worrying. Typical symptoms: PRs nobody trusts, flaky CI after agent commits, review fatigue, a secret committed to a branch, cost spikes nobody can attribute. Rescue steps:

- **See it:** enable the agents' native telemetry to your collector (Ch16 §7); label agent-authored commits and PRs; sample 50 agent PRs and do error analysis on what reviewers changed or rejected.
- **Fix what matters:** repository instruction files (e.g., `CLAUDE.md`, `AGENTS.md`) that state build, test and style rules; test coverage as a precondition for agent work in a repo (an agent can't verify what isn't tested); smaller, single-purpose tasks; permission profiles and sandboxing (Ch31); secret scanning and pre-commit hooks.
- **Make it operable:** branch protection and required review for agent PRs; an internal eval suite of real tasks from your own repos to compare agents and settings; per-team cost budgets; a runbook for an agent that misbehaves in CI (Ch29).

## 10. Keep, rebuild or retire

| Decision | Choose it when… |
|---|---|
| **Keep and harden** | Measured success is rising with each fix; the top failure modes have structural fixes; cost per task is acceptable |
| **Rebuild (narrower)** | The job is valuable but the design is wrong — e.g., an autonomous agent where a workflow with one model step would do; the eval suite carries over and proves the rebuild |
| **Retire** | After phase 2, success is still below what a simpler process achieves; the business value doesn't cover cost and risk; or the job no longer exists |

Retiring is a legitimate outcome. A rescue that ends with "we replaced the agent with a 40-line workflow and a single model call" has succeeded.

## 11. Design decisions

- **Measurement before modification**: no fix ships without an eval run before and after.
- **One owner with cross-layer authority** — rescues fail when tools, data and prompts belong to different teams with different backlogs.
- **Simplify by default**: every agent, tool and prompt rule must justify itself.
- **Prefer structural fixes** (tools, workflow, data) over instructional ones (prompts).
- **Fix the platform gaps as you go**: if the rescue needs a change ledger or a runbook template, build it once for every agent.

## 12. Trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| Freeze features during rescue | Focus, faster stabilization | Stakeholder frustration for 60–90 days |
| Human-judged baseline | Trustworthy numbers | A few days of expert time |
| Simplify agents into workflows | Reliability, cost | Less flexibility for unusual cases |
| Rebuild vs harden | Clean design | Months of work; risk of repeating bugs without evals |
| Contain during rescue | Safety | Users lose some automation temporarily |

## 13. Industry implementation

The practices in this chapter are where the agent-evals community converged in 2025–26: start from real failures rather than synthetic tests, read transcripts and do error analysis before writing graders, build small eval sets early and grow them, and prefer simple, composable designs over elaborate multi-agent architectures. Model providers' own guidance on building effective agents makes the same point from the other side — start with the simplest design that works and add complexity only when measurement shows it helps. Organizations that scaled coding agents successfully report the same pattern: repository instructions, test coverage and review discipline mattered more than which agent they chose.

## 14. Hands-on lab — a compressed rescue

Take the Project 1 banking agent and deliberately degrade it: add four overlapping tools, a 60-rule system prompt, a stale document in the index, no step limit, and remove traces. Then run a three-day rescue:

- **Day 1 — See it:** instrument, start a ledger, baseline on 50 human-judged runs, error analysis on 40 failures.
- **Day 2 — Fix:** build a 40-task suite (k=3); fix the top three modes using the fix ladder; record before/after for each fix.
- **Day 3 — Operate:** add a CI gate, write the runbook, and write a one-page keep/rebuild/retire recommendation with the three numbers charted.

Deliverable: the failure-mode inventory, the before/after chart, and the recommendation.

## 15. Architect's take: the banking read

Banks accumulate agent pilots the same way they once accumulated spreadsheets and RPA bots: built quickly by capable teams, valuable, and invisible to operational risk. The architect's contribution to a rescue is to turn each one into a governed system using **platform capabilities that every agent shares** — the telemetry pipeline (Ch16), the eval harness (Ch17), the change ledger, the runbook template and autonomy switches (Ch29), identity and permissions (Ch19). Rescue the first agent by hand; make the second rescue mostly configuration. And put the rescue's evidence — baseline, failure inventory, eval results, decision — into the MRM inventory (Ch20), so "pilot" becomes either a validated production system or a documented retirement.

## 🧭 Lead it: for managers and leaders

**How to tell a system needs a rescue:** it has been in pilot for more than two quarters; the team can't show a quality trend; upgrades are avoided; nobody can say what it costs per task.

**What to fund:** 90 days, one owner, two to four engineers, and a few days of domain-expert time for judging transcripts. No new features in that window.

**What to ask for at each checkpoint:**
- *Day 30:* the baseline numbers and the ranked failure-mode inventory.
- *Day 60:* the eval suite, the top three fixes with before/after numbers, and what was simplified.
- *Day 90:* the gates, the runbook, and a keep / rebuild / retire recommendation backed by the chart.

**What not to accept:** "we need to switch frameworks" or "we need a bigger model" before the failure inventory exists.

## Governance & security lens

A rescued system is a changed system, and the rescue itself must be governed: every fix goes through the change ledger and eval gates it is introducing; containment chosen in week 0 stays until the runbook and gates exist; and the baseline and failure inventory are retained as evidence for model risk management. Rescues regularly uncover security debt — shared credentials, agents with more access than they need, production data in development, secrets in prompts or repositories — and those findings should be triaged as security issues, not rescue backlog items. If error analysis reveals customer harm that went unnoticed, it must be routed to complaint handling and, where required, regulatory reporting (Ch29). Governing question: **Is every agent in production either measured, owned and operable — or scheduled for rescue or retirement?**

## Interview-ready lines

- "Chronic agent problems are measurement problems first: see it, fix the top modes, make it operable."
- "Error analysis — reading a hundred transcripts — beats any framework migration."
- "Work down the fix ladder: tools, workflow, data, boundaries, prompts — the model last."
- "A rewrite without an eval suite has no way of proving it improved anything."
- "Retiring an agent in favor of a 40-line workflow is a successful rescue."

## Interview Questions & Answers

**Q1: You inherit an agent that's been in pilot for a year at about 70% quality. What do you do in your first month?**

I'd freeze feature work, make sure one person owns prompts, tools, data and releases, and contain the agent if it can take consequential actions without anyone seeing them. Then I'd make it visible: instrument it end to end, start a change ledger, and verify the telemetry with real jobs. I'd baseline three numbers — human-judged task success on a random sample, cost per successful task, and an override or escalation rate — and collect 50 to 100 real failures from traces, complaints and corrections. The month ends with error analysis: reading those failures, writing plain notes on the first thing that went wrong in each, clustering and counting them, and producing a ranked failure-mode inventory. Nothing gets "fixed" until that inventory exists, because otherwise we're guessing.

**Q2: What is error analysis, and why does it matter so much?**

It's structured reading of real transcripts: sample runs, write a short plain-language note on the first thing that went wrong in each, cluster the notes into named failure modes, count them, and trace each cluster to the layer that caused it — tools, context and data, missing steps, prompts, or the model. It matters because it replaces opinions with a ranked list, and that list almost always shows that most failures come from fixable system design rather than model capability. It also tells you which graders to build, so the eval suite measures the failures that actually happen rather than ones someone imagined.

**Q3: Explain the fix ladder. Why is changing the model the last rung?**

The ladder orders fixes from most structural and cheapest to most disruptive: reshape or remove tools, move fixed steps into workflow code, fix context and data, add boundaries and guardrails, adjust the prompt, and only then change the model. Structural fixes remove whole classes of failure and survive future model changes. A model change alters behavior everywhere at once, can introduce new regressions, changes cost and latency, and requires the full eval suite and a release gate to accept — so it's the most expensive intervention and the hardest to attribute. In practice most rescues reach their targets without changing the model at all.

**Q4: The team wants to rewrite the agent in a new framework. How do you respond?**

I'd ask for the failure-mode inventory first. If most failures come from tool design, retrieval and data, missing stop conditions or ambiguous categories, a framework change won't fix them — they'll be carried across into the new code. I'd also insist on an eval suite before any rewrite, since it's the only way to show the new version is better. A rewrite can be the right call when the design is genuinely wrong — for example, an autonomous multi-agent system for a job that should be a workflow with one model step — but then it's a narrower rebuild justified by evidence, and the eval suite carries over to prove it.

**Q5: How do you decide whether to keep, rebuild or retire an agent at the end of a rescue?**

Use the numbers from the rescue. Keep and harden if success has been rising with each fix, the remaining top failure modes have structural fixes, and cost per task is acceptable. Rebuild more narrowly if the job is valuable but the architecture is wrong. Retire if, after the fixes, it still underperforms a simpler process, the value doesn't cover the cost and risk, or the job has changed. I'd present that decision with the chart of baseline versus current numbers, because a rescue should end in a defensible decision, not just a better feeling.

**Q6: How would you rescue a struggling rollout of coding agents across an engineering organization?**

Same three phases. To see it, I'd route the agents' native telemetry to our collector with team attributes, label agent-authored commits and pull requests, and do error analysis on a sample of agent PRs — what reviewers changed, rejected or reverted. To fix what matters, I'd add repository instruction files with build, test and style rules, require reasonable test coverage before agents work in a repo, push for smaller single-purpose tasks, and set permission profiles, sandboxing and secret scanning. To make it operable, I'd require review and branch protection for agent PRs, build an internal eval suite from real tasks in our own repositories to compare agents and settings, set per-team budgets, and write a runbook for agents misbehaving in CI.

**Q7: What security issues do rescues typically uncover, and how should they be handled?**

Common ones are shared or human credentials used by agents, permissions much broader than the agent needs, production data or connections reachable from development, secrets in prompts, configuration or repositories, and memory or logs holding personal data without retention rules. These should go straight to the security triage process with normal severity handling rather than sitting in the rescue backlog, because they are risks regardless of whether the agent's quality improves. Where they indicate a past exposure — for example, customer data leaked into a third-party tool — they may also trigger incident response and reporting obligations.

**Q8: How do you know the rescue worked?**

The three baseline numbers have moved and stayed moved: human-judged success up, cost per successful task down or stable, override or escalation rate down — and reliability measured as pass^k at or above the gate. Beyond the numbers, the system is operable: every change goes through the ledger and eval gates, there's a tested runbook and kill switch, an on-call owner, and a monthly quality review. And the team can answer, for any bad output, what the agent saw, what it did and which configuration produced it.
