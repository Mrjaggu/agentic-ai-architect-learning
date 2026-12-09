# Chapter 5: Agent Harness Engineering

> Put a frontier model into a badly designed agent system and you get a more articulate failure. The harness — not the model — is where reliability lives.

> Last reviewed: Sep 2026 · Ages fastest: vendor case-study details (OpenAI, Anthropic harness posts). The concepts are stable; check named products and figures against current sources.

## 🟢 Start here: the car around the engine

A powerful engine in a car with no brakes, steering or seatbelts is dangerous, not fast. The model is the engine; the **harness** is the rest of the car: what information the model is given (context), which tools it may use and with what permissions, limits on steps, time and cost, retries when something fails, a sandbox so actions can't escape, memory, and logging.

This chapter's central claim — confirmed again and again in real incidents — is that **reliability lives in the harness, not the model**. A better model in a badly built harness simply fails more eloquently. Most production problems are fixed by improving tools, limits and context rather than by switching models.


## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 2, Ch 4.
- **You will be able to:** list the harness components and how they couple; apply bounds, sandboxing, tool policy and cost control; diagnose harness vs model failures.
- **Assessment:** harden a toy agent against the notification-storm failure and show both the loop limit and the rate limit firing.

## 1. The architecture

```mermaid
flowchart TD
    subgraph HARNESS["🛡️ AGENT HARNESS"]
        direction TB
        C1["Context assembly"]
        C2["Tool execution & policies"]
        C3["Memory & state persistence"]
        C4["Retry / timeout / bounds"]
        C5["Sandboxing & permissions"]
        C6["Cost control"]
        C7["Eval & observability hooks"]
    end
    HARNESS --> MODEL(["🧠 MODEL"])
    style MODEL fill:#4f46e5,color:#fff,stroke:none
```

The **harness** is everything around the model that makes an agent reliable. Five components form one interconnected design — **tools, prompts, memory, orchestration, and human-in-the-loop placement**. They are not five features to configure independently; a change to one shifts load onto the others. Better tools (Ch13) mean the model needs less prompt scaffolding to compensate for an awkward interface. Better memory (Ch9) means less context stuffing to re-explain what the system already knows. Get this coupling wrong and you end up "fixing" a tool problem by writing a longer prompt — which is how harnesses accrete into unmaintainable piles of instructions nobody can safely edit.

There's a simpler way to say all seven components at once, useful when you're explaining this to someone who doesn't want the diagram: separate the **brain** (the model — reasoning only), the **hands** (the sandbox and tools that actually touch the world), and the **history** (the append-only record of what happened). None of the three should double as another — the reasoning engine should not also be the filesystem, the permission system, and the audit log. The payoff is resilience along three independent axes: if the sandbox crashes, the history survives and a new run can resume from it; if you swap the model for a newer one next quarter, the tools and policy remain exactly as inspectable as they were; if a task must resume after an interruption, a fresh session reconstructs its state from artifacts and traces instead of a lossy retelling of the conversation. Anthropic's own Claude Managed Agents platform (public beta, April 2026) productizes exactly this split — session, harness, and sandbox as three separately swappable pieces — which is the strongest public evidence that the separation isn't an academic nicety; it's what a lab bets its own managed-agent product on.

## 2. Why the industry needed it — the story behind the shift

2023–24 optimism said capability lives in the model, so wait for the next model release and reliability problems solve themselves. Production taught something different, and it's worth stating precisely because it's counter-intuitive: **two teams handed the identical model, the identical prompt, and the identical task produce measurably different reliability** — one team's agent runs clean for weeks, the other's needs a human to babysit it. The variable isn't the model. It's everything the diagram above lists.

Trace how a harness usually gets built, because the failure mode is almost always the same shape. Team ships a v1 agent as a thin wrapper: system prompt, a few tools, a while-loop. It works in the demo. It works for the first two weeks in production because early traffic is friendly. Then a tool call times out mid-run and the loop hangs for six minutes with no timeout to stop it. A fix goes in — a per-call timeout, bolted on where the hang happened. Two weeks later, a malformed tool argument crashes a downstream service; a validation check goes in, bolted on at that call site. Two weeks after that, someone notices the agent has no record of what it did last Tuesday when a customer disputes an outcome; logging goes in, wherever someone remembered to add a print statement. Nothing here is wrong per fix — every patch is locally reasonable. What's wrong is the *shape*: bounds, validation, and audit logging arrived as one-off patches scattered through the agent's own code, instead of as a harness layer the agent code calls into. Twelve months later this team has no coherent harness — they have an agent wearing a coat of individually-justified patches, none of which generalizes to the next agent they build. By 2026 "harness engineering" is a named discipline precisely because enough teams hit this same accretion pattern that the industry named the alternative: build the layer *first*, as infrastructure, not as a sequence of incident responses. The one-line version: **from clever prompts to reliable infrastructure.**

## 3. A worked example — hardening the dispute-investigation agent

Chapter 2's dispute-investigation agent (customer 4471's ₹4,300 POS dispute) was written as a five-turn reasoning loop with no harness around it — that was deliberate, to show the loop's mechanics in isolation. Rebuild it with a harness and watch what each layer actually buys, one at a time, because "add a harness" is abstract until you see the specific incident each piece prevents.

**No harness (Ch2's version).** The agent calls `fetch_transaction`, then `fetch_profile`, then reasons about policy, then calls `block_card` if it decides the dispute is fraud. Every one of those steps is a bare function call the model's own judgment triggers. Nothing validates the arguments the model constructs. Nothing times out a hung call. Nothing stops the model from calling `block_card` on the wrong customer if it misreads the transaction ID. Nothing records *why* it decided to block versus not block, beyond whatever text happened to land in the transcript.

**Layer 1 — tool policy.** Declare, outside the model's control, which tools this agent may call and under what conditions: `get_card_status` and `fetch_transaction` are `allow` (read-only, low risk); `block_card` is `hitl` — the model may *request* it, but a human must approve before it executes; `transfer_funds` doesn't appear in the policy at all, which means it is not merely "not offered to the model" but structurally impossible for this agent to call, full stop. This is the harness enforcing Ch1's control-flow-ownership question at the level of a single tool, not a whole workflow.

**Layer 2 — argument validation.** Before `block_card` reaches the human approver, the harness checks the arguments the model constructed: is `customer_id` a well-formed ID that matches the customer this run was invoked for? Is the reason code one of the enum values policy allows? A model that hallucinates a plausible-looking but wrong customer ID gets caught here, before a human ever sees the approval request — the human is approving a validated, well-typed action, not free text.

**Layer 3 — bounds.** Max 12 tool calls, 60-second wall clock per run, 60,000 token budget. If `check_policy`'s reasoning spirals (Ch2's "keeps second-guessing itself" failure), the run halts at the bound and surfaces "exceeded iteration bound, escalate to human" instead of quietly consuming budget forever.

**Layer 4 — sandboxing.** None of this agent's tools execute arbitrary code, so the sandbox requirement is thin here — but note it as a design decision, not an oversight: if a future tool ever lets the model run a generated script (e.g., a "compute the refund adjustment" helper), that tool runs in a container with no network access by default, because *any* code-execution tool is a sandboxing decision the moment it's added, not later.

**Layer 5 — persistence.** Every tool call and its result checkpoints into state (Ch4's checkpointer). Kill the process after `fetch_profile` returns and resume rebuilds exactly where it left off, without re-fetching the transaction or re-running any completed step.

**Layer 6 — cost control.** This run costs roughly $0.03 in model calls — trivial per-run, but the harness still enforces a per-user daily cap (Ch2's customer can't trigger 400 dispute investigations in an afternoon) and routes the cheap `fetch_*` reasoning to a smaller model, saving the frontier model's budget for `check_policy`'s genuinely hard interpretation step (Ch18's model-routing-by-step-type pattern, previewed here).

**Layer 7 — hooks.** Every one of the above — the tool call, the validation result, the bound check, the checkpoint, the routing decision — emits a trace event with a timestamp, a run ID, and enough structure to reconstruct exactly what happened for customer 4471's run months later, when a regulator or an internal auditor asks.

Seven layers, and notice none of them touched the model's reasoning. The `check_policy` step is exactly as intelligent as it was in Chapter 2. What changed is everything *around* it — which is the entire thesis of this chapter in miniature.

## 4. A failure story — the notification storm

A retail-banking chatbot team shipped `send_notification` as a tool an agent could call to text a customer when their dispute status changed. No per-user rate limit — the harness policy for that tool was, in effect, `{ grant: allow }` and nothing else. The agent had a subtle bug: an ambiguous state transition caused the `validate` node (in the Ch4 sense) to loop back and re-evaluate a dispute that was, in fact, already resolved — and each re-evaluation triggered a fresh "your dispute status has been updated" notification. Under normal traffic this bug was invisible, because the loop usually terminated in one or two extra passes. Under a batch reprocessing job that re-ran 6,000 stale disputes overnight to backfill a data migration, the loop compounded: some disputes cycled through the notification step dozens of times before a human noticed. By morning, roughly 41,000 SMS messages had gone out — many customers received the same "update" eight or ten times overnight — and the SMS vendor bill for that one incident ran past $9,000, on top of the customer-trust cost of a 2 a.m. text storm and the support-queue spike from confused customers calling in.

The fix was one line in the harness policy: `send_notification: { grant: allow, rate_per_user_day: 3 }` — exactly the line already sitting in this chapter's policy-as-data example below. That's the point of leading with the failure before the fix: a rate limit reads as boilerplate until you've seen what its absence costs, and every seasoned harness has a policy file with lines like this one written in the same blood-and-invoice-numbers way.

## 5. Design decisions

- **Bound the request before Layer 1 even runs.** Before the harness enforces any policy, turn the incoming request into an explicit, typed object: what's the goal, what inputs does it have, what does a valid output look like, what constraints apply, and — critically — what specific, checkable conditions mean *done*. For the dispute-investigation agent this is barely more than Ch4's initial state: goal (resolve the dispute for this transaction), inputs (the transaction record, the customer profile), constraints (no tool outside the policy file), done-when (a decision is recorded, evidence is attached, a human is notified if the outcome is `hitl`). The payoff is narrow but real: a model can drift, rationalize, or quietly redefine what "done" means over a long run (Ch4's `check_policy` loop, for instance) — a written, non-negotiable done-when clause is what a human or an eval harness (Ch17) checks the final output against, instead of trusting the model's own claim that it finished.
- **One harness, many agents.** The harness is platform, agents are tenants. Twenty teams each building their own retries, their own tool policy, their own trace format is how you get twenty half-harnesses — each with slightly different bugs, each audited separately, each a duplicate cost. This is the argument Chapter 21 formalizes as a platform decision, but it starts here: the first time you write a second agent and find yourself copy-pasting the first agent's timeout logic, that's the signal to extract a shared harness.
- **Policy as data, not code.** Tool grants, bounds, and budgets should be configuration a risk team can review line by line without reading a diff of Python. This isn't just a compliance convenience — it changes who *can* catch a mistake. A `rate_per_user_day` typo in a YAML file is visible to anyone who reads YAML; the same mistake buried in application code is visible only to the engineer who wrote it and whoever reviews that specific pull request.
- **Fail closed.** Unknown tool, malformed arguments, exhausted budget, sandbox denial — every one of these stops the run and surfaces the failure. The tempting alternative — "just let it continue and log a warning" — is how the notification storm above kept running for six hours instead of failing after the first anomalous burst.
- **Thin at first, thickened by evidence.** Don't build all seven layers from §3 before the first agent ships. Start with bounds, tool policy, and tracing — the three that are cheap to add early and expensive to retrofit after an incident — and add sandboxing, sophisticated cost routing, and elaborate validation as traces (Ch16) show where the real risk concentrates. The notification storm is exactly the kind of evidence that justifies adding rate limiting; better to have caught it in a red-team review than an invoice.

## 5b. Policy as data, visualized

```yaml
# harness-policy.yaml — reviewable by a risk team, no code reading required
agent: card-services
bounds:   { max_iterations: 12, run_token_budget: 60000, wall_clock_s: 180 }
tools:
  get_card_status:    { grant: allow,  timeout_s: 5,  retries: 2 }
  fetch_transaction:  { grant: allow,  timeout_s: 8,  retries: 2 }
  block_card:         { grant: hitl,   idempotency: required }   # human approves
  send_notification:  { grant: allow,  rate_per_user_day: 3 }    # the line the storm was missing
  transfer_funds:     { grant: deny }                            # absent = impossible
on_violation: fail_closed
```

The model never sees this file — the harness enforces it around every request the model makes. Notice each line answers a question a risk reviewer will actually ask: *what can this agent do, how often, and who signs off.* That's the test for whether a policy file is doing its job — read it out loud to a non-engineer and see if the questions it answers are the questions they'd ask.

## 6. Trade-offs

- **The cost.** Harness rigor costs iteration speed early on. A team under demo pressure that spends the first sprint building bounds, sandboxing, and a full trace schema before shipping anything ships nothing in that sprint — and there's a real version of this critique that's correct: not every prototype needs seven layers on day one.
- **The mature position, made concrete.** From §5: a thin harness from day one, thickened as traces reveal need — but "thin" and "thick" are vague enough to argue about in a design review, so give them levels instead. **Level 0** is a prompt and a model, nothing else — fine for a one-off, low-risk, human-reviewed task with no side effects. **Level 1** adds a context map and a tool policy — the agent knows where to look and what it may touch, but still has no bounds and no persistence. **Level 2** adds structured state, verification, and a bounded loop — this is where §3's Layers 1, 2, 3, and 5 land; the run can resume, and it stops instead of spiraling. **Level 3** adds permission separation, full tracing, and human-approval gates — this is §3's complete seven layers, reserved for anything that can issue a refund, block a card, or message a customer. Move up a level only when the task's blast radius earns the added complexity: a summarization tool with no side effects has no business at Level 3, and `block_card` has no business staying at Level 0.
- **What's not defensible.** Shipping *no* bounds at all because "we'll add it later" — because "later" in practice means "after the incident," and the notification storm's $9,000 lesson was cheap compared to what an unbounded `transfer_funds`-adjacent tool could cost under the same bug.
- **The platform cost.** A shared harness (§5's "one harness, many agents") is a dependency every agent team now has. If the harness team is slow to add a new tool-policy feature, every downstream agent team waits — a real cost, and the same one every internal platform team accepts in exchange for consistency (Chapter 21 covers how to structure that relationship so it doesn't become a bottleneck).

## 7. Industry implementation

The best-known harnesses in production today are coding agents (Claude Code, Codex-style systems, Cursor's agent mode) — study them as *harness* case studies, not as coding tools, because the discipline is identical:

- **Aggressive context management** (Ch8) — deciding what code the model sees this turn out of a codebase far larger than any context window.
- **Sandboxed execution** — generated shell commands run in a contained environment, not the host machine.
- **Permission prompts at dangerous actions** — deleting a file, running an unfamiliar command; the HITL pattern from §3's `block_card`, generalized.
- **Everything traced** — every file read, every command run, every edit, logged.

The awesome-harness-engineering ecosystem on GitHub catalogs the emerging toolchain — trace formats, sandboxing libraries, policy engines — and the pattern worth noticing across all of it: every serious lab in 2026 invests more engineering hours in the harness than in prompt text. AWS Bedrock AgentCore's Runtime and Harness components (Ch7) are the managed-cloud answer to the same problem — buy the bounds/sandbox/trace layer instead of building it, at the cost of less control over its internals.

### A case study worth reading end to end: OpenAI's Codex, building itself

In February 2026, OpenAI's own engineering team (Ryan Lopopolo) published an account of an internal product built almost entirely by their Codex coding agent — not a demo, a production internal tool with real usage. It's one of the few public accounts of harness engineering written by the people who did it, with real numbers attached, and it maps cleanly onto every component in this chapter's own vocabulary. Worth reading closely for that reason.

**The headline numbers.** Zero lines of the product's code were manually written. After five months the codebase reached roughly 1 million lines. Three engineers opened and merged roughly 1,500 pull requests at an average of 3.5 PRs per engineer per day — and throughput *increased*, not decreased, as the team grew to seven engineers, the opposite of the coordination-overhead curve a growing human engineering team usually rides. Individual Codex runs sometimes ran upwards of six hours unattended. The product now has hundreds of internal users, some of them daily power users.

**How their harness maps to this chapter's seven layers:**

- **Context assembly (§1, Ch8).** A short `AGENTS.md` — roughly 100 lines — is injected into every run, but it isn't the knowledge base itself; it's a *map*, with pointers into a structured `docs/` directory (`ARCHITECTURE.md`, `design-docs/`, `exec-plans/`, `PRODUCT_SENSE.md`, `QUALITY_SCORE.md`, `RELIABILITY.md`, `SECURITY.md`) that the agent pulls from as needed. This is Ch8's selection discipline — retrieve only what this step needs — applied at the scale of an entire engineering org's tribal knowledge, externalized into files instead of living in senior engineers' heads.
- **Tool policy, generalized into architecture.** Their rule: "enforce invariants, not implementations." Rather than reviewing every generated file for style, they fix a layering per domain — Types → Config → Repo → Service → Runtime → UI, with a single Providers interface for cross-cutting concerns like auth and telemetry — and enforce it mechanically with custom lints. The detail worth stealing: the lint error messages are written to double as *remediation instructions*, so a failed check doesn't just block the agent, it tells the agent exactly what to do next. That's policy-as-data (§5b) taken one step further — the policy doesn't only gate, it teaches.
- **Eval & observability hooks (Ch16), closed back into the harness.** The agent can drive the Chrome DevTools Protocol directly for DOM snapshots and screenshots, and query a Vector-fed observability stack (Victoria Logs/Metrics/Traces) with LogQL, PromQL, and TraceQL — so a prompt like "make sure no span in these four critical user journeys exceeds two seconds" is something the agent can go verify itself, not just something a human checks on a dashboard afterward. Observability stops being a human-only surface and becomes a tool the agent calls.
- **Bounds and merge gates (§3 Layer 3, §5b), deliberately minimized.** Their PRs are short-lived and merge gates are intentionally thin; a flaky test is usually handled with a re-run rather than a block. Their own stated reasoning: "in a system where agent throughput far exceeds human attention, corrections are cheap, and waiting is expensive" — and they explicitly flag that this would be irresponsible in a low-throughput environment. That caveat is the whole ballgame for what banking should and shouldn't borrow from this case study — see below.
- **Technical-debt cleanup, itself agentized.** They tried having humans manually chase architectural drift and it didn't scale — the same accretion pattern §2 describes, just for tech debt instead of incident patches. The fix: background Codex runs that scan for deviations from encoded "golden principles," update a quality grade, and open small, targeted refactor PRs — most reviewed in under a minute and auto-merged. The garbage-collection loop is a harness component in its own right, not a quarterly human cleanup sprint.
- **Human-judgment encoding (§5's "policy as data," extended to taste).** Review comments, refactor PRs, and user-reported bugs get captured as documentation updates — or, when documentation isn't enough to prevent recurrence, promoted directly into a lint or a code-level check. Their phrase for it: "human taste is captured once, then enforced continuously on every line of code." That is precisely this chapter's fail-closed, policy-as-data argument, generalized past risk controls into code quality and product taste.
- **End-to-end autonomy, with escalation as the explicit exception.** Given a single prompt, their agent validates current codebase state, reproduces a reported bug and records a video of it, implements and validates a fix by driving the running application, records a resolution video, opens the pull request, responds to review feedback, detects and remediates its own build failures, and merges — escalating to a human *only* when judgment is genuinely required. Escalation is the named exception path, not an afterthought; every non-judgment step sits inside the harness's bounds by design — this chapter's §5 "fail closed, escalate at the boundary" pattern taken to its logical end.

**The line worth remembering.** Their own framing of the job, stated almost exactly the way this chapter states it: *"what capability is missing, and how do we make it both legible and enforceable for the agent?"* — and the summary principle underneath everything above: *"Humans steer. Agents execute."* That's harness engineering as a job description, from a team operating at a scale most of us aren't yet at, but building the identical layer this chapter has been arguing for since §1.

**What a bank should and shouldn't borrow from this.** Everything above — invariants over implementations, remediation instructions baked into lint errors, taste captured once and enforced continuously, an agentized garbage-collection loop — transfers directly to a bank's *internal engineering surface*: test suites, internal tooling, CI configuration, dashboards, documentation. Borrow all of it there. What does **not** transfer is the minimal-blocking-gates choice itself, and OpenAI says so in their own writeup: it's the right trade only "in a system where agent throughput far exceeds human attention, corrections are cheap, and waiting is expensive." A reverted PR in an internal tool costs a re-run. A duplicate refund (Ch6 §2) or a wrongly blocked card costs a support call, a trust hit, and potentially a regulatory finding — that correction is not cheap, so the trade doesn't hold. Read correctly, the gate-placement rule this case study actually teaches isn't "fewer gates because autonomy scales" — it's "place gates by reversibility and blast radius, and let evidence tell you where they can safely thin out." Inside a bank, that means OpenAI's exact discipline for the reversible slice of the codebase, and Ch3's HITL placement — unchanged — for anything that touches money, a card, or a customer-facing message.

### A second case study: Anthropic's own harness work

Two more real, dated, verifiable data points worth having on hand, both from Anthropic itself rather than a third party studying it from outside.

**Harness design for long-running application development** (Anthropic Engineering, Prithvi Rajasekaran, March 2026) is a direct study of this chapter's Layer 2 argument — don't let the model grade its own work — run at the scale of multi-hour coding tasks. The team compared a single-agent "solo harness" against a three-agent harness (a planner that expands the spec, a generator that implements in sprints, and a separate evaluator that tests the result via browser automation) on the same task, a retro-game-maker build. The solo harness finished in 20 minutes for $9; the full three-agent harness took 6 hours and cost $200 — and produced a materially more complete, more correct result, because, in their own words, "separating the agent doing the work from the agent judging it proves to be a strong lever." That's Layer 2 generalized one level up: instead of a human validating one tool call's arguments, a *second agent* validates an entire deliverable — the same principle, applied where a human reviewing every intermediate step would be too slow to be practical. Their guiding design rule is worth pinning next to §6's Level 0-3 ladder: *"find the simplest solution possible, and only increase complexity when needed."*

**Claude Managed Agents**, launched in public beta in April 2026, is Anthropic's own answer to the build-vs-buy question §5 and §9 raise for the harness layer itself — a managed session/harness/sandbox split (the same brain/hands/history separation from §1) a team can adopt instead of building from scratch, sitting alongside AWS Bedrock AgentCore (above) and whatever an internal platform team builds in-house. A bank evaluating this decision now has three concrete reference points — roll-your-own (OpenAI's Codex writeup), one hyperscaler's managed offering (AWS Bedrock AgentCore), and the model vendor's own managed offering (Claude Managed Agents) — and the evaluation question is the same one Chapter 4 asked of orchestration frameworks: how much of §3's seven layers does the managed option actually own, and how much do you still have to build around it?

## 8. Hands-on lab

Take your Chapter 2 raw loop (or the dispute-investigation agent from §3) and harden it in three passes, each with a deliberate-break test so you feel what the layer actually catches:

**Pass 1 — bounds and tracing.** Add a per-run token budget, a wall-clock timeout, and JSON trace events for every model and tool call. Break it: force a tool to hang (sleep past the timeout) and confirm the run halts gracefully with a clear "timeout exceeded" trace event, not a silent hang.

**Pass 2 — tool policy and validation.** Move tool grants into a YAML policy file like §5b's, add argument validation before execution, and set one tool to `hitl`. Break it: have the model construct a malformed argument (wrong ID format) for the HITL tool and confirm validation catches it *before* the human approval step — the human should never see an invalid request.

**Pass 3 — rate limiting and cost routing.** Add a per-user rate limit to whichever tool sends an external message or notification, and route the cheap reasoning steps to a smaller/cheaper model while keeping the frontier model on the genuinely hard step. Break it: script 20 rapid-fire calls that should trigger the rate limit and confirm the 21st is rejected with a clear reason, not silently dropped or silently allowed.

Deliverable: a one-page incident report, written as if each break actually happened in production — what would have gone wrong without the guard, using the notification-storm story in §4 as your template for tone and specificity (name a plausible cost, a plausible customer-facing symptom, a plausible time-to-detection).

## 9. Architect's take: the banking read

In a bank the harness is where policy becomes enforcement. "The agent won't do X" is a hope if X is merely discouraged by prompt wording, and a control if X is prevented by the harness — no tool grant exists, no network path exists, the budget cap halts the run. Frame every harness component as a named control — bounds, grants, sandbox, audit trail — and your agent platform inherits the vocabulary your risk and audit functions already speak: a "bound" is a limit control, a "grant" is an access control, a "trace" is an audit log. This framing alone differentiates an architect's presentation from an engineer's demo, and it's the difference between a risk committee asking "how do we know it won't do that" and being handed an answer versus being handed reassurance.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. What limits stop this agent from looping, overspending or acting outside its scope?
2. When quality drops, does the team investigate the harness (tools, context, limits) before blaming or replacing the model?
3. Who owns harness changes, and are they reviewed and tested like code (Ch 16 §5, Ch 17 §11)?

**Investment cue:** spending on harness engineering usually returns more reliability per rupee than upgrading to a more expensive model.

## Governance & security lens

The harness is where policy stops being a request and becomes enforcement: grants, bounds, budgets, and sandbox rules live here as *data a risk team can review* without reading code, and violations fail closed. Governing questions:

- Who approves changes to the policy file?
- Is it version-controlled with the same rigor as code?
- Does every enforcement decision (blocked tool, exhausted budget) land in the audit stream?
- For every blocking gate we've made thin or removed, can we point to the reversibility/blast-radius analysis that justified it — or did it just get thinner because it was slow?

A harness whose policy can be changed by the same engineer who writes the agent, without review, is a control on paper only — separation of duties applies to configuration, not just money. §7's OpenAI case study is a useful stress test for that last question: their "corrections are cheap" reasoning is legible and defensible for internal tooling; a bank that thins a gate on speed grounds alone, without the same explicit reasoning on record, has weakened a control instead of tuning one.

## Interview-ready lines

- "Model quality sets the ceiling; harness quality sets the floor — and production lives on the floor."
- "The model requests, the harness decides and executes. That boundary is where both reliability and security live."
- "Harness policy should be data a risk team can review, not code they must trust."
- "A prompt is a request; the harness is a fact."
- "Harnesses that grow one incident-response patch at a time end up as a coat of fixes with no coherent shape — build the layer before the first incident, not after."
- "A missing rate limit isn't a style nitpick — it's an unbounded loop wearing a different tool. I've seen what that costs by the invoice."
- "OpenAI's own Codex team put the harness engineer's job in one sentence: 'what capability is missing, and how do we make it both legible and enforceable for the agent?' That's the question I ask before every new tool grant."
- "Minimal blocking gates are the right trade only where corrections are cheap — OpenAI says so themselves about their own internal tooling. In banking, a duplicate refund isn't a cheap correction, so the gate stays."
- "Brain, hands, history: the model reasons, the sandbox acts, the trace remembers — and none of the three should double as another."
- "Anthropic's own harness research found what this chapter argues in Layer 2 at ten times the scale: a solo agent finished a task in 20 minutes; a three-agent harness with a separate evaluator took six hours and cost more — and was materially more correct. The accuracy was worth buying."
- "A run that was never bound to a written 'done when' clause wasn't given a task — it was given a vibe, and vibes don't hold up in an incident review."


## Interview Questions & Answers

**Q1: Why does the dispute-investigation agent need seven layers of harness around it instead of just a very good system prompt telling `check_policy` to be careful?**

Because a prompt is a request the model can reinterpret, drift from, or rationalize its way around over a long run, while a harness enforces a fact the model has no vote on. Chapter 5's own example is Ch2's `check_policy` loop second-guessing itself — no amount of prompt wording stops that spiral, but a hard bound (Layer 3: max 12 tool calls, 60-second wall clock) halts it mechanically. The same logic applies to `transfer_funds`: telling the model "never call this" in the prompt is a hope; leaving it out of the tool policy entirely is a control, because the tool is structurally impossible to invoke. Two teams can hand the identical model the identical prompt and get measurably different reliability — the variable is everything the prompt can't enforce, which is exactly what the harness is for.

**Q2: What is tool hallucination in this chapter's terms, and where does the harness actually catch it before it does damage?**

Tool hallucination here means the model constructs a plausible-looking but wrong argument to a real tool — the worked example is `block_card` being called with a `customer_id` that looks well-formed but doesn't match the customer this run was invoked for. Layer 2 (argument validation) catches this before the request ever reaches the human approver: the harness checks the ID against the run's own context and the reason code against an enum, so a malformed request never gets to Layer 1's `hitl` gate as free text. That ordering matters — the human approving the action is reviewing a validated, well-typed request, not doing the model's argument-checking for it under time pressure. Pass 2 of the hands-on lab is built to make this concrete: you deliberately feed the HITL tool a wrong-format ID and confirm validation, not the human, is what rejects it.

**Q3: What if a tool result itself comes back malformed — say `fetch_transaction` returns a response missing a field the rest of the reasoning chain expects? What should the harness do?**

Fail closed, per §5's design principle — the run halts and surfaces the failure rather than letting `check_policy` reason forward on an incomplete or malformed transaction record and produce a confident-sounding but ungrounded decision. This is the same instinct behind the notification-storm fix: the harness's job when something is off-shape or unbounded is to stop the run, not log a warning and keep going, because "just continue and log it" is precisely how that incident ran for hours before anyone noticed. Concretely, that means schema-validating tool results the same way Layer 2 validates the model's outgoing arguments, and treating a malformed result as a bound violation that ends the run with a clear trace event — "malformed tool result, escalate to human" — rather than a hang or a hallucinated recovery.

**Q4: How would you design guardrails so this agent's behavior stays predictable in production?**

Guardrails here are the tool policy plus the bounds, not prompt instructions — `harness-policy.yaml` fixes, outside the model's control, which tools exist (`get_card_status`, `fetch_transaction` as `allow`), which require a human (`block_card` as `hitl`), and which don't exist at all (`transfer_funds` absent from the file entirely). On top of that sit hard numeric bounds — 12 tool calls, 60,000 tokens, 180-second wall clock — so a reasoning spiral or a runaway loop terminates mechanically instead of consuming budget indefinitely. The predictability comes from the fact that a risk reviewer can read this YAML file line by line and know exactly what the agent can and can't do without reading any of the agent's code — that's the test in §5b: read the policy aloud to a non-engineer and see if it answers the questions they'd actually ask.

**Q5: Walk me through how the harness enforces least privilege differently for `get_card_status` versus `block_card` versus `transfer_funds`.**

All three sit on the same tool-policy spectrum but at different grant levels — `get_card_status` is `allow`, because it's read-only and low blast radius, so the agent executes it directly with a timeout and retry budget attached. `block_card` is `grant: hitl`, meaning the model may construct and request the call but a human must approve it before execution, because blocking the wrong customer's card has real, if recoverable, cost. `transfer_funds` doesn't appear in the policy file at all, which is a stronger control than "deny" — it's not merely refused at runtime, it's structurally unreachable, so a model error or an injected instruction can't even attempt it. That three-tier structure — allow, hitl, absent — is entitlement design applied to an agent instead of a human employee, and it's exactly the vocabulary a bank's access-control review already speaks.

**Q6: How does harness design directly drive the cost of running an agent, and what levers does the dispute-investigation example pull to control it?**

Harness design is cost design, because every layer either adds spend (more validation, more tracing) or controls it (routing, caps, bounds) — the chapter's own numbers make this concrete: the dispute-investigation run costs roughly $0.03 in model calls, but without a per-user daily cap a single customer could trigger 400 investigations in an afternoon and multiply that trivial per-run cost into a real bill. Layer 6 routes the cheap `fetch_*` steps to a smaller model and reserves the frontier model's budget for `check_policy`'s genuinely hard interpretation step — Chapter 18's model-routing-by-step-type pattern, previewed here. The Anthropic harness-research case study makes the cost-versus-quality trade explicit at a different scale: a solo agent finished a build in 20 minutes for $9, while a three-agent harness with a separate evaluator took 6 hours and cost $200 but was materially more correct — the lesson being that harness cost isn't overhead to minimize blindly, it's a dial you set based on how much a wrong answer would cost you.

**Q7: What data security implications come from what the harness chooses to log or hand the model as context?**

Everything the harness assembles into context is everything the model can see, reason about, and potentially leak back out in its response or a tool call — so context assembly is a data-minimization decision as much as a reasoning-quality one, deciding what the model needs for this step versus what's simply available. The trace stream (Layer 7) is the mirror problem: it needs to be complete enough to reconstruct customer 4471's decision for a regulator months later, but that means the trace itself is now a store of customer financial data that needs the same access controls, retention rules, and encryption posture as any other system of record — logging everything by default without governing who can read the trace store just relocates the exposure risk instead of closing it. The OpenAI Codex case study's `SECURITY.md`-as-injected-context pattern is worth citing here too: what goes into the model's map of the codebase is itself a reviewed, curated document, not an unfiltered dump of internal docs.

**Q8: Walk through what actually happens after the harness catches `check_policy` exceeding its 12-tool-call bound — what's the downstream sequence?**

The run halts immediately rather than continuing to spin — that's Layer 3 doing its job — and it surfaces a specific, non-generic message: "exceeded iteration bound, escalate to human," not a silent timeout or a truncated answer presented as a finished decision. Layer 7's tracing means that halt itself becomes a trace event with a timestamp, run ID, and enough structure to show exactly which tool calls led up to the bound being hit, so whoever picks up the escalation isn't starting from zero. Because Layer 5's checkpointing persisted every completed step along the way, a human — or a retried run, once the underlying cause is fixed — can resume from the last good checkpoint instead of re-fetching the transaction and profile from scratch, so the failure is expensive in attention, not in redone work. The point of this sequence is that "the agent got stuck" turns into an auditable, resumable event instead of an invisible hang, which is precisely what the pre-harness Ch2 version of this agent had no mechanism for.

**Q9: Where does human-in-the-loop review sit on the harness maturity ladder, and how does the OpenAI Codex case study complicate a simple "keep gates as thin as possible" answer?**

HITL gates are a Level 3 concept on this chapter's ladder — they show up alongside full tracing and permission separation, reserved for anything that can issue a refund, block a card, or message a customer, and a summarization tool with no side effects has no business being gated that heavily. OpenAI's own Codex writeup is the tempting counter-argument: their production agent keeps merge gates deliberately thin and treats a flaky test as a re-run rather than a block, on the explicit reasoning that "agent throughput far exceeds human attention, corrections are cheap, and waiting is expensive." The chapter's answer is that this reasoning is legible and correct for their internal engineering surface, but it doesn't transfer to anything touching money or a customer, because a reverted internal PR costs a re-run while a duplicate refund or a wrongly blocked card costs a support call and a possible regulatory finding — so the real rule isn't "thin gates because autonomy scales," it's "place gates by reversibility and blast radius." Citing that distinction, not just "always use HITL," is what separates an architect-level answer from a generic one.

**Q10: Design the harness policy you'd put around a new `send_sms_alert` tool at a bank, given everything the notification-storm incident in this chapter taught you.**

Start from the incident, not from a blank policy: the storm happened because `send_notification` shipped as `{ grant: allow }` with nothing else, so a state-machine bug that re-triggered an already-resolved dispute had no ceiling on how many times it could fire, and a 6,000-record overnight batch job turned a subtle loop into roughly 41,000 messages and a bill north of $9,000. My policy would set `grant: allow, rate_per_user_day: 3` at minimum, plus an idempotency key derived from the dispute ID and its resolved state so a re-evaluation of an already-closed dispute can't refire the same notification twice. I'd also keep it inside the same 12-call/180-second bound envelope the rest of the agent runs under, so a looping validate node hits the iteration bound long before it hits the rate limit's daily ceiling. Finally I'd make the rate-limit rejection itself a traced event rather than a silent drop, so if the limit does get hit in production, someone sees why instead of a customer simply not getting an update they were expecting.

**Q11: What security risks are specific to an autonomous multi-step agent that a single LLM call doesn't have, and which of this chapter's layers addresses each?**

A single call's blast radius is one response; an autonomous agent's blast radius is whatever its tools can do across an unbounded number of turns, so the specific risks are compounding action (Layer 3's bounds — the notification storm is exactly a compounding-action failure), privilege escalation through a tool the model shouldn't have had (Layer 1's grant/hitl/absent policy), argument injection where a hallucinated or manipulated parameter reaches a real system (Layer 2's validation), and untraceable action where nobody can reconstruct what an agent did after the fact (Layer 7). None of these risks exist for a system that only produces text — they exist specifically because the agent's outputs are executable actions, which is the core reason this chapter treats the harness as a security boundary, not just a reliability one. The brain/hands/history separation in §1 is the structural answer underneath all four: the component that decides is never the same one that has permission to act or the record of what happened.

**Q12: When is it worth paying for a second, separate evaluator agent instead of letting the same agent that did the work also judge whether it's correct?**

Anthropic's own harness research gives the concrete number: a solo harness finished a retro-game-maker build in 20 minutes for $9, while a three-agent harness — planner, generator, and a separate evaluator that tested the result via browser automation — took 6 hours and cost $200 but produced a materially more complete and correct result. The generalizable lesson is Layer 2's "don't let the model grade its own work" argument scaled up one level: instead of a human checking one tool call's arguments, a second agent checks an entire deliverable, which is worth it precisely when the cost of being wrong exceeds the roughly 20x cost premium of running the extra agent. For something like the dispute-investigation agent, where `check_policy`'s output already feeds a `hitl` approval, a human is already the evaluator, so a second agent would be redundant spend — but for a higher-volume, lower-oversight internal tool, a separate evaluator agent is the cheaper insurance policy. Anthropic's own stated design rule — "find the simplest solution possible, and only increase complexity when needed" — is the actual decision procedure, not a fixed answer either way.
