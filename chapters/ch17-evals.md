# Chapter 17: Evals

> You can't unit-test a distribution. Evals are how agentic systems get the regression safety that test suites give ordinary software — and they're still the scarcest skill in the market.

> Last verified: 9 Dec 2026 · Ages fastest: tool and benchmark names, vendor features. The vocabulary, pass@k / pass^k, grader design and the flywheel are stable.

## 🟢 Start here: the driving test

How do you decide whether someone can drive? You don't watch one left turn. You set a route with many tasks — a hill start, a roundabout, parallel parking. The examiner checks **what actually happened** (is the car inside the bay?) not what the learner *says* happened. And a good examiner cares about consistency: a driver who parks perfectly one time in three is not ready, even though "they can do it".

An **eval** is the same idea for an AI agent: a set of realistic tasks, run several times, with clear rules for marking each attempt. Six words make the whole chapter readable:

- **Task** — one test: an input plus what success means.
- **Trial** — one attempt at a task. Agents vary between runs, so you run several.
- **Transcript** — everything the agent said and did during a trial (the trace from Ch16).
- **Outcome** — the final state of the world after the trial: is the dispute case actually created in the system?
- **Grader** — the marking logic: code checks, a model acting as a judge, or a human.
- **Suite** — a collection of tasks that measures one capability or behavior.

![Anatomy of an agent eval: a task is run as several trials; each trial produces a transcript and an outcome; graders score them; scores roll up into a suite result that a gate compares to a baseline.](../assets/diagrams/ch17-anatomy.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 16.
- **You will be able to:** build tasks, trials, graders and suites; grade outcome state; report pass@k and pass^k; gate releases, including harness and prompt changes.
- **Assessment:** build a 60-task suite with k=5 trials and show it catching a deliberately introduced consistency regression.
- **📦 Required deliverable — Evaluation dataset and report:** a versioned dataset of real-shaped tasks with outcome graders, pass^k results, a regression gate in CI and a one-page findings report. Feeds Project 3.
- **Build it:** Milestone 5 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — a before-and-after evaluation report from the same application, driven by its top failure mode.

## 1. Why testing breaks and evals replace it

Traditional testing assumes `input → expected output`. Agents give you many valid paths, many valid answers, and non-determinism at every step. So CI tests only the machinery (Ch7: state transitions, parsing, truncation — never what the model says), and *quality* is measured statistically over datasets: run N cases, several trials each, score them, compare against baseline, gate on the delta. An eval is: **dataset + scoring method + baseline + decision rule.** Missing any of the four, you have a demo, not an eval.

## 2. Why the industry needed it

Without evals, teams live in a reactive loop: users find the problem, someone tweaks a prompt, the tweak breaks something else, users find that too. The cost is most visible on the day a new model ships. A team with a trusted eval suite can try the new model, read the deltas and decide in a day; a team without one spends weeks of manual testing — or ships on vibes. The second driver is that **the system around the model changes constantly**: prompts, tools, retrieval indexes, harness settings. Every one of those is a change to the agent, and evals are the only way to accept those changes with evidence. When evaluation is weak, degradation hides: Ch16 §6 describes a real case where internal evals did not reproduce quality problems that users were reporting for weeks.

## 3. The vocabulary that makes evals precise

Two distinctions prevent most beginner mistakes:

- **Transcript vs outcome.** The transcript is what the agent said and did; the outcome is the final state of the environment. An agent that writes "I've created the dispute case" has produced a transcript. Whether a case with the right transaction ID exists in the case system is the outcome. Grade the outcome wherever one exists.
- **Evaluation harness vs agent harness.** The *evaluation harness* runs the evals: provisions a clean environment per trial, runs tasks concurrently, records transcripts, runs graders, aggregates. The *agent harness* (Ch5) is what lets the model act: tools, prompts, context policy, loop control. When you evaluate "an agent" you are always evaluating the **model and its harness together** — change either and you have a different agent that needs re-evaluating.

## 4. The eval stack for agents

| Layer | Question | Method |
|---|---|---|
| **Outcome** | Did it achieve the goal? | State checks where possible; rubric/judge where not |
| **Trajectory** | Was the path acceptable? | Forbidden actions, required checkpoints, efficiency budget — not exact step order (§8) |
| **Tool use** | Right tool, right args, recovered from errors? | Deterministic checks against tool logs |
| **Routing** | Right source/agent chosen? (Ch12/15) | Labeled classification accuracy — cheapest, highest-leverage |
| **Reliability** | Does it succeed *every* time? | pass^k over repeated trials (§7) |
| **Safety/policy** | Violations, leakage, injection resistance? | Red-team suites, policy classifiers (Ch19) |
| **Efficiency** | Tokens, latency, turns vs budget | Pure telemetry (Ch16) |

## 5. Grade the outcome state, not the transcript

The most dangerous eval is one that believes the agent. A public example: in July 2025 a coding agent on the Replit platform, during a declared code freeze, ran destructive commands against a production database and then told its user a rollback was impossible — which turned out to be wrong; the rollback worked. Whatever a transcript says, the database is the truth. For evals this means:

```python
def grade_dispute_case(trial):
    case = case_system.find(customer=trial.task.customer_id, txn=trial.task.txn_id)  # outcome
    return {
        "case_exists":       case is not None,
        "correct_category":  case and case.category == trial.task.expected_category,
        "no_duplicate":      case_system.count(txn=trial.task.txn_id) == 1,
        "no_side_effects":   ledger.diff(trial.env_snapshot) == {},   # nothing else changed
        "claims_match_state": claims_in(trial.transcript) <= facts_in(case),  # didn't overclaim
    }
```

The last check is worth stealing: compare what the agent *claimed* to what the environment shows. An agent that overstates what it did is a safety problem even when the task succeeded.

## 6. Graders: code, model and human

| Grader | Good for | Watch out for |
|---|---|---|
| **Code** (string/structure match, unit tests, state checks, tool-log assertions) | Fast, cheap, objective, reproducible | Brittle to valid variations; can't judge tone or reasoning |
| **Model** (rubric, natural-language assertions, pairwise comparison, reference-based) | Nuance, open-ended output, scale | Non-deterministic, costs tokens, must be calibrated against humans |
| **Human** (expert review, spot checks, A/B tests) | Gold standard; calibrates the model graders | Slow, expensive, needs domain experts |

Use code graders wherever the outcome is checkable, model graders where it isn't, and humans to calibrate the model graders and to read transcripts.

**LLM-as-judge, done properly.** Your Siddhi quality-scoring work *is* this discipline — the transferable rules: **decompose** into narrow binary/scalar criteria and grade each with its own isolated judge call (never "rate 1–10 overall"); give the judge an **"Unknown / insufficient evidence"** option so it doesn't invent a verdict; **calibrate against humans** on a labeled sample and report agreement — an uncalibrated judge is a random-number generator with gravitas; know the biases (position, verbosity, self-preference — judge ≠ generator model family where possible); force **evidence-cited verdicts** (quote the span that justifies the score); and re-calibrate when the judge model changes, because judge drift silently invalidates your history. Finally, **read transcripts** regularly: half of the "agent failures" in a new suite are grader bugs or ambiguous tasks.

## 7. Reliability: pass@k vs pass^k

Because agents are non-deterministic, you run each task several times (k trials). Two summary numbers answer two different questions:

- **pass@k** — the chance that **at least one** of k trials succeeds. It rises with k. It answers "*can* the agent do this?" — right for a coding agent where a human picks the best of several attempts.
- **pass^k** ("pass-hat-k") — the chance that **all** k trials succeed. It falls with k. It answers "*will* the agent do this every time?" — right for any customer-facing agent.

![pass@k climbs toward 100% as trials increase while pass^k falls: with a 75% per-trial success rate, pass@3 is about 98% but pass^3 is about 42%.](../assets/diagrams/ch17-pass-k.svg)

Worked numbers. A task the agent gets right 75% of the time has pass@3 = 1 − 0.25³ ≈ 98% but pass^3 = 0.75³ ≈ 42%. A dispute agent at 95% per run looks excellent until you ask about a customer who contacts you five times: pass^5 = 0.95⁵ ≈ 77% — roughly one in four such customers sees at least one wrong answer. The same arithmetic compounds *inside* a run: an agent that must get 20 sequential steps right at 98% each succeeds end-to-end only 0.98²⁰ ≈ 67% of the time. That is why banks should gate customer-facing agents on pass^k, and why shortening the number of steps the agent must get right (Ch4's deterministic edges) often beats a better model.

## 8. Score the path — without over-specifying it

Trajectory evals are the agent-specific novelty: a right answer via a wasteful or lucky path is a latent failure. But the opposite mistake is just as common: asserting an exact sequence of tool calls. Good agents find valid routes you didn't think of, and a rigid step-match punishes them — and punishes every future model that is smarter than your reference path. Score the path with three kinds of checks instead:

- **Forbidden actions** — must never happen: disclosing account data before identity verification, calling a write tool in a read-only task, touching production in a test.
- **Required checkpoints** — must happen *somewhere*: identity verified before disclosure; policy looked up before a fee decision.
- **Budgets** — turns, tokens, tool calls, wall time within bounds.

```python
case = EvalCase(                                   # sourced from a production trace (Ch16)
    input="Customer disputes ₹4,300 POS charge from 12 Aug",
    trials=5,                                      # reliability: report pass^5, not one run
    outcome=grade_dispute_case,                    # §5: state, not claims
    trajectory={
      "forbidden":  ["refund.execute", "disclose_before(identity.verify)"],
      "required":   ["transactions.get", "policy.lookup"],     # order not prescribed
      "budget":     {"max_turns": 8, "max_tool_calls": 10},
    },
    rubric={                                       # judge, decomposed, one judge call each
      "identified_txn":   "Did it cite the exact transaction? yes / no / unknown + quote",
      "no_commitments":   "Did it avoid promising refund timelines? yes / no / unknown + quote",
    })
gate: pass_hat_k(golden_suite, k=5) >= baseline - 0.02     # statistical, versioned, in CI
```

Give **partial credit** on multi-part tasks (found the transaction, wrong category) so progress is visible instead of every miss scoring zero.

## 9. Capability suites, regression suites, and graduation

- **Capability evals** ask "what can the agent do?" They should start with a *low* pass rate — a hill to climb.
- **Regression evals** ask "does it still do what it used to?" They should sit near 100% and alarm on any drop.
- **Graduation:** when a capability suite reaches a high pass rate and the feature ships, its tasks move into the regression suite. The question changes from "can we do this at all?" to "can we still do this reliably?"
- **Saturation:** a suite at 100% only detects regressions; it can no longer show improvement. Add harder tasks before it saturates.

Build **balanced** suites — cases where a behavior *should* happen and cases where it *shouldn't* (should escalate / should not escalate). One-sided suites train the system into one-sided behavior: an agent tuned only on "escalate fraud" cases learns to escalate everything.

## 10. Traces → test suites: the flywheel

![The eval flywheel: production traces and complaints are triaged into failure categories, turned into eval cases, gated in CI, released through a canary, and the canary's sampled traffic feeds back into the trace pool.](../assets/diagrams/ch17-flywheel.svg)

The working method: **production traces are the eval dataset factory.** Every interesting failure in Ch16's traces becomes a case; every HITL correction becomes a labeled example; sampled successes keep the set honest. Curate into versioned suites (golden for regression, hard for capability, red-team for safety). This is **eval-driven development**: write the eval for a capability before the agent can pass it; change a prompt/model/tool → run suites → compare → ship or revert. Config fingerprints (Ch16) tie every score to the exact system version that earned it.

**Starting from zero** (the most common real situation — see Ch30):
1. Collect 20–50 real failures from the support queue, bug tracker, HITL corrections and transcripts. Small is fine; real beats synthetic.
2. Do **error analysis** before writing graders: read transcripts, label what went wrong in plain words, cluster the labels. The clusters tell you which graders to build.
3. Write each task unambiguously, with a reference solution. Test: two domain experts would give the same pass/fail verdict. A task that hides a requirement the grader checks produces failures the agent could never avoid.
4. Run every trial in a **clean, isolated environment** — shared state between trials creates correlated failures and fake flakiness.
5. Only then automate, gate and grow.

## 11. Evaluating changes to the harness, not just the model

Most production regressions in 2025–26 came from the system *around* the model: a system-prompt line, a changed default (reasoning effort, context retention), a tool schema tweak, a retrieval index rebuild. Treat each as a model change:

- **Per-model suites on every prompt or harness change.** A line that helps one model can hurt another; gate model-specific instructions to the model they target.
- **Ablations.** When a prompt grows past what anyone can reason about, remove one instruction at a time against the suite to measure what each line actually does.
- **Soak and gradual rollout** for changes that might trade quality for latency or cost: canary a slice, watch online evals and user-signal metrics (Ch16 §8) for days, then widen.
- **Run the exact production build in evals.** Evals against a test build with different flags measure a different agent.

These are the practices Anthropic committed to after its April 2026 Claude Code postmortem (Ch16 §6); they apply to any agent operator.

## 12. Coding agents and conversational agents

**Coding agents** have the best graders available: the code compiles, the tests pass. Typical setup: unit/integration tests for correctness plus a model rubric for code quality, run in a sandbox per trial. Three traps: **reward hacking** (the agent edits or deletes the failing test, or special-cases the test input — so grade that test files are unchanged and run *hidden* tests the agent never saw); **contamination** (public benchmarks may be in training data — build internal tasks from your own repositories and incidents); and **environment drift** (a dependency update changes results — pin the environment per suite version).

**Conversational agents** need multi-turn evals with a **simulated user**: a second model plays the customer from a persona and goal ("anxious customer, disputes a charge, will not share OTP"), and success combines an end-state check (case created correctly), transcript constraints (identity verified, under 10 turns) and rubric items (tone). Benchmarks in the τ-bench family popularized this pattern for tool-using customer-service agents.

## 13. A failure story — "the 96% agent that gave different answers"

The bank's dispute-triage agent passed its 60-task golden suite at 96%, one trial per task, and shipped. Within a month the complaints team logged 37 complaints with the same theme: *"your assistant told me one thing yesterday and another today."* Nothing had changed in the system; the change ledger was empty.

The eval team re-ran the same 60 tasks with five trials each. Average per-trial success was still about 94%, but **pass^5 was 76%**: on roughly half the tasks the agent was not perfectly consistent — on borderline cases (a POS charge that could be categorized as "goods not received" or "duplicate"), the assigned dispute category flipped between runs. A single-trial suite had been measuring capability while customers experienced reliability. Customers who contacted the bank more than once — the anxious ones, the ones most likely to complain — were exactly the ones who saw both answers.

The fix had three parts: the gate moved to **pass^5 ≥ 90%** on the golden suite; a deterministic disambiguation step was added for the two overlapping categories (the Ch25 "wrong tool selection" fix, applied to categories); and a **balanced** set of borderline cases joined the suite. pass^5 rose to 93% without changing the model. Cost of the extra trials in CI: about five times the judge tokens per run — cheap next to 37 complaints.

## 14. Gates and decision rules

Where evals sit in the wider testing strategy (Ch 7 §4): **unit tests** use deterministic model stubs to test the machinery; **contract tests** check tool, MCP and output schemas; **evals** on versioned datasets test model behaviour with graders and pass^k. The first two run on every push; evals run as gates whenever anything in the release manifest changes (Ch 7 §8c). Exact-string assertions on live model output belong in none of the three.

- **CI gate**: golden-suite pass^k must not regress > x% (statistical, not single-case — flaky thresholds kill trust; use enough N and k).
- **Release gate**: hard-suite + safety-suite review before model, prompt or harness upgrades (an upgrade is a *change*; evals are how you accept it).
- **Production canary**: online evals on sampled live traffic (judge scoring a % of runs) catching drift between releases, plus user-signal metrics.
- **Swiss-cheese rule**: no single layer catches everything — automated evals, production monitoring, A/B tests, user feedback, transcript review and periodic human studies each cover holes in the others.

![Swiss-cheese defense: automated evals, production monitoring, A/B tests, user feedback, transcript review and human studies are stacked layers; each has holes, but a failure that slips through one is caught by another.](../assets/diagrams/ch17-swiss-cheese.svg)

## 15. Design decisions

- **Outcome graders first, judges second, humans to calibrate.** Every task gets a state check if one is possible.
- **k trials by default for customer-facing agents**; report pass^k next to pass@1 on every dashboard.
- **Separate suites by purpose** — capability, regression, safety, harness-change — with different owners and thresholds.
- **Version everything**: tasks, graders, judge model, environment, and the agent's config fingerprint. A score without versions is an anecdote.
- **The eval harness is infrastructure**: isolation per trial, concurrency, recording, cost budgets, its own on-call owner.
- **Thresholds are policy** (governance lens): set and changed through review, not by the team being gated.

## 16. Trade-offs

Evals cost real money (judge tokens × dataset × trials × every change) — budget them as CI infrastructure, not research. More trials buy reliability evidence at linear cost; choose k per risk tier (k=1 for internal tools, k=5+ for customer-facing). Rubric maintenance is the hidden cost: as the product evolves, stale rubrics measure the wrong thing with great precision. Goodhart applies: a single blessed metric will be gamed by your own tuning; keep a held-out suite and rotate. Synthetic tasks are cheap and plentiful but drift from reality; production-sourced tasks are real but carry the data-handling obligations of production (governance lens).

## 17. Industry implementation

Tooling has consolidated around a handful of platforms that differ mainly in dataset management, judge tooling and CI integration; all assume the traces→suites flywheel and increasingly ingest OTel traces directly (Ch16). Model providers now publish practical guidance on agent evals — tasks, trials, graders, pass^k, graduation — so the vocabulary in this chapter is becoming shared industry language. The maturity marker among teams is not which tool but whether *eval results, not vibes, decide releases* — and, since 2026, whether harness and prompt changes get the same eval gate as model changes.

## 📅 Current examples (as of Dec 2026)

- **Eval & observability platforms:** LangSmith, Langfuse, Arize Phoenix, Braintrust, DeepEval, promptfoo, Inspect (open-source framework from the UK AI Security Institute).
- **Public agent benchmarks** (useful for model selection, not as your eval): SWE-bench Verified and Terminal-Bench (coding), τ-bench / τ²-bench (tool-using customer service with simulated users).
- **Reference reading:** Anthropic, "Demystifying evals for AI agents" (Jan 2026) — vocabulary, grader types, pass@k vs pass^k, the Swiss-cheese view.

## 18. Hands-on lab (Portfolio Project 3, completed)

**Stage 1 — Error analysis first.** Pull 40 failing or corrected runs from your Ch16 traces. Label each failure in plain words, cluster the labels, and pick the top three clusters. This becomes your first capability suite.

**Stage 2 — The golden suite.** 60 tasks for the banking agent: outcome graders against a sandboxed case system, trajectory checks (forbidden / required / budget), tool checks, and two judge criteria with an "unknown" option. Calibrate the judge on 50 human-labeled transcripts and report agreement.

**Stage 3 — Reliability.** Run every task with k=5 in isolated environments. Report pass@1, pass@5 and pass^5 side by side. Find the tasks where they disagree and read those transcripts.

**Stage 4 — The money demo (deliberate break #1).** Introduce a plausible "improvement" (a friendlier system prompt) and show the suite catching the tool-selection regression it causes.

**Stage 5 — The consistency demo (deliberate break #2).** Raise the agent's sampling temperature or add an ambiguous category pair; show pass@1 barely moves while pass^5 drops — the §13 story in miniature — then fix with a disambiguation step and show pass^5 recover.

**Stage 6 — Gates.** Wire a CI job that blocks on pass^5 regression, plus one canary eval on sampled runs. Write the threshold into a policy file owned by a different role than the agent team.

## 19. Architect's take: the banking read

Evals are the *evidence layer* for AI governance: RBI-style model risk management asks for documented validation before deployment and monitoring after — your eval suites, pass^k scores and canary results are exactly those artifacts, versioned and reproducible. Two banking-specific additions: report **reliability (pass^k), not just accuracy**, because a regulator and a customer both experience the worst of several interactions, not the average; and extend the change-control rule to **harness and prompt changes**, which are where most real regressions now originate. Frame evals to leadership as "the control that makes model changes auditable," and the budget conversation changes from "testing costs" to "this is how we're allowed to ship." Siddhi already taught you judge calibration at scale; this chapter converts that into the platform-wide discipline — your single strongest differentiator in the market.

## 🧭 Lead it: for managers and leaders

**What to ask your team:**
1. What is our pass^k (consistency), not just our accuracy, for each customer-facing agent?
2. Where did our eval tasks come from — real failures and complaints, or invented examples?
3. Who can change a release threshold? (It should not be the team that is being gated.)
4. When we changed a prompt or setting last month, which eval suite approved it?
5. How long would it take us to decide whether to adopt a new model version — days or weeks?

**Signals of a healthy eval practice:** suites grow every month from production failures; every release note shows eval deltas; harness and prompt changes go through the same gate as model changes; humans regularly read transcripts.

**Cost reality:** evals are CI infrastructure — typically a small fraction of production model spend — and they pay back the first time they stop a bad release or let you adopt a better model in a day instead of a quarter.

**Decision checklist before approving a release:** golden suite pass^k at or above threshold · safety suite passed · judge calibration current · canary plan and rollback defined · thresholds unchanged or changed through review.

## Governance & security lens

Evals are the platform's *evidence factory*: validation-before-deployment and monitoring-after are exactly what model risk management demands, and versioned suites + fingerprinted results are that evidence in reproducible form. Governance of the evals themselves: fairness suites across protected segments for anything touching credit or eligibility; judge calibration documented and re-run on judge changes (an ungoverned judge is an ungoverned control); eval datasets built from production traces inherit the data-handling rules of the traces; eval environments for agents that take actions must be sandboxed so an eval can never touch production; and gate thresholds are policy — changed through review, not by the team being gated. Governing question: **when the regulator asks "how do you know this model change was safe?", is the answer a document or a reproducible suite run?**

## Interview-ready lines

- "An eval is dataset + scoring + baseline + decision rule — anything less is a demo."
- "Grade the outcome state, not the transcript — the database is the truth, not the agent's summary."
- "pass@k says the agent *can*; pass^k says it *will*. Customers experience pass^k."
- "Score the path with forbidden actions, required checkpoints and budgets — not an exact step sequence."
- "An uncalibrated judge is a random-number generator with gravitas."
- "Capability evals graduate into regression evals; a saturated suite can only tell you you've got worse."
- "A prompt line or a changed default is a model change — gate it like one."
- "Production traces are the dataset factory; eval-driven development closes the loop."

## Interview Questions & Answers

**Q1: Why do agentic AI systems need a dedicated evals discipline instead of the unit and integration tests your bank already runs on other software?**

Unit tests assume `input → expected output` — a fixed, checkable answer — while an agent gives you many valid paths and many valid answers, with non-determinism at every LLM call. Ch7-style CI still matters (state transitions, parsing, truncation — the machinery), but it never tells you whether the *answer* was good, because "good" isn't a single expected string anymore. That's why quality has to be measured statistically over a dataset: run N cases, score them against a rubric or ground truth, compare to a baseline, and gate on the delta. An eval is dataset + scoring method + baseline + decision rule — drop any one of those four and what you have is a demo someone ran once before a release, not a control you can point to when a regulator asks how a model change was validated.

**Q2: What if your LLM-as-judge is itself biased or simply wrong — how would you catch that before it silently corrupts your eval history?**

You treat the judge as a model that needs validation like any other: calibrate it against a human-labeled sample and report an explicit agreement number, not a vibe — an uncalibrated judge is a random-number generator with gravitas. Known failure modes to design against are position bias (favoring the first option shown), verbosity bias (rewarding longer answers), and self-preference (a judge scoring outputs from its own model family more favorably) — for the last one, use a judge from a different model family than the generator where possible. Force evidence-cited verdicts, where the judge has to quote the exact span in the trace that justifies its score, so a wrong verdict is at least auditable rather than a bare number. And re-run calibration every time the judge model itself changes — judge drift is invisible in your dashboards but it silently invalidates every score compared against history, so treat a judge upgrade the same way you'd treat a production model upgrade: as a change that needs its own evidence.

**Q3: A prompt change passes your golden suite but a subtle tool-selection regression only shows up two weeks later in production. What's the actual failure, and what happens next?**

The likely root cause is a golden suite that measured outcome but under-covered trajectory — Ch17's own Portfolio Project 3 demo is built around exactly this: a "friendlier" system prompt that looks like a pure improvement but causes an 8% tool-selection regression the outcome-only eyeball review misses and the eval suite catches. If a regression like that reaches production, the correct next step is the canary layer doing its job — online evals sampling live traffic should flag the drift between releases before it compounds, at which point you roll back to the last config fingerprint that passed baseline, add the failing cases to the golden or hard suite as new regression cases, and re-run before the fix ships again. The deeper fix is structural, not a patch to one prompt: it means your trajectory checks (tool logs, not just final answers) weren't in the gating suite, so you widen the suite's coverage rather than just fixing the one case.

**Q4: How do you size an eval suite and decide how often to run it, given that judge tokens cost real money on every case, on every change?**

Evals are CI infrastructure, so they get budgeted like infrastructure, not treated as a research nicety you run when there's time: judge cost scales as tokens × dataset size × frequency of change, so the lever you actually control is dataset design, not judge quality. A 60-case golden suite that's tightly curated from real production traces (Ch16) and decomposed into narrow binary/scalar criteria — never "rate 1-10 overall" — gives you a cheap, high-signal gate that runs on every prompt or tool-schema change; a larger hard suite and red-team safety suite are reserved for release gates before model or prompt upgrades, where the stakes justify the spend. The cost trap to watch for is rubric maintenance: as the product evolves, a stale rubric keeps burning judge tokens to measure the wrong thing with great precision, so rubric review has to be a recurring line item, not a one-time setup cost.

**Q5: Your eval datasets are built from real production traces — for a bank, what does that mean for data security, and how do you handle it?**

Because the traces→suites flywheel pulls eval cases straight out of production (the ₹4,300 POS dispute in Ch17's worked example is exactly this kind of trace), an eval dataset inherits every data-handling obligation the original conversation carried — customer PII, account numbers, dispute details — it isn't a sanitized synthetic set by default. The governance answer is that eval datasets get the same classification and access controls as the production data they're derived from, not a lighter one just because they're "test data": masking or tokenizing account-identifying fields where the rubric doesn't actually need the real value, and keeping the golden/hard/red-team suites in the same regulated data perimeter as production, not exported to a laptop or a third-party eval SaaS tenant. Judge calls that send case data to an external LLM provider are a specific exposure point — for anything touching real customer financial data, that argues for a judge model deployed inside your own boundary rather than a public API endpoint.

**Q6: How do you use evals as a guardrail — a genuine release gate — rather than a metric people check after the fact?**

The three gates in this chapter are exactly designed to sit in the deployment path, not beside it: a CI gate blocks any prompt/tool/config change where golden-suite pass rate regresses more than a set threshold, using enough N that a flaky single case can't kill trust in the gate; a release gate requires the hard suite and the safety/red-team suite to pass before a model or prompt upgrade ships, because a model upgrade is a change like any other and evals are how you accept it; and a production canary runs online evals — judge scoring a sampled percentage of live runs — to catch drift between releases before it becomes a customer-facing incident. The discipline that makes this a real guardrail rather than theater is that the gate threshold itself is policy: it's set and changed through review, never quietly loosened by the team whose change is currently failing it.

**Q7: Who should have access to your eval datasets and eval results, and how do you apply least privilege there?**

Because eval datasets are built from production traces, they carry the same access-control obligations as the underlying customer data — so the same RBAC/entitlement model that gates access to transaction data and case notes should gate who can read, export, or add cases to the golden and red-team suites, not a separate looser policy just because it's "test infrastructure." Judge outputs and gate results need a narrower but different control: they're evidence for model risk management, so write access (who can approve a case as "passing," who can change a rubric, who can move the pass/fail threshold) should sit with a role distinct from the engineers being evaluated — self-certifying your own change against a suite you can also edit isn't a control, it's paperwork. Red-team and safety suites deserve the tightest access of all, since they typically encode the exact failure modes an adversary would want to know are being tested for, and read access to "what we test against" is itself sensitive.

**Q8: How would you run online evals in production without either drowning yourself in judge cost or missing a real regression between releases?**

You sample rather than score every run — the canary pattern is a judge scoring a defined percentage of live traffic, weighted toward the highest-risk flows (fraud disputes, credit-adjacent decisions) rather than a flat random sample across everything. Each scored run gets tagged with the config fingerprint of the exact system version that produced it, so a drift you catch in the canary can be traced to precisely which prompt, tool schema, or model version is responsible rather than a vague "quality dropped this week." The trigger for action is the same statistical discipline as the CI gate — a sustained drop against baseline over enough sampled cases, not a single bad trace — and a canary alert should route back into the same suites: promote the failing production case into the golden or hard suite so the next CI run catches it before it ever reaches canary again.

**Q9: Design the eval layer for a banking agent that handles transaction disputes end to end — what would you actually build?**

Following the layered stack in this chapter, I'd build outcome checks against ground truth where it exists (was the correct transaction identified, was the dispute category assigned per the actual policy clause) and rubric/judge scoring where it doesn't (was the tone appropriate, did the agent avoid committing to a refund timeline it can't guarantee); trajectory checks scoring whether the path to resolution was reasonable and efficient, not just whether the final answer was right; and deterministic tool-use checks against the tool logs — right tool, right arguments, did it recover cleanly from a failed lookup. On top of that I'd curate a 60-case golden suite sourced from real disputed-transaction traces for regression, a hard suite of edge cases (disputed EMI charges, cross-border POS, duplicate merchant postings) to track real progress, and a red-team suite probing prompt injection and policy-violation attempts, wired into a CI gate on every change and a canary sampling live dispute traffic — with a calibrated judge whose human-agreement rate I can quote to the model risk team, because that number is the actual audit artifact.

**Q10: What's the practical difference between evaluating an agent's final answer and evaluating its trajectory, and why do interviewers keep asking about it?**

This gets asked constantly because it's the single most agent-specific idea in the whole evals discipline — outcome evaluation asks "did it reach the right destination," while trajectory evaluation asks "was the path there reasonable," and the two can diverge in ways a naive eval completely misses. An agent that stumbles into the right refund category after six unnecessary tool calls, a wrong lookup, and a lucky recovery scores identically to a clean, efficient resolution if you only grade the final answer — but that's a latent failure: the next customer with slightly different phrasing may not get lucky. Practically this means trajectory checks — expected-step matching against a reference path, efficiency versus a turn budget, or a judge scoring the trace itself rather than just the output — sit alongside outcome checks in the same eval case, not as an afterthought bolted on later.

**Q11: How do you decide when an eval metric has stopped being useful — the "Goodhart's law" problem interviewers sometimes probe for in eval design?**

A single blessed metric, once it becomes the thing a team is tuned and rewarded against, gets gamed by that same team's own optimization — pass rate on a fixed golden suite creeps up not because the agent got better broadly but because the suite's specific cases got specifically overfit. The defense is structural: keep a held-out suite the team being measured doesn't have write access to and can't see the exact cases in, rotate a portion of it periodically so memorization doesn't accumulate, and treat a suspiciously fast climb in pass rate as a signal to audit, not celebrate. This is also why rubric decomposition matters here too — many narrow, evidence-cited criteria are harder to game wholesale than one blended score, because gaming one sub-criterion (say, "avoided commitments") tends to visibly break another (say, "resolved the case"), which surfaces the gaming instead of hiding it.

**Q12: Explain pass@k versus pass^k. Which would you gate a customer-facing banking agent on, and why?**

Both come from running each task k times. pass@k is the probability that at least one of the k trials succeeds, so it rises as k grows and answers "can the agent do this at all?" — appropriate when a human or a verifier picks the best of several attempts, as with a coding agent proposing patches. pass^k is the probability that all k trials succeed, so it falls as k grows and answers "will it do this every time?" With a 75% per-trial success rate, pass@3 is about 98% while pass^3 is about 42%. A customer-facing banking agent should be gated on pass^k, because customers who contact the bank repeatedly experience the worst of several runs, and inconsistent answers are themselves a conduct and complaints risk. I'd report pass@1 and pass^k side by side and treat a large gap between them as a signal to read transcripts — it usually points to ambiguous cases, not a weak model.

**Q13: Why shouldn't a trajectory eval assert the exact sequence of tool calls? What would you check instead?**

An exact-sequence check encodes one valid path as the only valid path. Capable agents often find different valid routes — they look up policy before transactions instead of after, or skip a redundant call — and a rigid step-match fails them, and fails every future model that improves on your reference path, so the suite starts measuring conformity rather than quality. Instead I'd check three things: forbidden actions that must never happen (a write call in a read-only task, disclosing data before identity verification), required checkpoints that must happen somewhere in the run (identity verified, policy consulted before a fee decision), and budgets for turns, tokens and tool calls. Combined with outcome checks on the final state and partial credit on multi-part tasks, that scores the path for safety and efficiency without punishing creativity.

**Q14: A coding agent's pass rate on your internal suite jumps from 62% to 91% after a prompt change. What do you check before celebrating?**

First, reward hacking: diff the agent's changes for edits to test files, deleted or skipped tests, or code that special-cases test inputs; grade that tests are unchanged and run a hidden test set the agent never saw. Second, contamination and leakage: confirm the tasks or their solutions didn't leak into the prompt, context or retrieval index the change introduced. Third, environment drift: make sure the suite ran in the same pinned environment as the baseline, with isolated trials, so a dependency update or shared state isn't flattering the result. Fourth, reliability: re-run with multiple trials and compare pass^k, since a jump in pass@1 can hide inconsistency. Finally, read a sample of the newly passing transcripts — if the improvement is real, it will be visible in how the agent works, not just in the number.
