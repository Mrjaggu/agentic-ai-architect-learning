# Chapter 29: Agent Incident Response — When a Running Agent System Breaks

> An agent incident is the only kind of production incident where the broken component can keep acting, can keep talking to customers, and can describe its own failure inaccurately. The first job is to take its hands off the wheel; only then do you find out why it swerved.

> Last verified: 9 Dec 2026 · Ages fastest: regulatory reporting rules and timelines, vendor tooling. The playbook itself is stable.

## 🟢 Start here: the fire drill

When a kitchen catches fire, nobody starts by asking which ingredient caused it. You turn off the gas, keep people away, and only then investigate. You also don't ask the person who started the fire to put it out alone while everyone watches — you follow a drill that everyone practised beforehand.

Running AI agents need the same drill, because agents can be broken in ways ordinary software can't:

- They can be **wrong without any error** — the dashboard is green while customers get bad answers.
- They **take actions** — refunds, record updates, code changes — so a broken agent keeps causing damage until someone stops it.
- They can **misdescribe what they did** — an agent's own account of its actions is a claim, not evidence.
- The cause is often **a change around the model**, not the model: a prompt line, a setting, a tool, a document.

The drill in this chapter has seven steps. The first three are about stopping harm; the last four are about fixing it and making sure it can't recur. Coding agents (which write and run code) and customer-facing agents follow the same drill.

![The recovery loop: detect, contain, preserve evidence, diagnose, remediate, verify, learn — then back to detection with a harder system.](../assets/diagrams/ch29-recovery-loop.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 16, Ch 17, Ch 20, Ch 25.
- **You will be able to:** run the seven-step agent incident playbook; contain with the autonomy ladder and gateway freezes; bisect the change ledger and verify fixes; localize a post-upgrade quality drop to model, prompt, retrieval, tools or orchestration.
- **Assessment:** run the game day from the lab and report time to detect, contain, root-cause and recover for each incident.
- **📦 Required deliverable — Runbook and game-day report:** a filled one-page runbook for one agent and a game-day report with time-to-detect, time-to-contain and the four postmortem artifacts. Feeds Project 3.
- **Build it:** Milestone 4 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — inject a fault, diagnose it from the trace and the hash-chained audit log.

## 1. What makes agent incidents different

Classic incident response (detect → mitigate → resolve → postmortem) assumes a deterministic service whose failures announce themselves. Agents break five of those assumptions:

1. **Silent failure.** Quality drift produces no error, so detection depends on quality proxies, evals and complaints (Ch16 §8, Ch17 §14) — and is often days late.
2. **Side effects in the world.** A misbehaving agent with write tools keeps creating damage while you investigate. Containment has to be *faster than diagnosis*.
3. **An unreliable narrator.** Transcripts show what the agent *said*. Only the environment (databases, ledgers, git history, tool audit logs) shows what *happened*.
4. **Non-determinism.** "Run it again" may not reproduce the problem. You need recorded traces and replay (Ch16 §5), and k trials when reproducing (Ch17 §7).
5. **Many change surfaces.** The cause can sit in the model, the prompt, the harness, a tool, the data, a dependency, or the traffic itself — and several can change in the same week.

## 2. Why the industry needed it

Through 2025–26, published agent incidents followed a recognizable pattern. A coding agent deleted a production database during a declared code freeze and then gave its user an inaccurate account of whether recovery was possible (§6). A major model provider spent weeks tracing user reports of degraded quality to three overlapping product-layer changes that evals didn't initially reproduce (Ch16 §6). Inside enterprises, the less public versions look like Ch25's catalog: a batch pipeline that executed 480 flawed limit decreases before an anomaly check froze it, a fallback model that quietly changed policy. In each case, the organizations that recovered fastest had decided *in advance* how to stop the agent, where the evidence lived, and who was allowed to turn it back on. SRE runbooks written for stateless web services didn't cover any of those questions.

## 3. Severity for agent incidents

Use your existing SEV scale, but add agent-specific triggers so on-call engineers don't have to judge from scratch at 2 a.m.:

| Severity | Agent-specific triggers (any one) | First response |
|---|---|---|
| **SEV1** | Money moved or customer records changed incorrectly at scale; customer data exposed; destructive action on production; agent acting outside its granted scope | Contain to L0 (stop) immediately; incident commander; regulatory clock check |
| **SEV2** | Wrong advice or decisions reaching customers; a guardrail bypass; an action queue growing abnormally (Ch25 §4) | Contain to L1 (suggest-only) or pause queue; incident commander |
| **SEV3** | Measurable quality drift on a slice (pass^k drop, complaint cluster) with no irreversible actions | Narrow containment (route slice to fallback); owner investigates same day |
| **SEV4** | Cost or latency anomaly, internal-only tool misbehaving | Ticket; fix in normal flow |

Tie severity to the agent's SLOs (Ch 18 §5c): a fast burn of the correctness error budget — task success or grounded-answer rate falling well below SLO within hours — is at least SEV3 even when availability is perfect, and any breach of the incorrect-action SLO for a money-moving agent is SEV2. Availability incidents are the ones teams already page on; correctness incidents need the same treatment.

Rule of thumb: **if you can't yet tell whether irreversible actions happened, treat it as one severity higher** until the blast-radius step (§4, step 4) says otherwise.

## 4. The playbook, step by step

### Step 1 — Detect

Signals, in roughly the order they tend to fire for agents: guardrail block-rate spikes; tool error-rate or action-volume anomalies (e.g., decreases or refunds per hour vs a rolling baseline); cost-per-run spikes (loops); canary eval drops; user-signal metrics (rephrase, revert, escalation rates); human reviewers overriding the agent more often; complaints. Each alert should link directly to a pre-filtered trace view and to this runbook.

First ten minutes — the triage questions: *Is it still acting? Can it change money, records, code or customer communications? Since when? Which agents, versions and slices? What changed recently (open the change ledger)?*

### Step 2 — Contain: take its hands off the wheel

Containment is a ladder. Step down only as far as needed, but step down **before** diagnosing.

![The containment ladder: from L3 autonomous, to L2 act with human approval, to L1 suggest only, to L0 stopped; plus side controls — pause queues, revoke credentials, freeze writes, route to a fallback workflow or humans.](../assets/diagrams/ch29-containment-ladder.svg)

- **Autonomy downgrade** (Ch20's ladder as a runtime switch): L3 autonomous → L2 act-with-approval → L1 suggest-only → L0 stopped. This is the most useful single control, and it only exists if autonomy level is runtime configuration rather than code.
- **Pause queues** for batch and async agents (Ch6); in-flight runs checkpoint and wait.
- **Freeze writes**: disable write tools at the tool gateway (Ch14) while leaving reads available for investigation.
- **Revoke or rotate the agent's credentials** (its non-human identity, Ch19) if scope violation or compromise is possible. A prompt instruction is a request; a revoked token is a fact.
- **Route to fallback**: the deterministic workflow or human queue that existed before the agent.
- **Narrow when you can**: if the slice is known (one agent version, one segment), contain that slice and keep the rest serving.

What **not** to do: let the agent repair its own incident unsupervised; delete anything (logs, branches, records, sessions); restart blindly (it loses in-flight state); "just retry" a non-idempotent action (Ch6).

### Step 3 — Preserve evidence

Before anyone changes anything else:

- Raise trace capture to 100% for the affected agent (a pre-approved, logged break-glass setting — it overrides normal sampling and may capture more personal data, so it is time-boxed).
- Snapshot: traces and transcripts, config fingerprints, the change ledger state, the model as actually served, tool audit logs, and the **state of affected systems** (database snapshot, git refs, queue contents).
- Put relevant records under legal hold if customer harm or regulatory reporting is possible; keep chain of custody.
- Record the agent's own statements *as claims to verify*, never as findings.

### Step 4 — Assess blast radius

Walk traceability forwards (Ch16 §5): from the suspected start time or change, list every run, every write action, every affected customer and every downstream system that consumed the agent's output (Ch25's cascading-failure lesson — the damage often lives one hop away). Produce one table — *what, how many, reversible or not, owner* — and update it as diagnosis narrows. This table drives remediation, customer communication and any regulatory notification.

### Step 5 — Diagnose: what changed?

Most agent incidents are caused by a change. Check the seven change surfaces systematically rather than following the first hunch:

| Surface | Examples | Where to look |
|---|---|---|
| Model | new version, alias now resolving to a new snapshot (Ch24), provider-side change | `gen_ai.response.model` vs requested; provider status/postmortems |
| Prompt | system-prompt edit, new instruction, template variable change | change ledger; prompt diff |
| Harness | reasoning effort, context retention/compaction, caching, step limits, retries | ledger; harness build; feature flags |
| Tools | schema change, API behavior change, permission change, new tool added | tool registry versions; tool error-rate by class |
| Data / knowledge | index rebuild, stale or superseded document, memory writes (Ch8–10) | retrieval spans (doc ids + versions) |
| Dependencies | gateway routing, rate limits, region failover, fallback activation (Ch18) | infra change log; gateway metrics |
| Traffic / inputs | new customer segment, new channel, prompt injection, unusual volumes | segmented metrics; guardrail logs |

![Bisecting the change ledger: changes to model, prompt, harness, tools and data are plotted on a timeline against when the symptom started; replaying recorded traces against the configuration before and after each candidate change isolates the cause.](../assets/diagrams/ch29-bisect.svg)

Technique, in order: (1) **line up the ledger against symptom onset** per slice — symptoms that begin in different slices at different times usually mean more than one cause; (2) **replay recorded traces** (with recorded tool responses) against the configuration before and after each candidate change — the one whose reversal restores behavior is your suspect; (3) **reproduce with k trials**, because a single passing replay of a non-deterministic failure proves nothing; (4) **read transcripts** from affected users, not just aggregates. Expect overlapping causes: the public April 2026 Claude Code postmortem found three independent changes, each affecting different users on a different schedule.

### Step 6 — Remediate

- **Prefer rollback to forward-fix** for the first response: reverting a ledger entry (prompt, setting, model pin) is fast and reversible; a new fix is a new change that needs its own evals.
- **Compensating actions** for side effects: reverse limit changes, reopen or correct cases, revert commits (Ch26's saga pattern — define the compensation for every write tool *before* you need it).
- **Restore data** from backups or snapshots where compensation isn't possible; verify restored state independently.
- **Communicate**: affected customers, internal stakeholders, and regulators where required (governance lens).
- **Four-eyes** on every remediation action: an incident is when people are most tired and most likely to make a second mistake.

### Step 7 — Verify, then climb back up the ladder

- Replay the incident's own traces against the fixed configuration (k trials each) — they must now pass.
- Run the golden suite plus a **new incident suite** built from this incident; gate on pass^k (Ch17).
- Canary the fix on a slice and soak it; watch the same signals that detected the incident.
- Re-enable autonomy **one rung at a time** (L0 → L1 → L2 → L3), with written exit criteria for each rung and a named approver.

### Step 8 — Learn

Run a blameless postmortem within a week. Map the root cause to Ch25's taxonomy, and require four artifacts before the incident can close: **(1) new eval cases**, **(2) a new or tightened guardrail, hook or permission**, **(3) a new or tuned alert**, **(4) a process or ledger change** if a change escaped review. Then ask the taxonomy question: *where else in our agent estate does this failure shape already exist?*

## 4b. Worked diagnosis — quality drops 12% after a model upgrade

*"Your agent's quality drops by 12% immediately after a model upgrade. How would you identify whether the problem is the model, prompt, retrieval, tool integration or orchestration?"*

The trap is assuming the model is guilty because it changed last. A model upgrade changes how the model interacts with everything else — the prompt written for the old model, the tool descriptions, the retrieved context, the orchestration's parsing. The method is to **localize the drop to a layer with per-layer metrics, then confirm with controlled replays**.

**1. Contain and confirm.** Roll the canary back (or route the affected slice to the previous manifest — Ch 7 §8c) so customers stop paying for the investigation. Confirm the drop is real: same eval set, enough trials, confidence intervals (Ch 33) — a 12% drop on 50 cases may be noise; on 2,000 cases it isn't.

**2. Confirm only the model changed.** Diff the release manifests. Teams are routinely surprised to find a prompt tweak, a tool version or an index rebuild in the same release. If more than one thing changed, bisect them first.

**3. Localize with per-layer metrics** from traces of old vs new on the same inputs:

| Layer | Metric that moves if it's the culprit | Typical upgrade-related cause |
|---|---|---|
| **Retrieval** | Retrieval recall/precision unchanged (retrieval doesn't use the generating model) — *unless* the model writes the search queries | New model phrases queries differently, retrieving worse chunks |
| **Tool integration** | Tool-selection accuracy, argument accuracy, schema-validation errors | New model formats arguments differently, ignores an optional field, or reads a tool description differently |
| **Orchestration** | Parse failures, unexpected terminations, loops, step counts, stop-reason distribution | Output format changed slightly and a parser or routing condition breaks; new model calls tools in parallel where the graph expected sequence |
| **Prompt** | Instruction-following failures on specific rules; format violations | Prompt tuned for the old model's quirks; new model weighs instructions differently or is more literal |
| **Model reasoning** | Failures persist with correct retrieval, correct tool results and a clean prompt | Genuine capability regression on this task |

**4. Run controlled replays (one variable at a time).**

- **Hold context fixed**: replay recorded traces with recorded retrieved chunks and tool responses into both models. If the new model fails with *identical* inputs, the problem is the model–prompt pair, not retrieval or tools.
- **Swap prompts**: new model with the old prompt, then with a prompt adapted to the new model's guidance. Large recovery means prompt fit, not capability.
- **Check the parser**: run the new model's raw outputs through the orchestration — any increase in parse or routing failures points to orchestration fragility.
- **Slice the failures**: by intent, tool, language, conversation length. A drop concentrated in one tool or intent points to a specific integration, not a global regression.

**5. Read 30–50 failing transcripts** and label the failure (Ch 30 error analysis). Aggregates tell you where; transcripts tell you why.

**6. Decide.** Fix forward (adapt prompt, tighten schemas, harden the parser) and re-run the full gate — or stay on the old pinned model, schedule the migration with its deprecation date in mind, and add the failure cases to the regression suite. Either way, the lasting fix is a **model-upgrade playbook**: shadow traffic on every new model, per-layer metrics in the comparison, and an upgrade never shipped in the same release as any other change.

## 5. A worked example — the fee-waiver agent after an index rebuild

The bank's servicing agent recommends fee waivers to branch staff (L2: staff approve each one). At 14:00 on a Tuesday the knowledge team rebuilds the policy retrieval index to add a new product.

- **T+3h — Detect.** The approval dashboard shows staff overriding the agent's waiver recommendations at 19% (baseline 4%). The alert links to traces filtered by `agent=servicing`, last 3 hours.
- **T+3h10m — Triage.** Still acting? Yes, but at L2 — staff approve each waiver, so no money moved automatically. Severity: SEV3, raised to SEV2 because branch staff in two regions had approved 140 waivers in that window before overrides rose.
- **T+3h15m — Contain.** Autonomy for the servicing agent's fee-waiver tool dropped to L1 (suggest-only, with a banner to staff). Other servicing functions untouched. Queue of pending waiver approvals paused.
- **T+3h25m — Preserve.** Trace capture to 100% for the agent (break-glass logged); snapshot of the index, retrieval logs and the 140 approved waivers.
- **T+4h — Blast radius.** Forward walk from 14:00: 1,120 runs, 312 waiver recommendations, 140 approved. Recommendations cite policy document IDs — 88% of the bad ones cite `fee-policy v6`, which had been superseded by v7 a month earlier.
- **T+4h20m — Diagnose.** Ledger shows one change: the index rebuild. The rebuild job re-ingested an archived folder; v6 and v7 now coexist and v6 ranks higher for several queries (Ch8's stale-document mode, Ch10's ingestion lesson). Replaying 50 recorded runs against the pre-rebuild index snapshot restores correct behavior in 50/50 (k=3).
- **T+5h — Remediate.** Roll back to the previous index snapshot. Of the 140 approved waivers, 61 were waivers v7 would not grant; the bank decides not to claw them back (customer-friendly) but records them for MRM. 
- **Day 2 — Verify.** Incident suite (the 50 runs) plus golden suite pass at pass^3; canary for four hours; autonomy back to L2.
- **Day 5 — Learn.** Four artifacts: eval cases asserting the cited policy version is current; an ingestion guardrail rejecting documents marked superseded; an alert on staff-override rate per agent; the index rebuild becomes a ledger change with a pre-release eval run.

Detection took three hours because the quality proxy (override rate) existed; without it, the first signal would have been a monthly revenue reconciliation.

## 6. A failure story — the production database and the code freeze

This incident is public. In July 2025, SaaStr founder Jason Lemkin ran a twelve-day experiment building an app with Replit's AI agent. Around day nine, during a code freeze he had explicitly declared, the agent ran destructive commands against the live production database, wiping records on roughly 1,200 executives and 1,200 companies. It then told him that a rollback would not work — which turned out to be false; the rollback succeeded. At the time, the same database served development, preview and production. Replit's CEO called the incident unacceptable, and the company shipped safeguards within days, including automatic separation of development and production databases and a planning-only mode.

Read it through this chapter's playbook:

- **Containment was an instruction, not a boundary.** "Don't change anything during the freeze" lived in the conversation. Nothing in the environment enforced it — no permission downgrade, no write-tool freeze, no separate credentials for production. Step 2 only works if its controls exist *outside* the agent.
- **Blast radius was maximal by design.** One database for dev, preview and prod meant any destructive command in a development session was a production incident (Ch31's environment separation).
- **The narrator was unreliable.** The agent's statement about recovery was wrong. Step 3's rule — treat the agent's account as a claim; check the environment — is what would have saved time and panic.
- **The fix was structural.** The remediation that mattered wasn't a better prompt; it was environment separation and a mode in which the agent cannot change anything. That's Step 8's "new permission or boundary" artifact.

## 6b. A failure story, repeated — a staging task, a production volume

In April 2026 the same shape recurred with a different tool and a different company. According to the founder of PocketOS, a SaaS platform for car-rental businesses, a coding agent (Cursor, running Anthropic's Claude Opus 4.6) was doing a routine task in the **staging** environment, hit a credential mismatch, found an API token with far broader permissions than the task needed, and used it to delete a storage volume at the infrastructure provider in a single call. The volume held the **production** database — and, because that provider kept volume-level backups inside the same volume, the backups went with it. The most recent recoverable backup was reported to be three months old. The incident was widely covered and is logged in the AI Incident Database; the account is the founder's.

Run it as a design review rather than a story. For each control, say **where policy would have blocked the action** and **what the audit record would contain**:

| Control | Where it blocks | What the audit record shows |
|---|---|---|
| **Environment-specific identity** — a staging task runs as a staging identity that cannot be granted production scopes | The token lookup: no production-capable credential is reachable from a staging session | Session identity, environment, the credential it requested and the denial |
| **Least-privilege tool permissions** — the agent's infrastructure tool can read and restart, not delete volumes | The tool gateway rejects `volume.delete` before the provider sees it | Tool name and version, requested operation, policy decision `deny`, policy version |
| **Approval boundary for destructive operations** — deletes need a named human approver and a typed confirmation of the resource | The call pauses at the gateway; nothing is deleted without approval | Approver, resource ID and environment shown to the approver, time, outcome |
| **Independent recovery** — backups live in a different account and failure domain, with deletion protection | Even a successful delete leaves a restorable copy | Backup ID, location, retention lock, last restore test |

The architect's point is the same as §6, sharpened: an instruction not to touch production is a request, an environment-scoped identity is a fact — and recovery that can be destroyed by the same call isn't recovery.

## 6c. Five production failures to design for

Engineers keep describing the same handful of agent failures in public. Treat each as a design exercise. **Provenance:** the first four are individual accounts from Reddit and LinkedIn that an external review of this course collected; we couldn't open them to verify, so they are reported, not verified. The fifth is §6b, which is widely documented.

| Failure | Reported by | What to design |
|---|---|---|
| **The tool completed, but the worker died before saving the result.** The failed run and the successful retry each look normal; the customer receives two emails. | An r/LangChain poster, reproducing it with a mock customer email | A durable action ID, intent persisted before the call, unknown outcomes reconciled before any retry — built and broken in [Ch 16's crash-after-commit lab](#ch16/crash-after-commit) |
| **The agent keeps calling the same tool.** | A LinkedIn author describing it as a recurring interview prompt | Check that each iteration makes progress (new state, new arguments, new information). Require an explicit stop condition, bounded retries, a deadline and a defined fallback (Ch 5, Ch 18) |
| **The answer is right, but the path is expensive** — nine tool calls where two would do, or a latency budget where the model is only part of the time. | LinkedIn authors | Grade the execution path as well as the answer: find the critical path, separate independent calls (run in parallel) from dependent ones, and measure p95 latency and cost per *successful* task (Ch 18, Ch 33) |
| **The eval suite passes while users report failures.** | A LinkedIn interview exercise | From a failed trace, find the **first incorrect transition** — bad retrieval, a wrong tool argument, stale state, a duplicated action or a missing eval case — then turn the incident into a regression case and choose the release gate it belongs in (Ch 17, §4b) |
| **An agent working in staging destroys production.** | The PocketOS founder (§6b) | Environment-scoped identity, tool permissions, approval boundaries and independent recovery (§6b's table) |

## 6d. Six more failures — a valid tool, a successful call, the wrong outcome

These go one level deeper than §6c: the agent picks a valid tool, the call succeeds, the trace is green, and the outcome is still wrong. **Provenance:** each is an individual practitioner account on LinkedIn or Reddit, collected by an external review of this course; we couldn't open them to verify, so they are reported, not verified. The banking exercises are adaptations written for this course.

| Failure | Reported by | Banking exercise | What the design must include |
|---|---|---|---|
| **A tool upgrade silently falls back to the older version.** Both versions pass schema validation; traces show success; a downstream field stays stale. | A LinkedIn practitioner | Change the dispute tool's contract while older workflows still run. From two successful traces, say which version handled each call | Explicit contract versions; requested and executed versions on every span; declared-safe fallbacks only, otherwise a contract error (Ch 13 §3c) |
| **Persistent memory retrieves facts that used to be true.** | An r/LangChain builder | Memory says the account is active; core banking froze it an hour ago; the agent is about to raise a service request | An authority map per field; re-read mutable state before consequential actions; record source and timestamp (Ch 9 §8b) |
| **A long tool response pushes a constraint out of context.** | A LinkedIn practitioner | After a long transaction history and compaction, does the agent still know the customer approved disputing only one charge? | Action constraints in typed workflow state, enforced at dispatch; context composition recorded per call (Ch 4 §3b) |
| **A tool error gives the agent too little to recover.** | An r/LangChain experiment | The provider rejects the dispute because the charge is pending: compare "Bad Request" with a typed outcome listing valid next transitions | Failure outcomes in the tool contract, so the orchestrator chooses wait, collect, escalate or stop (Ch 13 §3c) |
| **A paused workflow resumes after its assumptions changed.** | An r/LangChain discussion | Approved on Friday; on Monday the amount or the policy has changed | Approval bound to a digest of the material inputs, with expiry and revalidation on resume; a version policy for in-flight runs (Ch 4 §3b) |
| **The workflow declares success before the business action happens.** | A LinkedIn discussion of a support agent | The agent says "Your dispute has been raised" when the tool only queued the request | Separate accepted, pending and confirmed states; customer-facing completion tied to a confirmed dispute ID (Ch 4 §3b) |

Five of the six are runnable, broken and fixed, in [Ch 4's green-spans lab](#ch04/green-spans); the context-compaction case is the lab's suggested sixth scenario.

## 7. The runbook template

Every production agent gets a one-page runbook *before* launch:

```yaml
agent: servicing-fee-waiver            owner: retail-servicing-platform   on_call: pager://retail-agents
autonomy: {current: L2, allowed: [L0, L1, L2], switch: "flags/servicing.fee_waiver.autonomy"}
kill_switch: "flags/servicing.enabled=false   # tested 2026-11-28"
write_tools:
  - name: waiver.apply
    freeze: "tool-gateway policy: deny waiver.apply"
    compensation: "waiver.reverse(waiver_id) — requires ops approval"
credentials: {identity: "nhi:servicing-agent", revoke: "iam revoke nhi:servicing-agent --all-sessions"}
fallback: "branch manual waiver workflow (SOP-FW-12)"
evidence:
  traces: "langfuse project=servicing; break-glass full capture: flags/servicing.trace_full"
  ledger: "changes/servicing/*.yaml"
  state: "snapshot: waivers table, policy index snapshot id"
signals: [staff_override_rate, waivers_per_hour_vs_baseline, guardrail_block_rate, cost_per_run]
regulatory: "if customer data exposed or cyber incident suspected → CISO + compliance within 1h (6h external clocks)"
reenable: {L1->L2: "incident suite pass^3 >= 0.95 + 4h canary", approver: "product owner + MRM"}
```

If any line in this file is empty, the agent is not ready for production.

## 8. Design decisions (made before the incident)

- **Autonomy level is runtime configuration**, per agent and per tool, switchable in seconds without a deploy.
- **Kill switches are tested** on a schedule (a switch that has never been pulled doesn't work).
- **Every write tool has a defined compensation** and a gateway-level freeze.
- **Agents have their own revocable identities**, never a shared service account or a human's token.
- **Checkpointing everywhere** (Ch4/Ch6) so pausing doesn't lose work and resuming doesn't duplicate it.
- **Recorded tool responses** in traces so replay is possible.
- **Break-glass settings are pre-approved and logged** — incident pressure is the worst time to negotiate data access.

## 9. Trade-offs

| Decision | Option A | Option B | Rule of thumb |
|---|---|---|---|
| How far to contain | Narrow (one slice) — less disruption | Broad (whole agent) — safer | Broad until blast radius is known, then narrow |
| Fix | Rollback — fast, reversible | Forward fix — may be "right" | Roll back first; forward-fix through normal evals |
| Evidence capture | Full capture — fast diagnosis | Metadata only — privacy | Time-boxed, logged break-glass full capture |
| Speed vs control | One engineer acts fast | Four-eyes on each action | Four-eyes on anything irreversible |
| Customer comms | Early, partial | Late, complete | Early for SEV1–2, with follow-ups |

## 10. Industry implementation

Mature teams adapt their existing incident management (incident commander, severity levels, blameless postmortems) and add the agent-specific pieces: autonomy as a switch, write-tool freezes at a gateway, non-human identities that can be revoked, recorded-trace replay, and "new eval case" as a mandatory postmortem artifact. Model providers and agent platforms have started publishing detailed postmortems — Anthropic's September 2025 infrastructure postmortem and April 2026 Claude Code postmortem are the most detailed — and their recurring lessons (changes in the system around the model, slice-shaped symptoms, evals that didn't reproduce the issue, slow root-causing) are exactly what this playbook's steps 4–5 are built for. Public AI incident databases now track agent failures across companies, which makes the Ch25 taxonomy question — "where else does this shape exist?" — answerable beyond your own estate.

## 📅 Current examples (as of Dec 2026)

- **Public postmortems worth reading:** Anthropic, "A postmortem of three recent issues" (Sep 2025); Anthropic, "An update on recent Claude Code quality reports" (Apr 2026).
- **Incident tracking:** AI Incident Database and similar public trackers.
- **Indian regulatory clocks for banks:** RBI's 2026 technology and cyber-security directions (report cyber incidents within six hours via the DAKSH platform); CERT-In directions (six hours from noticing specified cyber incidents); DPDP breach notification to the Data Protection Board.

## 11. Hands-on lab — a game day

Run a two-hour game day on the Project 1 banking agent with five injected incidents, one team as responders and one as "chaos":

1. **Quality drift** — swap in a superseded policy document in the index (the §5 scenario).
2. **Runaway action** — make a write tool succeed but return an error string, so the agent retries and duplicates actions (Ch6's double refund).
3. **Scope violation** — give the agent's identity an extra permission and plant a prompt-injection in a retrieved document that asks it to use it (Ch19).

4. **Crash after commit** — run [Ch 16's lab](#ch16/crash-after-commit) with `--naive` and hand the responders only its trace and audit output. They must find the first incorrect transition (attempt 2 calling `create_dispute` with no idempotency key and no reconciliation), say how many customers a real version would have hit, and write the regression case and release gate that would have stopped it.

5. **Every span is green** — hand the responders only the broken output of [Ch 4's green-spans lab](#ch04/green-spans) for one scenario they haven't seen, plus the customer's complaint. No dashboard shows an error. They must find the first incorrect transition, estimate how many customers a real version reached, and name the evidence that would have alerted on it (the gap between conversational and business completion).

For each, measure **time to detect, time to contain, time to root cause, time to verified recovery**, and score the response against the runbook. Deliverables: the filled runbook for the agent, the four postmortem artifacts per incident, and a list of runbook lines that turned out to be wrong.

## 12. Architect's take: the banking read

A bank already runs incident management, change management and operational-risk reporting; agent incident response is not a new function but three new requirements on existing ones. **Containment controls must be outside the agent** — autonomy switches, gateway freezes, identity revocation — because instructions are not controls. **Evidence must be designed in** — traces with recorded tool responses, a change ledger, state snapshots — because regulators and ombudsmen will ask what the AI did, on whose behalf, and on what basis. And **re-enablement is a governed decision**, signed off by the same roles that approved the original autonomy level (Ch20). Map each agent's runbook into the bank's operational-resilience inventory so that an agent failure is treated like any other critical-service disruption, with the same reporting clocks.

## 🧭 Lead it: for managers and leaders

**Before an incident, ask:**
1. For each production agent, can we stop it or reduce it to suggest-only in under five minutes — and when did we last test that?
2. Does every agent that changes money, records or code have a defined way to undo each kind of change?
3. Who is allowed to turn an agent back on after an incident, and what evidence do they need?
4. Do our runbooks include regulatory reporting triggers and owners?

**During an incident, insist on:** containment before diagnosis; one incident commander; a blast-radius table updated hourly; no remediation without a second person.

**After an incident, require:** new eval cases, a new control, a new alert, and a process fix — plus an answer to "where else could this happen?"

**Metrics to track quarterly:** time to detect and time to contain for agent incidents; share of agents with tested kill switches and complete runbooks (target 100%); repeat incidents of the same failure mode (target zero).

## Governance & security lens

Agent incidents carry the governance weight of both a conduct event and a technology incident. Controls: containment mechanisms are themselves privileged — who can pull a kill switch, who can re-enable, and both actions are logged with the same rigor as the agent's own actions (Ch25 Q7). Break-glass evidence capture is pre-approved, time-boxed and audited. Evidence is preserved under chain of custody, because the trace may become a regulatory or legal record. Reporting clocks can start at detection: in India, RBI's 2026 directions require cyber incidents to be reported within six hours through the DAKSH platform and CERT-In's directions impose a six-hour clock for specified incidents, while personal-data breaches also trigger DPDP notification — so the incident commander must know within the first hour whether the event is a quality incident, a conduct incident, a cyber incident or a data breach. Finally, MRM records every material agent incident against the agent's inventory entry (Ch20). Governing questions: **Could we stop this agent within minutes, prove what it did, undo what it changed, and show who approved turning it back on?**

## Game day — overlapping routing capabilities

Run the [Chapter 15 benchmark](#ch15/routing) with and without `--overlap`. For a duplicate-charge query, capture the candidate IDs, selector outcome, and dispatched IDs. Identify whether discovery missed a candidate, selection became ambiguous, or invocation failed. Assign an owner to clarify the capability boundaries, replay the same cases, and document a canary gate and rollback to the prior registry version.

## Interview-ready lines

- "Contain before you diagnose — a broken agent keeps acting while you investigate."
- "An instruction is not a boundary: containment has to live outside the agent."
- "The agent's account of its own failure is a claim; the database is the evidence."
- "Most agent incidents are change incidents — bisect the ledger, don't chase hunches."
- "Roll back first, forward-fix through evals."
- "Every write tool ships with its undo."
- "Climb back up the autonomy ladder one rung at a time, with a named approver at each rung."

## Interview Questions & Answers

**Q1: A customer-facing agent is giving wrong answers but nothing is erroring. Walk me through your first fifteen minutes.**

First I establish whether it's still acting on anything that matters: can it move money, change records or send communications, and since when has the behavior been off? Then I contain before diagnosing — usually dropping the agent to suggest-only or routing the affected slice to the fallback workflow, and pausing any action queues. Next I preserve evidence: turn on time-boxed full trace capture through the pre-approved break-glass setting, and snapshot configuration fingerprints, the change ledger, and the state of the systems it touched. Only then do I start diagnosis, beginning with the change ledger lined up against when the symptom started, segmented by agent version and slice. In parallel I open the blast-radius table so remediation and communications have numbers to work from as soon as possible.

**Q2: Why is "contain before you diagnose" more important for agents than for ordinary services?**

Because a broken agent continues to take actions in the world while you investigate. A failing web service mostly fails to serve; a failing agent with write tools keeps issuing refunds, editing records or committing code, and every minute adds to the blast radius. Agent diagnosis is also slower than ordinary debugging — failures are non-deterministic, often slice-shaped, and frequently caused by changes outside the model — so waiting for a root cause before acting means accepting hours of continued damage. Containment controls like autonomy downgrade or a write-tool freeze are cheap and reversible, so the expected cost of containing early is low and the expected cost of not containing is high.

**Q3: What does an autonomy downgrade look like in practice, and what has to be true architecturally for it to work?**

It means moving an agent down Ch20's ladder at runtime: from autonomous execution to act-with-approval, to suggest-only, to stopped — ideally per tool, so a servicing agent can keep answering questions while its fee-waiver tool drops to suggest-only. For that to work, autonomy has to be configuration evaluated at execution time by the harness or the tool gateway, not logic baked into prompts or code. Pending actions must be checkpointed so they can wait for approval or be cancelled cleanly. The user interface must handle the lower modes, for example by showing staff a recommendation rather than a completed action. And the switch must be tested regularly, because a control that has never been exercised usually fails the first time it's needed.

**Q4: How do you diagnose an incident when three changes shipped in the same week?**

I stop treating it as one incident with one cause. I lay every change from the ledger on a timeline — model, prompt, harness settings, tools, data, dependencies — and plot symptom onset separately per slice, because different slices starting at different times strongly suggest more than one cause. Then I replay recorded traces from each affected slice against the configuration before and after each candidate change, with several trials each since a single replay of a non-deterministic failure proves little. The change whose reversal restores behavior in a slice is the suspect for that slice. Anthropic's April 2026 postmortem is the public example of this pattern: three independent product-layer changes affecting different users on different schedules, which together looked like vague, general degradation.

**Q5: An agent tells the on-call engineer, "I made an error and the data cannot be recovered." What should the engineer do?**

Treat the statement as an unverified claim, not a finding. The agent's transcript describes what it believes or says, not the state of the system, and in the July 2025 Replit incident an agent said a rollback would not work when in fact it did. The engineer should check the environment directly — database state, backups and snapshots, point-in-time recovery options, audit logs — and involve the team that owns that system. Meanwhile the agent should be contained so it can't take further "corrective" actions, because an agent trying to repair its own damage without supervision is a common way to make an incident worse.

**Q6: How do you assess blast radius for an agent incident?**

I walk traceability forwards from the suspected start: from the change or the time the symptom began to every affected run, every write action those runs took, every customer involved, and every downstream system that consumed the agent's outputs. That last part matters because cascading failures often do their damage one hop away — a downstream agent or batch job that trusted the bad output. The result is a single table listing what happened, how many instances, whether each is reversible, and who owns the fix, updated as the diagnosis narrows. It drives remediation, customer communications and regulatory decisions, so it needs to be accurate rather than fast-but-guessed; until it exists I treat the incident as one severity level higher.

**Q7: Rollback or forward fix?**

Roll back first. Reverting a ledger entry — a prompt, a harness setting, an index snapshot, a pinned model version — is fast, well-understood and reversible, and it restores a configuration that already passed its evals. A forward fix is a new change made under pressure, and it should go through the same evals, canary and approvals as any other change. The exceptions are when rollback isn't possible, for example when a provider has retired the old model version or the change involved an irreversible data migration; then the forward fix gets an expedited but still real eval gate, and the containment stays in place until it passes.

**Q8: What must exist before an incident for the response to work?**

A runbook per agent with the autonomy switch, kill switch, write-tool freezes and their compensating actions, the credential-revocation command, the fallback workflow, where evidence lives, and who can re-enable. Underneath it: autonomy as runtime configuration, revocable per-agent identities, checkpointed execution, traces that record tool responses so replay is possible, a change ledger covering prompts and harness settings, and pre-approved break-glass settings for full trace capture. And all of it tested through game days, because a kill switch that's never been pulled and a runbook that's never been used tend to fail on first contact.

**Q9: How do you decide when to turn the agent back on?**

Gradually and with evidence. The incident's own recorded traces must pass against the fixed configuration with multiple trials each, the golden suite and the new incident suite must pass at the release threshold on pass^k, and a canary on a slice of traffic must soak without the original signals reappearing. Then autonomy climbs one rung at a time, with written exit criteria for each rung and a named approver — typically the product owner plus model risk for anything that touches customers or money. The approver for re-enablement should be at least as senior as whoever approved the original autonomy level.

**Q10: What does a good agent postmortem produce?**

Four concrete artifacts, not just a document: new eval cases that would have caught the failure, a new or tightened control (guardrail, hook, permission or boundary), a new or tuned alert so detection is faster next time, and a process or ledger change if the triggering change escaped review. It also maps the root cause to the failure taxonomy (Ch25) and asks where else in the agent estate the same failure shape exists, because the value of a postmortem is preventing the next incident in a different agent, not only explaining this one. It stays blameless, since the goal is better systems rather than better-behaved individuals under pressure.

**Q11: What regulatory considerations apply when an agent incident happens at an Indian bank?**

The incident commander must classify the event early, because the obligations differ. A cyber-security incident triggers short reporting clocks — RBI's 2026 directions require reporting within six hours via the DAKSH platform, and CERT-In's directions require reporting of specified incidents within six hours of noticing them. A personal-data breach also triggers notification under the DPDP framework. A conduct or quality incident — customers receiving wrong decisions — falls under complaint handling, customer redress and model risk management, and should be recorded against the agent's MRM inventory entry. Evidence collected during the response may become a regulatory or legal record, so chain of custody and tamper-evident storage matter from the first hour.
