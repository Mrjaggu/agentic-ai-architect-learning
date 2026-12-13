# Chapter 16: Agent Observability & Traceability

> Logs say a job ran. Traces say what the agent actually did. Traceability says why this particular output exists, and who is accountable for it. A bad answer without an error looks like success in the logs — this layer exists to show the truth.

> Last verified: 9 Dec 2026 · Ages fastest: OpenTelemetry GenAI convention names and status, vendor tool names, coding-agent telemetry settings. Concepts in the numbered sections are stable; the "Current examples" box is the part to refresh.

## 🟢 Start here: the flight recorder, the dashboard and the logbook

Picture an aircraft. The cockpit dashboard shows whether the engines are healthy right now — that is **monitoring**. The black-box flight recorder captures every control input and instrument reading, so after something strange happens investigators can replay exactly what the plane did — that is **observability**. And the maintenance logbook records which part was replaced, by which engineer, on which date, signed off by whom — so when a part fails you can trace it back to a change and a person. That is **traceability**.

An AI agent needs all three, and the reason is simple: an agent can fail *without any error*. The server is up, the response came back in two seconds, no exception was thrown — and the answer was still wrong, because the agent called the wrong tool, read an outdated document, or quietly looped. Ordinary monitoring sees a healthy system. Only a record of the agent's *decisions* shows the problem.

Three words to carry through the rest of the chapter:

- **Trace** — the full record of one agent run, from the user's request to the final answer.
- **Span** — one step inside that run: one model call, one tool call, one retrieval.
- **Trajectory** — the ordered list of decisions the agent made. It is what you debug, and it is what evals (Ch17) are built from.

![Monitoring answers "is it healthy?", observability answers "what did it do?", traceability answers "why does this output exist, and who is accountable?"](../assets/diagrams/ch16-three-questions.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 6, Ch 7.
- **You will be able to:** instrument agents with OTel GenAI spans and fingerprints; build traceability with a change ledger; observe agents you didn't build; find slice-shaped regressions.
- **Assessment:** complete the lab's two-minute drill and catch the long-idle-session regression from telemetry alone.
- **📦 Required deliverable — Trace dashboard:** OpenTelemetry-instrumented agent with a dashboard showing traces, cost, latency and quality proxies segmented by version, plus a change-ledger annotation. Feeds Project 3.
- **Build it:** Milestone 4 of the [Enterprise Banking Agent](https://github.com/Mrjaggu/agentic-ai-architect-learning/tree/main/bank-agent) — answer, from the trace alone, which agent decided, which tool version ran, what state it saw and what the provider confirmed.

## 1. Why traditional observability isn't enough

Logs, metrics and APM answer "is the service healthy?" Agents add a failure class those tools cannot see: *the service was healthy and the answer was wrong* — wrong tool, garbage retrieval faithfully summarized, a loop that converged on the wrong goal. You need visibility into the **decision sequence**, not just the request.

Three properties of agents make this harder than ordinary microservices:

1. **Non-determinism.** The same input can take a different path tomorrow. You cannot reproduce a bad run by "just running it again"; you need the recording of the run that actually happened.
2. **The code path is chosen at runtime.** In a normal service the call graph is in the source code. In an agent the model decides which tool to call next, so the call graph only exists in the trace.
3. **Quality is a distribution, not a status code.** "Did it work?" has no 200/500 answer. A 3% drift in tool-selection accuracy is an incident, and nothing in an APM dashboard will show it.

## 2. Why the industry needed it

For two years most teams ran agents with request logs and a cost dashboard. That held until three things happened at once: agents started taking actions (not just answering), runs got long (dozens of steps, sub-agents, hours-long coding sessions), and the system around the model started changing weekly (prompts, tools, models, harness settings). When quality drops in that world, the first question is always "what changed, and which runs did it touch?" — and log lines cannot answer it. The published postmortems of the last two years (§6) all have the same shape: real degradation, contradictory user reports, internal checks that looked fine, and days or weeks spent finding the cause. Observability and traceability are how you shrink that window from weeks to hours.

## 3. The trace model

An agent run is a tree of spans:

```text
TRACE: trace_id=…, user, agent, agent_version, config_fingerprint
└─ invoke_agent  dispute_investigator   (goal, outcome, total tokens / cost / latency)
   ├─ chat               model call #1   (requested model, responded model, tokens in/out, cache-read tokens, finish reason)
   ├─ execute_tool       get_transactions (args*, result size, latency, status)
   ├─ retrieval          policy_index     (query*, top_k, doc ids + versions returned)
   ├─ chat               model call #2 …
   ├─ invoke_agent       exposure_analysis (sub-agent: its own subtree)
   │   ├─ chat …
   │   └─ execute_tool …
   └─ chat               model call #n   (final synthesis)
```

*args masked per data policy. The **trajectory** — the ordered sequence of decisions — is the unit of debugging (and the raw material of Ch17's evals). Seen as a timeline, the same run looks like this:

![A trace waterfall: the agent run is the root bar; model calls, tool calls, retrieval and a sub-agent nest under it on a shared timeline, which makes slow steps, retries and loops visible at a glance.](../assets/diagrams/ch16-trace-waterfall.svg)

Two reading habits make a waterfall useful. First, read **gaps and repeats**, not just long bars: the same tool called four times in a row is a convergence problem even if each call is fast. Second, read **what each model call was given**: the span for model call #2 should tell you which tool results and retrieved documents were in its context (Ch8). "What did the model see?" is the first debugging question, and most teams cannot answer it.

## 3b. Speaking the standard: OpenTelemetry GenAI conventions (status as of Dec 2026)

OpenTelemetry (OTel) is the vendor-neutral way to emit traces, metrics and logs; its **GenAI semantic conventions** name the spans and attributes for model calls and agents so any backend can read them. Use them — but know their real status:

- **Still "Development", not stable.** As of late 2026 every `gen_ai.*` span, metric and attribute is at Development stability, and in June 2026 (v1.42.0) the GenAI conventions moved out of the main semantic-conventions repo into their own repository. Names can still change.
- **Operation names you will see:** `chat` (one inference call), `invoke_agent` / `create_agent` (an agent run / agent setup), `invoke_workflow`, `execute_tool`, `retrieval`, `embeddings`, and memory operations (`create_memory`, `search_memory`, `upsert_memory`).
- **Attributes worth knowing:** `gen_ai.provider.name`, `gen_ai.request.model` *and* `gen_ai.response.model` (they can differ — exactly the silent model-alias drift from Ch24's failure story), `gen_ai.usage.input_tokens` / `output_tokens` plus cache-read and reasoning-token variants, `gen_ai.conversation.id`, `gen_ai.agent.name` / `id` / `version`, `gen_ai.tool.name` / `gen_ai.tool.call.id`.
- **Prompts and responses are not span attributes.** Content goes into a separate event and capture is opt-in per instrumentation library, precisely because content often contains personal data. That default suits a bank.

The architect's rules that follow: **pin the instrumentation library version and record which convention version it emits; keep attribute names in one place in your code; and use an OTel Collector `transform` step to map older or vendor-specific names onto `gen_ai.*`** so a convention rename becomes a config change, not a re-instrumentation project.

## 4. What to capture, beyond the obvious

- **Config fingerprints** — hash of system prompt, tool schema versions, model ID *as requested and as served*, harness build, feature flags. Without them you cannot attribute a regression to the change that caused it.
- **Context composition** (Ch8's sections and budgets) — which sections, how many tokens each, which document versions.
- **Tool error rates by tool and by error class** — distinguishes broken integrations from model misuse.
- **Convergence metrics** — turns per run, repeated-action detection (the Ch7 model that listed a directory forty times shows up here first).
- **Cache behavior** — cache-read tokens as a share of input tokens, per session. A sudden drop means either a cost leak or a harness bug that is discarding context it should keep (§6).
- **Long-session events** — context compaction/summarization, memory writes, sub-agent spawns. Long coding and research sessions fail differently from short chats.
- **Cost attribution** — per run, per user, per agent, per *step type*; the ratio "tokens spent on retries and wandering vs productive path" is your harness-quality KPI.
- **Outcome signal** — explicit (thumbs, task completion) or proxy (user rephrased, escalated to human, reverted the agent's change). Traces without outcomes can't become evals.

## 4b. Instrumentation, visualized

```python
from opentelemetry import trace
tracer = trace.get_tracer("bank.agents", "2.3.0")         # pin + version your instrumentation

FP = fingerprint(SYSTEM_PROMPT, TOOL_SCHEMAS_V, HARNESS_BUILD, FLAGS)  # attribution key

def run_job(job_id, goal, user):
    with tracer.start_as_current_span("invoke_agent dispute_investigator") as root:
        root.set_attributes({"gen_ai.operation.name": "invoke_agent",
                             "gen_ai.agent.name": "dispute_investigator",
                             "gen_ai.agent.version": AGENT_VERSION,
                             "app.config_fingerprint": FP, "app.job_id": job_id})
        while not done:
            with tracer.start_as_current_span(f"chat {MODEL_ID}") as s:
                reply = llm(ctx, tools=tools)
                s.set_attributes({"gen_ai.request.model": MODEL_ID,
                                  "gen_ai.response.model": reply.model,     # catches alias drift
                                  "gen_ai.usage.input_tokens": reply.usage.input,
                                  "gen_ai.usage.output_tokens": reply.usage.output,
                                  "app.context.sections": ctx.section_token_counts()})
            for call in reply.tool_calls:
                with tracer.start_as_current_span(f"execute_tool {call.name}") as t:
                    t.set_attributes({"gen_ai.tool.name": call.name,
                                      "app.tool.args_masked": mask_pii(call.args)})
                    result = execute(call)                       # status + result size recorded
        root.set_attribute("app.outcome", outcome)
    provider.force_flush()                                       # background worker: flush or lose it
```

Every attribute answers a future question: what did it see, what did it choose, what did it cost, and which version of the system made the choice?

## 5. Traceability: why does this output exist, and who is accountable?

Observability answers "what happened in this run?" Traceability answers a regulator's or an incident commander's question: **"Why did the system produce *this* output, and which change, data and approval made that possible?"** It is a chain you must be able to walk in both directions:

![The traceability chain: an output links back to the decision, the context the model saw, the sources and tool results, the exact configuration version, the change that introduced that configuration, and the human who approved the change.](../assets/diagrams/ch16-traceability-chain.svg)

Walking it **backwards** explains one bad output ("this fee waiver came from policy doc v7 retrieved at 10:42, reasoned over by config `fp:9c1e`, introduced by change CHG-2291, approved by the model-risk reviewer"). Walking it **forwards** answers the blast-radius question during an incident ("change CHG-2291 shipped at 14:00 — show me every run and every customer it touched"). Four building blocks make the chain real:

1. **A change ledger.** Every change to the system around the model — prompt, tool schema, model version or alias target, harness setting (reasoning effort, context policy, caching), retrieval index rebuild, feature flag — is a versioned event with an ID, an author, an approver and a timestamp, and the config fingerprint it produces. If a change can alter outputs, it goes in the ledger, including changes made "only for latency" or "only for UI". The ledger is what Ch29's diagnosis step bisects.

   ```yaml
   change_id: CHG-2291
   kind: harness_setting            # prompt | tool_schema | model | harness_setting | index | flag
   diff: {reasoning_effort: high -> medium}
   reason: "reduce p95 latency in UI"
   scope: {agents: [dispute_investigator], traffic: "100%"}
   produces_fingerprint: fp:9c1e
   author: platform-team   approver: model-risk   shipped_at: 2026-11-04T14:00+05:30
   rollback: "set reasoning_effort=high (no data migration)"
   ```

2. **Decision records for consequential actions.** For anything above read-only on Ch20's autonomy ladder, persist a compact record: output, the evidence it cited (document IDs *and versions*, tool-call IDs), the fingerprint, the human approver if any. It is the audit trail and the replay seed in one.
3. **Replayability.** Record tool responses and retrieved documents alongside the trace, so a past run can be re-executed against the old and the new configuration with the world held constant. Without recorded tool responses, "replay" just re-runs against today's data and proves nothing.
4. **Tamper evidence.** Traces that serve as audit records go to append-only storage, with a hash chain or object-lock so you can show a record was not edited after the fact (Governance lens below).

For **coding agents**, traceability extends into the codebase: commits and pull requests that an agent authored should say so (co-author trailers, a link to the session that produced them), pass the same branch protection and review rules as human changes, and carry the session's trace ID — so a production defect can be walked back to the agent session, the prompt that drove it, and the reviewer who approved the merge (Ch31).

## 5b. Design the workflow and its evidence together

Traceability fails most often for a reason no dashboard can fix: the workflow was designed first and the evidence bolted on later. Design them together. For **every agent, tool and handoff**, answer three questions before you write a prompt or pick a framework:

1. **What can go wrong here?** (a timeout, a wrong candidate, a crash after a write, a repeated call, a stale read)
2. **What does the workflow do next?** (retry, ask, pause, reconcile, escalate, stop)
3. **What evidence proves what happened?** (a span, an action record, an audit entry, an external receipt)

**The running case.** A customer writes: *"Raise a dispute for this card charge and tell me when my loan EMI is due."* Two branches with very different failure behaviour come out of one request. The **EMI lookup** is read-only — if it fails, run it again. **Raising a dispute** changes state at another system, may need the customer's confirmation, and must happen exactly once — if it fails, you first have to find out whether it already happened.

| Design decision | What you specify |
|---|---|
| **Correlate the workflow** | One durable `workflow_id` for the whole request. Propagate trace context through agent calls, tool gateways and queue messages. Use parent–child spans for work done directly on behalf of a caller, and **span links** where causality crosses a deliberate trace boundary or has several sources — a resumed run, a batch consumer, an approval that arrives the next day. In OpenTelemetry a link records a causal relationship *without* making the two spans one trace, which is exactly what a resume after a crash needs. |
| **Explain the routing decision** | Record the registry version, the shortlisted capability IDs, the selected agent (or "clarify" or "unsupported") and a short reason code. That is what lets a reviewer tell "the right agent was never shortlisted" from "the selector picked the wrong candidate" — Ch 15's discovery-versus-selection distinction, made visible ([the routing lab](#ch15/routing)). |
| **Separate an action from its attempts** | One `action_id` for the logical request ("dispute charge chg-55120"), and a separate span for every attempt to carry it out. Each attempt records the tool version, the policy decision, the outcome, the timing and the provider's receipt or record reference when there is one. |
| **Resume safely** | Persist the **intent** (action ID, idempotency key, approval) *before* calling the tool. If the call times out or the worker dies, mark the action **unknown** — not failed — and reconcile against the provider before any retry. Use the provider's idempotency support where it exists. If the outcome cannot be established safely, route the case to a person rather than guess. |
| **Keep audit evidence separate from debug traces** | Authorization, human approval and confirmed business outcomes go into a durable audit record, correlated with the trace by `workflow_id` and `action_id`. Traces are sampled and expire; the audit record is not and does not. Store redacted metadata and controlled references for sensitive payloads, so a reviewer can establish who approved the action and which version executed it even when the debug trace was sampled out. |

**Three more pieces of evidence that green spans won't give you.** A run can succeed at every span and still mislead the customer ([Ch 4's green-spans lab](#ch04/green-spans)), so record:

- **The contract version requested and executed** on every tool call. A silent fallback to an older version is invisible unless both are on the span (Ch 13 §3c).
- **The context composition of each model call** — which items were included, summarized or dropped, by ID and hash rather than full text. Then "the answer changed after compaction" can be traced to lost state, different retrieval or a model change without logging the customer's full prompt.
- **The action state and its authoritative evidence** — `accepted` with a request ID is not `confirmed` with a dispute ID. Business completion is measured from these states, not from the conversation: the gap between "the agent said it was done" and "the provider confirmed it" is a metric worth alerting on.

If support only has the provider's dispute ID and the request's trace was sampled out, the audit record must still let them walk backwards — receipt → action → approval → workflow → agent and tool version — which is why those IDs live in the audit record, not only in spans.

**Why a checkpoint alone can't prove a write happened.** A workflow engine checkpoints *its own* state. The provider commits *its* state. Between the two there is always a window: the dispute API commits, then the worker dies before the checkpoint records the result. The restarted workflow sees "dispute not done" and, if it simply retries, raises a second dispute. Both runs look normal in isolation; only the customer sees two. The fix is not a faster checkpoint — it's making the action itself durable and checkable: intent first, a stable idempotency key, and reconciliation before retry.

**A completed worksheet for the running case.** Ch 42 has the blank [workflow design worksheet](#ch42/workflow-design-worksheet); this is what a finished one looks like for the two tool nodes.

| | `loan_emi_lookup` | `create_dispute` |
|---|---|---|
| **Contract** | In: customer ID. Out: due date and amount | In: charge ID, reason, idempotency key. Out: the provider's dispute ID |
| **Source of truth** | Loans system, read at call time | Card system for the charge and its posting state, read at dispatch; disputes provider for the outcome |
| **State transition** | `emi: pending → done` | `action: intended → attempting → confirmed`, or `attempting → unknown → confirmed` (or `→ review`) |
| **Permission** | Read-only, loans scope, on behalf of the customer | Write, disputes scope, only after the customer confirms; a non-production identity can never reach production data |
| **Deadline** | 2 s | 10 s |
| **Retry behaviour** | Up to two retries with backoff — safe, because it only reads | Never blind. On a timeout or crash: mark unknown, look up by idempotency key, and retry only if the provider confirms nothing exists |
| **Completion evidence** | The loans system's response | A confirmed dispute ID from the provider — an `accepted` request ID is not completion (Ch 4 §3b) |
| **Observable evidence** | A `tool.loan_emi_lookup` span with tool version and outcome | Audit: approval, intent, outcome, receipt. Trace: one span per attempt, a `reconcile` span on resume, and a link from the resumed trace to the first |
| **Failure test** | The loans API returns 503 twice, then succeeds; the dispute branch is unaffected | Kill the worker after the provider commits and before the result is saved; resume; exactly one dispute exists ([§12b lab](#ch16/crash-after-commit)) |

## 5c. Prove what happened across two attempts

Run the [Chapter 4 exercise](#ch04) with the pending reference `chg-55121`. Substitute the printed workflow ID for `WORKFLOW_ID` below. Keep the first response to compare with the resumed result.

```bash
python -m bankagent run "Please dispute chg-55121 and tell me when my EMI is due" --trace
python -m bankagent resume WORKFLOW_ID
python -m bankagent trace WORKFLOW_ID
python -m bankagent audit --verify
```

| Question | Evidence to locate | Expected finding before posting |
|---|---|---|
| Who proposed the work? | agent.route with router version and intents | Both EMI and dispute intents |
| Who allowed the change? | policy.operation and workflow.transition | The command permits a write. The posting check holds it. |
| Did resume repeat the loan read? | Count tool.get_emi across the linked runs | Exactly one loan read |
| Did the provider receive a submission? | Count tool.create_dispute and inspect provider_dispute in the isolated test | Zero dispatches and zero provider records |
| Why is the case open? | charge.recheck and workflow.unchanged | The provider still reports a pending charge. |

**Evidence gap.** A missing span could mean sampling or export failure. Use the provider count in `test_resume_preserves_independent_lookup` as an independent check. The audit command verifies the local hash chain. It cannot establish the external business outcome on its own. For a production design, specify how a reviewer can join the customer confirmation, action ID and provider receipt after debug traces expire.

## 6. A failure story — six weeks of "it feels worse"

This one is real and public. Between March and April 2026, users of Anthropic's Claude Code reported that quality had dropped — but the reports were inconsistent: some users saw it, others didn't, and symptoms varied by time and feature. Anthropic's postmortem (23 April 2026) traced it to **three separate product-layer changes, none of them to the model or the API**:

- **4 March** — the default reasoning effort was lowered from high to medium to reduce latency that made the UI look frozen. Reverted 7 April.
- **26 March** — a change meant to clear old reasoning history *once*, after a session had sat idle for over an hour, instead cleared it on *every* turn for the rest of that session. The agent seemed forgetful and repetitive, and cache misses burned usage faster. Fixed 10 April.
- **16 April** — a system-prompt instruction to reduce verbosity, combined with other prompt changes, hurt coding quality. Reverted 20 April.

Why was it so hard to see? Each change hit a different slice of traffic on a different schedule, so the sum looked like vague, inconsistent decline. Internal usage and evals did not reproduce the problems at first. The caching bug only appeared in stale (long-idle) sessions, two unrelated experiments masked it in most sessions, and it passed code review, unit and end-to-end tests and dogfooding. Finding its root cause took more than a week.

Notice what this chapter's techniques would have been looking at. A **change ledger** with harness settings and prompt lines as first-class changes puts all three on one timeline. **Segmenting quality and cost metrics by client build and by session age** isolates "long-idle sessions on build X" — exactly where the caching bug lived. **Cache-read share of input tokens per session** would drop sharply in affected sessions. And **user-signal telemetry** ("you already did that", repeated tool calls, reverts) is the quality signal that leads evals, not lags them. An earlier Anthropic postmortem (September 2025, three infrastructure bugs) adds the uncomfortable trade-off: strict privacy practices made investigating user reports harder — which is why §8's "mask by default, gated audited unmasking" design matters. Nothing here is a criticism of one company; it is the shape every agent operator will meet, published in unusual detail. Anthropic's own follow-ups — per-model eval suites on every system-prompt change, soak periods and gradual rollout for changes that may trade off intelligence, and staff using the exact public build — are Ch17 and Ch29 practices.

## 7. Observing agents you didn't build

A bank will run agents it did not write: coding agents (Claude Code, Codex, Copilot) on developer machines and in CI, vendor agents inside SaaS products, agents behind partner APIs. You cannot add spans to their code, so observability moves to three places you *do* control:

1. **Native telemetry export.** Major coding agents now emit OpenTelemetry themselves — tokens, per-turn latency, tool calls, API requests and approval decisions. Your job is configuration: point them at **your** collector (not straight at a SaaS dashboard), enable traces where supported, and keep prompt-content capture off unless policy allows it.
2. **Identity and org context as resource attributes.** Stamp every signal with user, team, cost centre and environment at the source or at a gateway, so dashboards can answer "which team's agents are spending, failing or being denied?" without joining HR data later.
3. **A gateway and hooks as control points.** A model gateway (Ch21) sees every model call regardless of client; agent **hooks** (pre/post tool-use callbacks most coding agents now offer) let you log, and block, specific actions — e.g., any command touching a production hostname. Hooks are your governance telemetry: they describe policy decisions, while the agent's own telemetry describes its internals.

```bash
# Example: route a coding agent's native telemetry to the bank's own collector (Claude Code)
export CLAUDE_CODE_ENABLE_TELEMETRY=1
export OTEL_METRICS_EXPORTER=otlp OTEL_LOGS_EXPORTER=otlp
export OTEL_EXPORTER_OTLP_ENDPOINT=https://otel-collector.internal.bank:4318
export OTEL_RESOURCE_ATTRIBUTES="team.id=payments,cost_center=CC-4417,env=dev"
# traces for interactions, model requests and tool calls are a beta opt-in in current versions
```

Push these through **managed settings**, not developer goodwill — a telemetry setting each engineer can switch off is not a control (Ch31).

## 8. From traces to operations

Wire the layers in dependency order (Ch7's lesson: alarm patterns must match what logs actually emit):

![The telemetry pipeline: instrumented agents and vendor agents send OTel signals to a collector that redacts, samples and enriches; it fans out to an LLM trace store, the existing APM, and an append-only audit store; each audience reads the view it needs.](../assets/diagrams/ch16-pipeline.svg)

1. Structured logs with job_id/trace_id — cross-container correlation.
2. Metrics + alarms on rates: error rate, p95 latency, cost per run, queue depth, *convergence-failure* rate, cache-read share, and quality proxies (rephrase rate, revert rate, escalation rate). Include budget alarms — agent stacks spend quietly.
3. **Segment everything** by agent version, config fingerprint, model as served, client build and cohort. A fleet-wide average hides a broken slice; most real agent regressions are slice-shaped.
4. **Annotate dashboards with the change ledger**, so every graph shows when prompts, models and settings changed.
5. Traces for the "why" behind every alarm; decision records for the "who and on what basis".
6. Dashboards per audience: SRE (health), product (outcomes, cost), risk (policy events, HITL rates — Ch20), engineering leadership (coding-agent adoption, cost and denials).

7. **Compute SLIs from the same pipeline**: availability and latency from spans; task success, correct tool execution, grounded-answer rate and incorrect-action rate from sampled, graded traces and from outcome events (reversals, complaints) joined back to the trace ID. Ch 18 §5c defines the SLOs and error budgets these feed — an agent can be up, fast and wrong, so correctness needs its own indicators.

And the meta-rule: **verify observability with a real job** — an unverified trace pipeline is worse than none because you'll trust it (Ch7).

## 9. Design decisions

- **One pipeline, many views.** A single OTel collector tier fans out to an LLM-aware trace store, existing APM, and an append-only audit store. Building separate pipelines for "debugging" and "audit" guarantees they disagree on the day it matters.
- **Redact at the source or collector, never at the dashboard.** Masking in the UI means raw PII is already stored. Content capture is opt-in by data class.
- **Asymmetric sampling.** Sample successes; keep every failure, every HITL-touched run, every run on a canary or newly changed config, and every run that touched money.
- **Fingerprint everything that can change outputs**, including settings owned by "non-AI" teams (UI latency tuning, caching, feature flags) — the §6 story was three such changes.
- **Self-host the trace store for regulated data** (data residency, RBI localization — Ch24), or use a vendor only behind redaction.
- **Treat traceability as a product requirement**, not an engineering nicety: decision records and the change ledger have owners, retention rules and access controls like any record system.

## 10. Trade-offs

| Choice | Buys you | Costs you |
|---|---|---|
| Full prompt/response capture | Fast debugging; easy eval mining | Privacy exposure; storage; legal discovery surface |
| Metadata-only capture | Low risk, cheap | Slow investigations (§6's privacy-vs-debuggability tension) |
| Head sampling (decide at start) | Simple, cheap | Drops the rare failing runs you most need |
| Tail sampling (decide after outcome) | Keeps failures and outliers | Collector must buffer whole traces; more infra |
| Synchronous export | Nothing lost on crash | Adds latency to the agent loop |
| Batched async export | No user-facing latency | Must flush explicitly in workers (Ch7) or lose traces |
| Vendor SaaS backend | Fast to adopt, rich UI | Residency, lock-in, cost at volume |
| Self-hosted backend | Residency, control | You run it, upgrade it, secure it |

Full prompt/response capture is invaluable for debugging and radioactive for privacy — decide retention and masking per data class, not globally (in banking: mask by default, unmasked access gated and audited).

## 11. Industry implementation

The stack has consolidated: OTel GenAI conventions as the wire format (pinned, because they are still moving); LangSmith, Langfuse (self-hostable — relevant for data residency) and Arize Phoenix as LLM-native backends; traditional APM vendors ingesting `gen_ai.*` spans alongside service traces rather than being replaced. Cloud and APM vendors now ship ready-made dashboards for coding-agent telemetry, which tells you where enterprise demand moved in 2026: from "observe the agent we built" to "observe every agent our people use". The differentiator among mature teams is not tooling but *discipline*: fingerprinting configs, keeping a change ledger, segmenting by slice, capturing outcomes, and closing the loop into evals.

## 📅 Current examples (as of Dec 2026)

- **Wire format:** OpenTelemetry GenAI semantic conventions (Development status; separate `semantic-conventions-genai` repo since v1.42.0, June 2026).
- **LLM-native trace stores:** Langfuse (open source, self-hostable), LangSmith, Arize Phoenix, Braintrust.
- **APM with GenAI support:** Datadog (ingests OTel GenAI conventions v1.37+), Dynatrace, Grafana/Tempo, New Relic.
- **Coding-agent dashboards:** AWS CloudWatch Coding Agent Insights (Claude Code, Codex, Copilot), Dynatrace AI coding-agent monitoring; open-source hook-based exporters for several agent CLIs.
- **Native agent telemetry:** Claude Code / Claude Agent SDK (metrics and logs; traces in beta), OpenAI Codex CLI, GitHub Copilot.

Refresh this box quarterly; the concepts above do not depend on any of these names.

## 12. Hands-on lab (Portfolio Project 3 core)

**Stage 1 — Instrument.** Instrument the banking agent end-to-end with OTel: `invoke_agent`, `chat`, `execute_tool` and `retrieval` spans, config fingerprints, requested vs served model, cache-read tokens, convergence metrics, a self-hosted Langfuse backend behind an OTel collector that redacts PII.

**Stage 2 — The two-minute drill.** Build the "why did job X fail?" workflow: alarm → trace → offending span → context composition in under two minutes. Inject three faults (broken tool, poisoned retrieval, non-converging prompt) and show each is *diagnosable from telemetry alone*, no code reading.

**Stage 3 — Traceability.** Add the change ledger (a YAML file per change, CI writes the fingerprint) and decision records for any action above read-only. Demonstrate both directions: from one bad output back to the approving change, and from one change forward to every affected run.

**Stage 4 — The slice-shaped regression (deliberate break).** Recreate §6's hardest pattern: ship a harness change that only misbehaves in sessions idle for more than an hour (e.g., drop prior tool results from context after idle). Show that the fleet-wide quality and cost graphs barely move, then show the same metrics **segmented by session age and build** exposing it clearly. Write the alert that would have paged.

**Stage 5 — An agent you didn't build.** Route a coding agent's native telemetry to the same collector with team and cost-centre attributes; build one dashboard showing spend, tool denials and approval rates by team.

## 12b. Hands-on lab: crash after commit

**What you'll do:** run the dispute-and-EMI workflow from §5b, kill the worker at the worst possible moment — after the dispute API commits, before the workflow saves the result — resume on a second worker, and prove from the evidence what happened. **What you'll produce:** the trace, the action record and the audit record for three designs, and a one-page note on which design you'd ship and why. About 45 minutes; Python 3's standard library only. The worker is a real process that really dies.

### Run it

From the repository root ([download the lab](labs/dispute-workflow.py)):

```bash
python3 labs/dispute-workflow.py              # safe design
python3 labs/dispute-workflow.py --naive      # blind retry
python3 labs/dispute-workflow.py --no-lookup  # no provider lookup
```

### Expected output

The default run passes the acceptance test. The output is deterministic — every ID is fixed — so yours should match line for line (long attribute lists are shortened here with `...`):

```console
TRACE
  trace-1.s1  workflow.run                 {"attempt": 1, "workflow_id": "wf-7f3a"}
    trace-1.s2  agent.route                  {"reason_code": "two_independent_intents", ...}
    trace-1.s3  tool.loan_emi_lookup         {"outcome": "ok", "tool_version": "loans-api@3.2"}
    trace-1.s4  tool.create_dispute          {"action_id": "act-wf-7f3a-dispute", "attempt": 1, ...}
  trace-2.s1  workflow.run                  link->trace-1.s1 {"attempt": 2, "workflow_id": "wf-7f3a"}
    trace-2.s2  branch.emi.skip              {"reason": "already_completed"}
    trace-2.s3  action.dispute.reconcile     {"action_id": "act-wf-7f3a-dispute", ...}
    trace-2.s4  action.dispute.reconciled    {"receipt": "dsp-9001", "write_retried": false}
ACTION RECORD
  act-wf-7f3a-dispute  state=confirmed  receipt=dsp-9001  idempotency_key=wf-7f3a:dispute:chg-55120
AUDIT
  approval                     {"approved_by": "customer (in-app confirmation)", "scope": "dispute chg-55120"}
  intent_recorded              {"idempotency_key": "wf-7f3a:dispute:chg-55120"}
  outcome_unknown              {"previous_state": "attempting", "resumed_attempt": 2}
  confirmed_by_reconciliation  {"receipt": "dsp-9001"}
ACCEPTANCE TEST
  PASS  disputes at the provider for chg-55120 == 1        (found 1)
  PASS  EMI branch completed once, in attempt 1            (state=done attempt=1)
  PASS  dispute action resolved (confirmed or in review)   (state=confirmed)
```

With `--naive`, the acceptance test fails and the script exits with an error, as a CI gate would:

```console
  FAIL  disputes at the provider for chg-55120 == 1        (found 2)
```

With `--no-lookup`, there is still one dispute, but the action ends in `state=review` with a `routed_to_review` audit entry: the workflow cannot prove the outcome, so a person decides.

**What to notice.**

- **Trace 2 is a new trace with a link back to trace 1** — the resume is a lifecycle boundary, so it starts a new trace instead of pretending to continue the dead one, and the link keeps the causal chain.
- **The EMI branch ran once**, in attempt 1, and was skipped on resume: read-only work and the write have independent state.
- **The first attempt has no result span.** In the naive run that silence is all you get, and a second `tool.create_dispute` follows. In the safe run, the action record says `attempting`, so the resumed worker knows the outcome is unknown and reconciles instead of retrying.
- **The audit record tells the story without the trace**: approval, intent, unknown outcome, confirmation by reconciliation. If the trace had been sampled out, an auditor could still establish who approved the dispute and that exactly one exists.

**Deliverable.** Run all three modes and fill in a before-and-after table: disputes created, final action state, evidence available to an auditor. Then change the provider to ignore idempotency keys (`honour_idempotency=False` in the safe path) and explain why reconciliation by key no longer protects you and what you'd need from the provider instead. Finish with the release gate you'd add to CI for any tool that writes.

## 13. Architect's take: the banking read

Observability is where three bank obligations converge: **operations** (SLOs for agent services like any other), **audit** (the trace *is* the record of what the AI did on whose behalf — retention per record-keeping rules), and **model risk** (Ch20's monitoring requirements need exactly these signals: drift in convergence, tool errors, outcome rates). Traceability adds a fourth: **change management** — a bank already requires every production change to be approved and reversible; the change ledger simply refuses to exempt prompts, model aliases and harness settings from that rule. Design one telemetry pipeline that serves all four, with access controls per audience — build it once, defend it four times. And extend it to the agents the bank *buys*: a developer's coding agent touching core-banking code is in scope for the same questions.

## 🧭 Lead it: for managers and leaders

**What to ask your team:**
1. If a customer disputes an AI-assisted decision from last month, how long does it take to show exactly what the agent saw, did and why — minutes, days, or never?
2. Is every prompt, model, tool and setting change recorded and approved like a code change? Who approved the last one?
3. Can we see quality and cost **per agent version and per team**, not just as one average?
4. Which agents do our people use that we did not build (coding agents, SaaS agents), and do we receive their telemetry?
5. Who can read raw customer prompts in our traces, and is every such read logged?

**Five numbers worth a monthly look:** cost per successful task; convergence-failure rate; escalation/revert rate (a quality proxy); time from alert to root cause; share of production changes with a ledger entry (target: 100%).

**Cost and staffing reality:** telemetry storage is usually small next to model spend — the expensive failure is *not* having it during an incident. Budget one platform team to own the pipeline for all agents rather than each product team building its own.

**Decision checklist before approving an agent for production:** traces flowing and verified with a real job · change ledger in place · PII masking on by default · dashboards per audience · on-call runbook links alerts to traces (Ch29).

## Governance & security lens

Telemetry is double-edged: the trace is the audit record regulators expect *and* a concentrated store of customer data. Controls: PII masking by default with gated, audited unmasked access; retention per record-keeping rules (traces of financial decisions keep longer than debug logs); access tiered by audience (SRE sees health, risk sees policy events, few see raw prompts); and integrity — an audit trail that engineers can edit isn't one, so audit-grade traces and decision records go to append-only, hash-chained or object-locked storage. The change ledger is itself a control: a change that bypasses it is a policy breach, not a shortcut. For vendor and coding agents, telemetry endpoints and content-capture settings are enforced centrally, never left to each user. Governing questions: **who can read raw traces, how long do we keep them, can we prove a trace wasn't altered — and can we name the approved change behind any output?** Observability that fails these questions turns your best control into your largest leak.

## Interview-ready lines

- "Agents add a failure class APM can't see: healthy service, wrong answer."
- "The trajectory is the unit of debugging; the trace is the audit record; the change ledger is the explanation."
- "No config fingerprints, no regression attribution."
- "Sample successes, keep every failure — agents break in the tail."
- "Most agent regressions are slice-shaped; a fleet-wide average is where they hide."
- "If a setting can change outputs, it's a model change — whoever owns it."
- "Requested model and served model are two different attributes for a reason."

## Interview Questions & Answers

**Q1: Why can't you just observe an AI agent the way you observe a normal microservice with your existing APM stack?**

Traditional APM answers "is the service healthy?" — uptime, latency, error rate. Agents introduce a failure mode APM is structurally blind to: the service returns 200, latency is fine, no exception is thrown, and the answer is still wrong — the wrong tool was called, retrieval returned garbage that got faithfully summarized, or the agent looped and converged on the wrong goal. None of that trips a traditional alarm because nothing "failed" in the infrastructure sense. You need visibility into the decision sequence itself — what the model saw, what it chose, and why — not just the request/response envelope, which is why agent traces model the run as a tree of spans (LLM calls, tool calls, sub-agents) rather than a single log line.

**Q2: What's the difference between a trace and a span in an agent observability pipeline, and what should a well-instrumented banking agent actually capture at each level?**

A trace is the whole job — one job_id tied to a user, an agent, and a version — and a span is one decision inside it: an llm_call, a tool_call, or a sub_agent invocation, each nested under an outer agent_run span. The agent_run span carries the goal, outcome, and total tokens/cost/latency; each llm_call span carries the model ID, a prompt fingerprint, and tokens in/out; each tool_call span carries the tool name, masked arguments, result size, latency, and status; and a sub_agent span (say, an exposure-analysis specialist) carries its own full subtree so its internal reasoning is inspectable on its own. The ordered sequence across all of these — the trajectory — is the actual unit you debug, and it's also the raw material that feeds evals later, so span granularity isn't a nice-to-have, it's what makes both debugging and eval-building possible.

**Q3: A customer complains about a bad outcome, but when you go to pull the trace for that job, it's missing. What do you do?**

First fall back to structured logs keyed by job_id/trace_id — that layer sits below tracing in the dependency stack and should survive even when the richer trace didn't. Then check whether the run was actually flushed: if tracing ran in a background worker, an unflushed buffer means a finished job's trace simply never got sent, which is a known failure mode, not a mystery. Next, check the sampling policy — if outcome capture classified this run as a "success" (no error, no escalation) it may have been sampled at a lower rate, which exposes a real gap: a run can look like a success in cheap signals while still being a bad answer to the customer, so it gets under-sampled precisely when you need it most. The fix isn't just retrying harder on this one job — it's alarming on trace-completeness itself, and treating "outcome disputed but full trace unavailable" as its own alert category going forward.

**Q4: Your convergence-failure rate alarm fires. Walk me through what happens after that, downstream.**

You go alarm → trace → offending span → context composition, which is the exact workflow the observability pipeline needs to support in under a couple of minutes, not hours. Inside the trace you're looking for a repeated-action pattern — the same signature as an agent listing a directory forty times — and you cross-check the prompt fingerprint against the last known-good version to see whether a recent system-prompt, tool-schema, or model change is the actual cause, since without that fingerprint you can't attribute a regression to anything. Once you've found the offending span, the fix is usually a stop condition, a tool description change, or a budget cap, but the loop doesn't close until that trajectory is fed back as a labeled failing case into evals so the same regression can't silently reappear next release. If the run touched a live customer decision, it also routes into HITL review and the audit retention path, because a convergence failure on a real account isn't just an engineering bug, it's a record.

**Q5: What are the cost trade-offs of full tracing and prompt/response capture, and how do you keep costs under control without losing your ability to debug?**

Full capture is invaluable for debugging and expensive at volume — storing every prompt and response for every run adds real storage cost, and synchronous tracing adds latency on the request path if you don't batch and flush asynchronously. The lever that actually works is asymmetric sampling: sample successes, but keep every failure and every HITL-touched run in full, because agents break in the tail and that's exactly the data a uniform sampling rate would throw away. On top of that, tiering retention — hot, uncompressed traces for recent runs and summarized or compressed payloads for older ones, bounded by record-keeping minimums rather than engineering convenience — controls storage cost without breaking the audit obligation. The real cost KPI, though, isn't storage spend at all — it's the ratio of tokens spent on retries and wandering versus the productive path, because a harness that wanders is burning far more money in inference than any tracing pipeline ever will.

**Q6: Trace stores end up holding full prompts and tool arguments, which in a bank means customer PII and financial data. What's the security exposure, and how do you mitigate it?**

A trace store is a concentrated pool of exactly the data a bank is most obligated to protect — account numbers, transaction details, and customer context can all show up inside system prompts, tool arguments, and model outputs, sitting in one place that's queryable across every agent and every customer. The mitigation starts at capture time, not after the fact: mask PII by default in the instrumentation itself, with unmasked access gated behind explicit approval and logged when it's used, so "who saw raw customer data and why" is always answerable. Retention has to follow the data's actual sensitivity class rather than one blanket policy — a trace behind a financial decision keeps longer than a debug-only trace — and the store needs integrity guarantees, because an audit trail that engineers can quietly edit isn't an audit trail. Self-hosting the backend (a Langfuse-class deployment rather than a SaaS default) also matters here, since it keeps that concentrated customer data inside the bank's own data-residency boundary instead of a third party's.

**Q7: Beyond after-the-fact debugging, how does observability function as a guardrail — a live safety control rather than a forensic tool?**

The same span-level signals that make postmortems possible also arm real-time circuit breakers. Convergence-failure rate and repeated-action detection catch a degenerate loop while it's happening, not after a customer already saw the bad output; tool-error-rate-by-class alarms catch a broken integration before its garbage results get faithfully summarized into a wrong answer; and budget alarms cap runaway spend on a job that's wandering rather than letting it burn silently, which agent stacks are prone to do. Observability also gates rollout decisions directly — you can canary a new prompt or model version and watch its convergence and outcome metrics before widening exposure, turning telemetry into a pre-release control rather than a post-incident one. So the guardrail value isn't a separate system bolted on top of tracing — it's the same instrumentation, read on a shorter time horizon.

**Q8: Who should actually be allowed to read raw trace data at a bank, and how do you design that access control?**

Access needs to be tiered by audience rather than granted uniformly: SRE sees health signals, product sees outcomes and cost, risk and compliance see policy events and HITL rates, and only a small, explicitly audited group ever sees raw, unmasked prompts and responses — least privilege applied to telemetry the same way it's applied to production data, because in this case it effectively is production data. That access should be role-based with time-boxed elevation rather than standing permissions, and every unmasked read should itself be logged, since the trace store aggregates data across every customer and every agent in one place, making it a higher-value target than any single transactional system it's watching. It's also worth distinguishing narrow, ticket-linked access — "let me see job_id X to debug this complaint" — from bulk export, which should be the exception that requires its own sign-off, not a routine capability anyone with dashboard access has by default.

**Q9: How do you set up alerting, on-call, and dashboards for an agent in production so that when something fires, people actually trust it?**

Wire the layers in dependency order: structured logs with job_id/trace_id for cross-container correlation first, then metrics and alarms on rates — error rate, p95 latency, cost per run, queue depth, and specifically convergence-failure rate, plus budget alarms, since agent stacks spend quietly in ways a traditional service doesn't — then traces to explain the "why" behind any alarm, then dashboards split per audience so SRE, product, and risk each see what's relevant to them instead of one undifferentiated view. The step teams skip is verifying the pipeline against a real job before trusting it — an alarm pattern that doesn't actually match what your logs emit, or a trace pipeline nobody has fired end-to-end, is worse than having none at all, because you'll trust it right up until the moment it matters. The operational bar worth holding on-call to is going from alarm to the offending span to what the model actually saw in under two minutes — if that takes longer, the dashboards are decoration, not tooling.

**Q10: Design the observability setup for a banking agent that runs credit exposure analysis through a sub-agent — what do you instrument, and why?**

Start with an outer agent_run span carrying the overall goal, outcome, and rolled-up cost/latency, then llm_call spans underneath each carrying a prompt fingerprint — a hash of the system prompt, tool schema version, and model ID — so any regression in exposure calculations can be attributed to the exact config change that caused it. Wrap each data pull, such as get_transactions, in a tool_call span with masked arguments and explicit status so a bad answer can be traced back to broken retrieval rather than model misuse, and give the exposure-analysis sub-agent its own full span subtree so its internal reasoning is inspectable independently of the parent job, including its own convergence metrics to catch a specialist looping on its own. Emit all of this via OTel GenAI conventions into a self-hosted backend for data residency, mask PII by default with gated and audited unmasked access, and apply sampling asymmetrically — sample successful exposure runs, but keep every failure and every human-reviewed run in full, because a credit decision is exactly the kind of record that has to survive intact for audit, not just for debugging.

**Q11: Walk me through how you'd debug a production agent failure end to end, from the moment an alert fires to identifying root cause.**

The alarm — say, a convergence-failure spike or a cost-per-run budget breach — gives you the job_id, which you use to pull the trace_id from structured logs and open the span tree in the trace backend. From there you check the prompt fingerprint against the last known-good version to rule a recent config or model change in or out, then look at context composition to answer "what did the model actually see," because that's usually the first real debugging question and most teams can't answer it without this step. You then isolate the offending span and classify it into one of a small number of fault families — a broken tool integration, poisoned retrieval that got faithfully summarized, or a genuinely non-converging prompt causing a loop — each of which has a distinct fix and a distinct owner. The bar this course holds that workflow to is doing it in under two minutes with no code reading, which is a deliberately concrete test of whether the telemetry is actually diagnostic or just decorative.

**Q12: What is the difference between observability and traceability for an agent platform, and why would a bank need both?**

Observability answers "what happened inside this run?" — the spans, the tool calls, what the model saw, what it cost. Traceability answers "why does this output exist, and who is accountable for it?" — it links an output back through the decision, the context and sources, the exact configuration version, the change that introduced that configuration, and the human who approved the change, and it works forwards too, from one change to every run and customer it affected. A bank needs both because the questions come from different people: an SRE debugging a convergence spike needs observability, while a model-risk reviewer, an internal auditor or a regulator asking "how did this fee waiver get approved?" needs traceability. The practical building blocks of traceability are a change ledger covering prompts, models, tool schemas and harness settings, decision records for consequential actions, recorded tool responses for replay, and tamper-evident storage — none of which a standard tracing tool gives you by default.

**Q13: Your bank's developers start using a vendor coding agent. You can't instrument its code. How do you observe and govern it?**

Move the control points to what you own. First, enable the agent's native OpenTelemetry export and point it at the bank's own collector — not straight to a SaaS dashboard — with content capture off unless policy allows it. Second, stamp identity and organizational context (user, team, cost centre, environment) as resource attributes so every metric can be sliced by who used the agent and where. Third, use a model gateway and the agent's hooks as enforcement and logging points: the gateway sees every model call, and pre-tool-use hooks can log and block specific actions such as commands touching production hosts. Finally, enforce all of these through centrally managed settings rather than per-developer configuration, because a control each engineer can switch off is not a control. The resulting dashboard answers spend, approval and denial rates, and tool usage per team — and feeds the same incident runbooks as the bank's own agents.

**Q14: Quality complaints are rising but every dashboard looks normal and your evals pass. What do you do?**

Assume the regression is slice-shaped and the averages are hiding it. Pull the change ledger and lay every prompt, model, tool and harness-setting change of the last few weeks on one timeline — including changes made for latency or UI reasons, which teams often don't think of as model changes. Then segment quality proxies (rephrase, revert and escalation rates), cost and cache-read share by agent version, client build, model as served, session length and session age, and look for the slice that diverges. Read real transcripts from complaining users in that slice rather than trusting aggregate eval scores, because evals built before the change may not cover the condition that triggers it. Anthropic's April 2026 Claude Code postmortem is the public example: three overlapping product-layer changes hit different slices on different schedules, internal evals didn't reproduce them at first, and one bug only appeared in long-idle sessions — exactly the kind of failure that segmentation and a change ledger are built to surface.
