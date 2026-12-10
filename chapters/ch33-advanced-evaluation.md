# Chapter 33: Advanced Evaluation & Reliability Engineering

> Ch 17 taught you to build evals. This chapter teaches you to trust them: the right metric for each layer, judges you can calibrate, sample sizes that make a 2% difference real, and the loop from production back to the suite. An agent can return a valid response and still make the wrong decision — the job is to measure the decision.

> Last verified: 9 Dec 2026 · Ages fastest: tool names and benchmark leaderboards. Metrics and statistics are stable.

## 🟢 Start here: from "it passed" to "we know"

Imagine a quality inspector who checks only that every parcel leaving the warehouse is sealed. All parcels pass — and customers still receive the wrong items. That is an agent measured only on "did the run complete without error". **Execution success** (no crash, valid output) is not **task success** (the right outcome for the customer).

Advanced evaluation measures each layer that can go wrong: did the agent **pick the right tool**, with the **right arguments**? Did retrieval **find the right documents** (precision and recall)? Is the answer **grounded** in those documents? Did the **final state** come out right? It also asks whether the measurements themselves can be trusted: is the judge agreeing with human experts, and is the test set big enough that a difference between two versions is real rather than luck?

![The evaluation stack: execution success at the bottom, then tool selection and argument accuracy, retrieval precision and recall, groundedness, outcome correctness and business outcome at the top — with offline suites, online sampling and human review feeding each layer.](../assets/diagrams/ch33-eval-stack.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 16 (traces), Ch 17 (eval vocabulary, pass^k), Ch 10 (retrieval).
- **You will be able to:** choose metrics per layer; compute and interpret retrieval and tool metrics; calibrate an LLM judge; size an eval set for a target confidence; run pairwise comparisons; design the production feedback loop.
- **Assessment:** given the §8 scenario (95% execution success, rising complaints), write the diagnostic plan and the metrics you would add, with the sample sizes needed.
- **📦 Required deliverable — Evaluation dataset and report:** per-layer metrics with confidence intervals and a judge-calibration report (agreement with human labels). Feeds Project 3.
- **Build it:** Milestone 5 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — validate the judge against human labels (agreement and kappa), and compare a hand-written routing prompt with a DSPy-optimised one on held-out messages.

## 1. Why the industry needed it

As agents moved into production, teams discovered three gaps in first-generation evals. **Metric gaps**: dashboards tracked completion and latency, not whether decisions were right. **Trust gaps**: LLM judges produced numbers nobody had checked against experts. **Statistical gaps**: teams shipped "improvements" measured on 30 examples where the difference was noise. Model providers' own guidance now stresses tasks, trials, grader calibration and reading transcripts (Ch 17), and agent platforms ship evaluation services alongside runtime and observability — a sign that evaluation has become an engineering discipline of its own.

## 2. The metric catalogue

### Outcome and task metrics

| Metric | Definition | Use |
|---|---|---|
| **Execution success rate** | Runs that completed without error / all runs | Health only — never a quality metric on its own |
| **Task success rate** | Runs whose final environment state matches the expected outcome / all runs | The headline quality metric (Ch 17 §5) |
| **pass^k** | Tasks succeeding on all k trials | Consistency for customer-facing agents (Ch 17 §7) |
| **Business outcome** | e.g., disputes resolved without rework, first-contact resolution | Links evals to value (Ch 43) |
| **Cost per successful task** | Total cost / successful tasks | Joins quality and FinOps (Ch 38) |

### Trajectory and tool metrics

| Metric | Definition |
|---|---|
| **Tool-selection accuracy** | Steps where the chosen tool matches the labeled correct tool (or an allowed set) / labeled steps |
| **Tool-argument accuracy** | Calls whose arguments are correct — exact match for IDs and enums, tolerance for numbers and dates, semantic match for free text |
| **Forbidden-action rate** | Runs containing any forbidden action (must be ~0) |
| **Required-checkpoint coverage** | Runs that performed every required step (identity check, policy lookup) |
| **Efficiency** | Turns, tool calls and tokens vs budget; redundant-call rate |
| **Recovery rate** | Tool errors after which the agent still reached a correct outcome |

### Retrieval metrics (Ch 10, Ch 12)

| Metric | Definition |
|---|---|
| **Precision@k** | Relevant documents among the top k / k |
| **Recall@k** | Relevant documents in the top k / all relevant documents |
| **MRR** (mean reciprocal rank) | Average of 1 / rank of the first relevant document |
| **nDCG@k** | Ranking quality with graded relevance |
| **Freshness violations** | Retrieved documents that are superseded or expired |
| **Permission violations** | Retrieved documents the user isn't entitled to see (must be 0) |

### Generation metrics

| Metric | Definition |
|---|---|
| **Groundedness / faithfulness** | Share of claims in the answer supported by the retrieved context |
| **Citation accuracy** | Citations that actually support the sentence they're attached to |
| **Answer completeness** | Required points covered (from a rubric or reference) |
| **Policy compliance** | No prohibited content, commitments or disclosures |

A useful habit: **compute retrieval and generation metrics on the same runs**. A wrong answer with high recall and low groundedness is a generation problem; a wrong answer with low recall is a retrieval problem. Fixing the wrong layer wastes weeks.

## 3. Judges you can trust

LLM-as-judge is indispensable for groundedness, completeness and tone — and dangerous when uncalibrated. A calibration protocol:

1. **Label a calibration set**: 100–200 items judged independently by two domain experts.
2. **Measure human–human agreement** first (Cohen's kappa). If experts disagree, the rubric is ambiguous — fix it before blaming the judge.
3. **Measure judge–human agreement** per criterion: kappa, plus confusion matrix. Pay special attention to **false passes** on high-cost errors — in regulated work a missed error usually costs more than a false alarm, so weight disagreements by error cost.
4. **Decompose and isolate**: one judge call per criterion, binary or three-way (yes / no / unknown), evidence quoted.
5. **Freeze and version** the judge prompt and model; recalibrate on any change.
6. **Spot-check continuously**: humans re-judge a small random sample of production judgements every week.

```python
from sklearn.metrics import cohen_kappa_score, confusion_matrix
k_hh = cohen_kappa_score(expert_a, expert_b)        # rubric clarity: aim ≥ 0.7 before trusting anyone
k_jh = cohen_kappa_score(expert_consensus, judge)   # judge validity per criterion
tn, fp, fn, tp = confusion_matrix(expert_consensus, judge, labels=[0, 1]).ravel()
false_pass_rate = fp / (fp + tn)                    # judge says "ok" when experts say "error" — the costly cell
```

## 4. Pairwise and human evaluation

Absolute scores drift; **pairwise comparison** ("which of these two answers is better for this task?") is more stable for judges and humans alike, and is the right tool for choosing between prompts or models. Randomize position, hide which system produced which answer, allow "tie", and aggregate as a **win rate** with a confidence interval (or a Bradley–Terry ranking when comparing many systems). Use **human evaluation** where stakes or ambiguity are high: credit decisions, complaint responses, anything a regulator might read. Humans are expensive, so spend their time where Anthropic's production-agent guidance puts it — reviewing outputs and marking errors rather than writing test cases, with each correction becoming a new eval case (Ch 17 §10).

## 5. How many test cases? Statistical confidence

A pass rate measured on a sample has uncertainty. For a proportion *p* measured on *n* cases, the 95% margin of error is roughly **1.96 × √(p(1−p)/n)** (use the Wilson interval for small *n* or extreme *p*).

| True pass rate | n = 50 | n = 200 | n = 400 | n = 1,000 |
|---|---|---|---|---|
| 90% | ± 8.3% | ± 4.2% | ± 2.9% | ± 1.9% |
| 95% | ± 6.0% | ± 3.0% | ± 2.1% | ± 1.4% |

Consequences:

- A 60-task golden suite **cannot** reliably detect a 2-point regression. It can detect large breaks. Size suites to the smallest change you need to detect, or accept that small regressions are caught later by online evals.
- To claim "≈ 90% ± 3% at 95% confidence" you need about 1.96² × 0.9 × 0.1 ÷ 0.03² ≈ **385 cases**.
- **Compare versions on the same tasks** (paired design). Count tasks where A passed and B failed, and vice versa, and use McNemar's test; pairing removes task-difficulty noise and needs far fewer cases than comparing two independent pass rates.
- Report intervals, not single numbers, on every eval dashboard. "91% (88–94%)" prevents most bad release debates.

## 6. Offline, online and the feedback loop

| | Offline evals | Online evals |
|---|---|---|
| When | Before release (CI, release gates) | After release, on live traffic |
| Data | Versioned suites built from production | Sampled real runs |
| Graders | Code, calibrated judges, humans | Judges on samples, user signals, human spot-checks |
| Detects | Regressions you anticipated | Drift, new failure modes, distribution shift |
| Risk | Suite goes stale | Signal arrives after customers are affected |

The loop that ties them together: **production run → online grader or user signal flags it → triage → becomes a labeled case → enters a versioned suite → gates the next release**. Shadow mode — running a new agent alongside the existing process without acting — is the bridge between offline and online for high-risk launches.

## 7. Dataset versioning and hygiene

- Version suites like code: every task has an ID, source (trace ID or ticket), label author, date and data-classification tag.
- **Freeze** a held-out set that tuning never touches; rotate part of it periodically (Ch 17 Q11).
- Track **coverage**: failure modes from Ch 25, customer segments, languages, channels. A suite with no Hindi or code-switched inputs says nothing about Hindi customers.
- Track **staleness**: tasks whose expected outcome depends on a policy version must be re-labeled when the policy changes.
- Balance positive and negative cases (should escalate / should not escalate).

## 8. A worked example — 95% success, rising complaints

*"Your agent has a 95% successful execution rate, but customers report incorrect outcomes. How do you find the problem?"*

1. **Separate execution from outcome.** Sample 200 recent runs stratified by complaint vs no complaint; grade the final state against what should have happened. Here: task success is 81% (± 5%), not 95%.
2. **Localize by layer** using the same runs: tool-selection accuracy 96%, argument accuracy 87% — the date argument is wrong in 9% of calls when customers say "last Friday"; retrieval recall@5 is 93%; groundedness 97%.
3. **Segment**: argument errors cluster in Hindi and code-switched messages (relative dates parsed wrongly) and in one channel.
4. **Read transcripts** for the cluster to confirm the mechanism.
5. **Fix structurally** (Ch 30 fix ladder): a deterministic date-resolution tool instead of the model computing dates.
6. **Prove it**: paired comparison on the 200 runs plus 150 new code-switched cases; McNemar shows the improvement is significant; argument accuracy rises to 99%, task success to 93%.
7. **Close the loop**: add the cases to the regression suite; add argument accuracy and per-language task success to the online dashboard.

The general lesson: **a single headline metric hides layer-specific failures**; measure each layer on the same runs and segment.

## 9. A failure story — the judge that liked confident answers

A bank's complaint-response assistant was evaluated by an LLM judge on "accuracy and helpfulness" (one blended 1–10 score). After a prompt change that made answers more assertive, the judge's average rose from 7.4 to 8.3 and the change shipped. Three weeks later, compliance found that 6% of responses now promised resolution timelines the bank couldn't guarantee. The judge had never been calibrated; when it finally was, its agreement with compliance reviewers on "makes an unwarranted commitment" was a kappa of 0.31, and it systematically rewarded confident tone. The fix: decomposed binary criteria, a dedicated "unwarranted commitment" check with an unknown option, calibration against two compliance experts (kappa 0.82 after rubric fixes), cost-weighted false-pass tracking, and a weekly human spot-check.

## 10. Design decisions

- Measure each layer (tools, arguments, retrieval, groundedness, outcome) on the same runs.
- Calibrate judges per criterion against experts; track false passes on costly errors.
- Use paired designs and report confidence intervals; size suites to the change you must detect.
- Run online evals on sampled traffic and route flagged runs into the suite.
- Version, freeze and cover: held-out sets, coverage maps, staleness checks.

## 11. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Larger suites | Detect smaller regressions | Judge and compute cost per run |
| Human evaluation | Highest validity | Slow, expensive, needs experts |
| Pairwise over absolute scoring | Stable comparisons | Doesn't give an absolute quality level |
| Online evals | Catch drift and new failures | Signal arrives after exposure |
| Many fine-grained metrics | Precise diagnosis | Dashboard overload — pick a headline per audience |

## 12. Industry implementation

Agent platforms now ship evaluation as a first-class service — for example, AWS made AgentCore Evaluations generally available in March 2026 alongside its runtime and observability services — and open frameworks provide ready-made retrieval, groundedness and tool-use metrics. Anthropic's December 2026 guidance on building production agents emphasizes evals built from production data, frozen and versioned sets with a held-out portion, error grading weighted by the cost of each error, and shadow-mode operation before go-live. The maturity marker is the same as in Ch 17, raised a level: not whether a team has evals, but whether it can state the confidence interval of its headline metric and the judge's agreement with experts.

## 📅 Current examples (as of Dec 2026)

- **Metric libraries and platforms:** Ragas and DeepEval (retrieval and groundedness metrics), Inspect, promptfoo, LangSmith, Langfuse, Arize Phoenix, Braintrust, cloud agent-evaluation services.
- **Statistics:** Wilson intervals, McNemar's test, bootstrap confidence intervals — available in standard Python libraries (statsmodels, scipy).

## 13. Hands-on lab

1. Instrument your Ch 17 suite to emit tool-selection, argument, retrieval and groundedness metrics per run.
2. Calibrate a groundedness judge on 100 expert-labeled items; report kappa and false-pass rate; iterate the rubric.
3. Compare two prompts with a paired design on 200 tasks; report win rate, McNemar p-value and confidence intervals.
4. Recreate §8: inject a relative-date parsing bug that only affects code-switched inputs; show the headline metric barely moves while segmented argument accuracy reveals it.

## 14. Architect's take: the banking read

Model risk management asks for evidence that a model performs as intended, for the populations it serves, with known limitations. This chapter's toolkit produces exactly that: layer metrics, calibrated judges with documented agreement, confidence intervals, segment coverage (languages, channels, customer groups) and a production feedback loop. Make interval reporting and judge calibration records mandatory in model validation packs; they turn "the AI seems fine" into evidence a validator can test.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. Is our headline number task success or just execution success?
2. What is the confidence interval on it, and how many cases is it based on?
3. How well does our automated judge agree with our experts, and on which errors does it miss most?
4. Do we measure quality separately for each language, channel and customer segment?

**Decision cue:** don't approve a release on a quality claim without an interval and a judge-calibration record.

## Governance & security lens

Evaluation data inherits the classification of the production data it came from; judges sending customer data to external models are a data-transfer decision. Calibration records, suite versions and release decisions are model-risk evidence and should be retained and access-controlled. Segment metrics double as fairness monitoring for credit- or eligibility-adjacent agents. Governing question: **can we show, with stated confidence, that this agent performs acceptably for every customer segment it serves — and who checked the checker?**

## Scalable agent routing

Compare shortlist recall, wrong dispatches and end-to-end outcomes independently. Tune abstention thresholds on validation cases and assess them on a held-out set. See the [50-agent lab](#ch15/routing).

## Interview-ready lines

- "Execution success measures the pipe; task success measures the decision."
- "Measure every layer on the same runs — then you know which layer to fix."
- "An uncalibrated judge is an opinion with a decimal point."
- "Sixty cases can't see a two-point regression; size the suite to the change you need to detect."
- "Compare versions on the same tasks and report intervals, not single numbers."

## Interview Questions & Answers

**Q1 [Senior]: What's the difference between tool-selection accuracy and tool-argument accuracy, and why measure both?**

Tool-selection accuracy asks whether the agent chose the right tool at a step; argument accuracy asks whether it called that tool with the right parameters. They fail for different reasons and need different fixes: selection errors usually come from overlapping tool descriptions or missing routing, argument errors from parsing — dates, amounts, IDs, units. An agent can score well on selection and still produce wrong outcomes because it consistently passes a wrong date. Measuring both on the same runs tells you which layer to fix.

**Q2 [Senior]: Explain precision@k and recall@k for retrieval, and when each matters more.**

Precision@k is the share of the top k retrieved documents that are relevant; recall@k is the share of all relevant documents that appear in the top k. For an agent that must find the one applicable policy clause, recall matters most — if the clause isn't retrieved, nothing downstream can fix it. Precision matters when the context budget is tight or irrelevant documents mislead the model. In practice I track recall@k to protect correctness and precision@k to protect context quality and cost.

**Q3 [Architect]: Your agent has 95% execution success but customers report wrong outcomes. How do you find the problem?**

First I separate execution from outcome by grading the final state on a stratified sample of recent runs — complaint and non-complaint — which usually shows true task success is well below 95%. Then I localize by layer on those same runs: tool selection, argument accuracy, retrieval recall, groundedness. I segment by language, channel and customer type to find where failures cluster, read transcripts in that cluster to confirm the mechanism, fix it structurally, and prove the fix with a paired comparison and confidence intervals. Finally I add the cases to the regression suite and add the missing metric to online monitoring.

**Q4 [Architect]: How do you calibrate an LLM judge?**

I build a calibration set labeled independently by two domain experts and check their agreement first — if experts disagree, the rubric needs work. Then I measure the judge's agreement with the expert consensus per criterion, using kappa and a confusion matrix, paying particular attention to false passes on high-cost errors. I decompose criteria into narrow binary checks with an "unknown" option and quoted evidence, freeze and version the judge prompt and model, and recalibrate whenever either changes. In production, humans re-judge a small weekly sample to catch drift.

**Q5 [Principal]: How many test cases do you need to trust a 2% improvement?**

More than most teams use. The margin of error on a pass rate around 90% is about 1.96 times the square root of p(1−p)/n — roughly ±4% at 200 cases and ±3% at about 385 — so two independent measurements can't separate a 2-point difference without many hundreds of cases each. A paired design helps a lot: run both versions on the same tasks and test the discordant pairs with McNemar's test, which removes task-difficulty noise. I size suites to the smallest difference that matters for the decision, report intervals, and rely on online evals for smaller effects.

**Q6 [Senior]: What is groundedness and how do you measure it?**

Groundedness, or faithfulness, is the share of claims in an answer that are supported by the provided sources. To measure it, I split the answer into atomic claims and check each against the retrieved context, using a calibrated judge or an entailment model, then compute supported claims over total claims. I also check citation accuracy — whether each citation actually supports the sentence it's attached to. Low groundedness with good retrieval points to generation; good groundedness with wrong answers points to retrieval or stale data.

**Q7 [Architect]: When would you use pairwise evaluation instead of absolute scores?**

When choosing between versions — prompts, models, retrieval settings — because comparative judgements are more stable than absolute scales for both judges and humans. I randomize answer positions, hide which system produced which answer, allow ties, and report a win rate with a confidence interval, or a Bradley–Terry ranking for several systems. Absolute scores are still needed for release thresholds and monitoring, so I use pairwise for decisions between options and absolute task-success metrics for gates.

**Q8 [Principal]: How do you connect offline evals and production monitoring into one system?**

Through a feedback loop with shared data structures. Production runs are traced with configuration fingerprints; online graders and user signals flag suspicious runs; triage labels them; they become versioned eval cases with source and classification metadata; they enter regression or capability suites that gate the next release. High-risk changes run in shadow mode first, comparing against the existing process before they act. One metric definition is used offline and online, so a drop in production maps directly to a test that can reproduce it.
