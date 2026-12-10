# Chapter 36: The Enterprise Agent Platform & Control Plane

> One agent is a project. Five hundred agents across twenty business units is an estate — and without a platform it becomes sprawl: duplicated agents, unknown owners, scattered credentials, ungoverned spend. The platform is how the tenth agent becomes cheap and safe, and the five-hundredth becomes manageable.

> Last verified: 9 Dec 2026 · Ages fastest: managed-platform product features (AgentCore, Google Agent Platform and peers). The control-plane / data-plane architecture is stable.

## 🟢 Start here: an airport, not a fleet of private jets

Imagine every airline building its own runway, control tower, security checks and fuel depot. That's what happens when every team builds agents on its own: each one solves identity, tool access, logging, model access and safety differently, and nobody can see the whole picture.

An **agent platform** is the airport: shared runways (the runtime agents run on), one control tower (the **control plane** that knows every agent, its owner, version and permissions), shared security gates (**gateways** for models, tools and agent-to-agent calls, with policy checks), and shared services (memory, evaluation, observability, billing). Teams still build their own agents — their own airlines — but on common infrastructure with common rules.

Two terms to hold onto:

- **Control plane** — registers, configures and governs agents: registry, policies, identities, versions, budgets. Changes slowly.
- **Data plane** — where agent runs actually happen: runtime, gateways handling live calls, memory, tools. Must keep working even if the control plane is down.

![The enterprise agent platform: a control plane (registry, policy, identity, lifecycle, budgets) configures a data plane (agent runtime cells, agent gateway, model gateway, tool/MCP gateway, memory, evaluation and observability services), serving many business-unit teams through a self-service developer experience.](../assets/diagrams/ch36-platform.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 14 (MCP gateway), Ch 19 (identity), Ch 21 (reference architecture), Ch 26 (distributed systems).
- **You will be able to:** design a control plane and data plane for an agent estate; choose isolation and tenancy models; design registries, gateways and lifecycle management; avoid single points of failure; define the platform's developer experience; plan migration of legacy ML, vendor exit and decommissioning.
- **Assessment:** answer the §7 design question for your organization's business units, including a failure analysis of each central component.
- **📦 Required deliverable — Architecture diagram and ADR:** control-plane / data-plane diagram for two cells, a failure analysis per central component, and ADRs for identity, gateways and isolation. Feeds Project 4.

## 1. Why the industry needed it

By late 2026 the problem in large enterprises had shifted from *building* agents to *operating many of them*. A Harris Poll survey of 685 CIOs for Dataiku (September 2026) found that 83% lacked standardized agent lifecycle management, and two-thirds estimated more than fifty agents running in production. The cloud providers responded by unbundling the platform into separate services: AWS's AgentCore lists Runtime, Memory, Gateway, Browser, Code Interpreter, Identity, Observability, Evaluations and Policy as modular services; Google Cloud's architecture guidance separates the agent runtime from the model runtime and names Agent Gateway, Agent Identity and Agent Registry as security and governance components. The pattern is clear: **agent infrastructure is becoming a set of platform capabilities, and enterprises need an internal platform that composes them under their own policies.**

## 2. The capabilities, one by one

| Capability | What it does | Key design points |
|---|---|---|
| **Agent registry** | Catalogue of every agent: owner, purpose, version, autonomy level, tools, data classes, status | Source of truth for governance (Ch 39) and discovery; agents not in the registry can't get credentials |
| **Agent gateway** | Entry point for calls *to* agents (from apps, users, other agents via A2A) | AuthN/AuthZ, routing to versions, rate limits, tenant isolation, audit |
| **Model gateway** | Single path to every model, self-hosted or managed | Routing and fallback (Ch 24), quotas, cost attribution (Ch 38), PII redaction, pinned versions |
| **Tool / MCP gateway** | Single path from agents to enterprise systems (Ch 14) | Per-agent tool grants, argument validation, policy evaluation outside the model, audit |
| **Agent runtime** | Where agent code executes | Isolation per agent/tenant, sandboxing for code and browsers, checkpointing (Ch 4/6), autoscaling |
| **Identity & secrets** | Non-human identities and credential brokering (Ch 19) | Short-lived, scoped tokens; on-behalf-of delegation; agents never see long-lived secrets |
| **Policy engine** | Central rules evaluated at gateways | Policy as code (e.g., Cedar/OPA-style), versioned and tested; deterministic, outside the LLM |
| **Memory services** | Session state and governed long-term memory (Ch 9) | Tenant isolation, retention, deletion on request |
| **Evaluation service** | Suites, judges, online sampling (Ch 17, 33) | Release gates wired into deployment |
| **Observability** | Traces, metrics, change ledger (Ch 16) | One pipeline, per-audience views |
| **Lifecycle & deployment** | Versioning, canaries, shadow mode, rollback, retirement | Every agent version immutable and addressable |
| **Usage & billing** | Metering per agent, team, business unit | Chargeback and budgets (Ch 38) |
| **Developer experience** | Templates, SDKs, golden paths, self-service onboarding | The secure path must be the easy path |

## 3. Control plane vs data plane

The most important platform design principle: **the data plane must keep serving if the control plane fails.** Gateways and runtimes cache the configuration they need — routes, policies, tool grants, credentials' issuance rules — and continue with the last known good configuration (static stability). Control-plane outages then delay *changes* (new agents, policy edits) but don't stop *running* agents. The reverse also matters: data-plane load should never be able to overload the control plane — no synchronous registry lookup on every agent call.

## 4. Avoiding a single point of failure

Centralizing gateways creates the obvious objection: *one gateway down = every agent down*. Answers:

- **Cell-based architecture**: deploy the data plane as independent cells (per region, per business-unit group, per criticality tier), each with its own gateways, runtime and dependencies. A failure or bad deploy affects one cell.
- **Stateless, horizontally scaled gateways** behind load balancers, across availability zones.
- **Static stability**: cached policies and routes (§3).
- **Staged rollouts of platform changes** cell by cell, with automated rollback — platform changes are the highest-blast-radius changes in the estate.
- **Fail-closed for writes, degrade for reads**: if the policy engine can't evaluate, deny actions that change data but allow cached read-only flows where policy permits.
- **Bulkheads per tenant**: quotas so one runaway agent can't exhaust shared model or tool capacity.

## 5. Multi-tenancy and isolation

| Model | Isolation | Cost | Use for |
|---|---|---|---|
| **Shared runtime, logical tenancy** | Tenant IDs, per-tenant quotas and policies | Lowest | Internal, low-risk agents |
| **Namespace / pool per business unit** | Separate compute pools and secrets scopes | Medium | Most business-unit agents |
| **Dedicated cell or account** | Separate network, keys, data stores | Highest | Regulated data, high-risk autonomy, external-facing agents |

Isolation must cover **every shared resource**: model prefix caches (Ch 32), memory stores, vector indexes, logs and traces, and queues. A shared vector index without permission-aware filtering is the classic cross-tenant leak.

## 6. Lifecycle: from idea to retirement

`proposed → registered → developing → evaluated → shadow → canary → production → (deprecated) → retired`

- Each transition has an owner and evidence: registration needs an owner, purpose and risk tier; *evaluated* needs passing suites; *production* needs sign-off proportionate to the risk tier (Ch 39).
- Versions are immutable; the gateway routes traffic by version for canaries and instant rollback.
- **Shadow mode** — the agent runs on real inputs without acting, compared against the current process — is the standard step before autonomy for high-risk agents.
- **Retirement** revokes identities, removes tool grants, archives traces per retention rules and updates the registry. Unretired agents with live credentials are a security risk.

## 7. A worked example — 500 agents, 20 business units

*"You have 500 AI agents across 20 business units. Design a centralized enterprise agent platform without a single point of failure."*

1. **Inventory first**: discover existing agents (gateway logs, cloud accounts, code repositories, expense reports for API keys) and register them with owners. Agents that can't be attributed get a deadline, then lose credentials.
2. **Control plane**: registry, policy-as-code repository, identity issuance, lifecycle workflows, budgets — deployed redundantly, but not in any agent's request path.
3. **Data plane in cells**: e.g., four cells — retail customer-facing, corporate banking, internal operations, high-risk/regulated — each in two availability zones with their own agent, model and tool gateways, runtime pools and memory stores. Business units map to cells by risk and data class, not by organization chart.
4. **Shared services with bulkheads**: model gateway pools per cell; quotas per agent and per business unit; prefix caches and indexes isolated per tenant.
5. **Golden paths**: an SDK and templates that give a new agent registration, identity, tracing, eval hooks and policy integration by default. Teams that use the golden path get approved faster — that's the incentive.
6. **Rollouts**: platform changes go cell by cell with automated canaries; agent changes go version by version with evals and canaries.
7. **Failure analysis** for each central component: control plane down (data plane continues on cached config); policy engine slow (cached decisions, fail-closed on writes); model provider down (gateway fails over per routing table, Ch 24); one cell down (other cells unaffected; customer-facing cell has a warm standby region).

## 7b. AI platform migration: legacy ML, vendor exit and decommissioning

Platforms aren't built on empty ground. A bank adopting an agent platform already has classical ML models in production, early GenAI pilots on whatever stack each team chose, and vendor contracts. And the platform itself will need to change providers some day. Migration is a design concern from day one.

### Migrating legacy ML onto the platform

Classical models (credit, fraud, propensity) usually live in older serving stacks with their own monitoring and validation. Don't rebuild them to fit the agent platform; **wrap and register** them:

1. **Inventory** every model: owner, risk tier, serving stack, consumers, validation status, retraining process.
2. **Register** them in the platform's registry (Ch 24 §7b) with lineage to their existing artifacts, so the platform knows they exist and who owns them.
3. **Expose** the ones agents need as governed tools behind the tool gateway — the model stays where it is; access goes through policy and tracing.
4. **Move serving** onto the platform only when there's a reason (cost, operational burden, end-of-life infrastructure), one model at a time, with **shadow scoring** — run old and new serving side by side and compare outputs — before cutover.
5. **Revalidate** where model risk rules require it: a change of serving stack can count as a model change.

### Coexistence: strangler, not big bang

Pilots built on other stacks keep running while the platform matures. Use the **strangler pattern**: put the platform's gateway in front of existing agents first (identity, policy, tracing, cost attribution) without rewriting them, then migrate agents one at a time when they need a major change anyway. A coexistence period needs explicit rules: which controls are mandatory for unmigrated agents, and a deadline after which an unmigrated agent loses production access.

### Vendor exit and model portability

Design for exit before you need it — regulators expect it for material outsourcing, and providers change pricing, terms and model availability.

| Layer | Portability practice |
|---|---|
| **Models** | Model gateway with a provider-neutral API (Ch 24); at least two qualified models per critical task with eval evidence; prompts and evals versioned so a switch is a tested change |
| **Tools** | MCP and plain APIs rather than vendor-specific tool formats; tool contracts owned by you |
| **Agent logic** | Orchestration you can run elsewhere (open frameworks, or a managed runtime that hosts standard frameworks) |
| **Data** | Traces in OpenTelemetry format to your own collector; memory, indexes and eval datasets in stores you control and can export |
| **Identity and policy** | Your IdP and policy-as-code, mapped to the vendor — not defined only inside it |
| **Contracts** | Data return and deletion terms, notice periods, model-deprecation notice, residency commitments |

Write an **exit plan** per critical dependency: what you'd switch to, how long it would take, what would degrade meanwhile — and rehearse the cheapest part of it (e.g., run the eval suite against the alternative model every quarter).

### Decommissioning

Retiring an agent, a model or a platform component is a lifecycle stage, not an afterthought (Ch 39):

- Drain traffic, then **revoke identities and credentials** — orphaned agent identities are an access risk (Ch 19).
- **Archive what regulation requires** — decision records, traces, model versions, eval evidence — for the retention period, in a form you can still read later.
- **Delete what you must** — memory, caches and indexes holding personal data, per retention and DPDP obligations.
- Update the registry, AI bill of materials (Ch 37 §5b) and dependency maps so nothing still points at the retired component.

### Worked answer — leaving a managed agent platform

*"Your bank built 40 agents on a cloud provider's managed agent platform. A regulatory concern means you must be able to move them within 12 months. How?"* First, assess lock-in per layer using the table above: which agents depend on vendor-specific memory, tools, policy or orchestration features. Second, put your own gateway, identity mapping and OpenTelemetry export in front now, so observability and control are already portable. Third, rebuild the evaluation suite as the migration's acceptance test: an agent has migrated when it passes the same evals at the same SLOs (Ch 18 §5c) on the new runtime. Fourth, migrate by risk and dependency — simple, low-risk agents first to prove the path, critical ones with shadow running. Fifth, keep the old platform running in parallel until each agent's cutover criteria are met, then decommission properly. The architect's point to make: exit cost was decided by the design choices made at the start, which is why portability belongs in the original architecture review.

## 8. A failure story — the gateway config that stopped every agent

A bank centralized all agent-to-tool traffic through a single global MCP gateway cluster — well engineered, multi-zone, autoscaled. A routine policy update containing a malformed rule was pushed to all gateway nodes at once. Every policy evaluation failed, the gateway failed closed (correctly), and **every agent in the bank** — customer service, operations, internal assistants — lost tool access for 47 minutes. The gateway's availability had been excellent; its *change* blast radius was the whole estate. Fixes: policy changes tested in CI against recorded traffic, rolled out cell by cell with automatic rollback on error-rate increase, last-known-good policy caching, and separation of the customer-facing cell from internal ones. The lesson: **centralize governance, decentralize blast radius.**

## 9. Design decisions

- Separate control plane and data plane; design the data plane for static stability.
- Deploy the data plane in cells by risk and data class; roll out platform changes cell by cell.
- Every agent registered, owned and identity-bound; unregistered agents get no credentials.
- Policy as code at gateways, outside the model; fail closed for writes.
- Isolate every shared resource per tenant, including caches and indexes.
- Make the secure golden path the fastest path to production.

## 10. Trade-offs

| Choice | Gain | Cost |
|---|---|---|
| Central platform | Consistency, visibility, reuse | Platform team becomes a bottleneck if self-service is weak |
| More cells | Smaller blast radius | More operational overhead, duplicated capacity |
| Managed cloud agent platform | Fast to adopt, provider-run | Lock-in, residency constraints, less control |
| Build on open components | Control, portability | Engineering and operations cost |
| Strict golden path | Safety, speed for standard cases | Friction for unusual agents — provide an exception process |

## 11. Industry implementation

Cloud providers now sell the platform as composable services — runtime, gateway, identity, memory, policy, evaluations, observability — and enterprises typically combine them with their own registry, policy repository and FinOps tooling. Interoperability standards (MCP for tools, A2A for agent-to-agent calls, under the Linux Foundation's Agentic AI Foundation) let one platform host agents built with different frameworks. The organizational pattern that works mirrors platform engineering for microservices: a central platform team owning golden paths and shared services, with product teams owning their agents end to end.

## 📅 Current examples (as of Dec 2026)

- **Managed agent platforms:** Amazon Bedrock AgentCore (Runtime, Memory, Gateway, Identity, Policy, Evaluations, Observability, Browser, Code Interpreter); Google Cloud agent runtime with Agent Gateway, Agent Identity and Agent Registry; Microsoft Foundry agent services.
- **Gateways and policy:** API gateways with MCP support, LLM gateways (open-source and commercial), Cedar- and OPA-style policy engines.
- **Registries and interoperability:** A2A Agent Cards, MCP registries, internal service catalogues (e.g., Backstage-based).

## 12. Hands-on lab

1. Build a minimal control plane: a registry (owner, version, autonomy level, tools, data classes) and a policy repository with tests.
2. Put a tool gateway in front of two mock services that evaluates per-agent policies from the registry and caches them; kill the registry and confirm agents keep working on cached config.
3. Split into two cells; push a broken policy to one cell and verify the other is unaffected and rollback triggers automatically.
4. Write a "golden path" template that gives a new agent registration, identity, tracing and an eval gate in one command.

## 13. Architect's take: the banking read

For a bank, the platform is where regulation becomes engineering: the registry is the AI inventory model-risk management requires (Ch 20, Ch 39); gateways are where policy, data-residency and access control are enforced; identity is where accountability lives; cells are how operational-resilience expectations are met for critical services. Design the cells around risk tiers and data classes, treat platform changes as the highest-risk changes in the estate, and make the platform's golden path the only practical way to put an agent in front of customers.

## 🧭 Lead it: for managers and leaders

**Questions to ask:**
1. How many agents do we run, who owns each one, and how did we find out?
2. If our central gateway or platform failed, which business services would stop?
3. How long does it take a team to put a new agent into production on the platform — and how many teams are going around it?
4. Who funds the platform, and how are costs charged back?

**Decision cue:** fund the platform as shared infrastructure with a product owner and a roadmap; measure it by adoption, time-to-production and incidents avoided, not by agents built.

## Governance & security lens

The platform concentrates both control and risk. Controls: registry as the authoritative inventory; no credentials without registration and an accountable owner; policy as code with review, testing and staged rollout; per-tenant isolation of all shared resources; privileged access to the control plane tightly limited and audited; platform changes under the strictest change management; resilience testing of cells and fail-over. Governing question: **can we enumerate every agent, its owner, permissions and data access — and show that no single change or failure can take down every agent at once?**

## Scalable agent routing

Use versioned capability records for discovery and apply caller eligibility before ranking. Recheck policy and capability status at dispatch. See the [50-agent lab](#ch15/routing).

## Interview-ready lines

- "Centralize governance, decentralize blast radius."
- "The data plane must keep serving when the control plane is down."
- "No registration, no identity, no credentials."
- "Isolate every shared resource — including caches and vector indexes."
- "Make the secure golden path the fastest path to production."

## Interview Questions & Answers

**Q1 [Architect]: Design a centralized platform for 500 agents across 20 business units without a single point of failure.**

Start with an inventory so every agent has an owner. Separate a control plane — registry, policy-as-code, identity issuance, lifecycle, budgets — from a data plane of agent, model and tool gateways, runtimes and memory. Deploy the data plane as independent cells by risk tier and data class, each multi-zone with its own gateways and dependencies, and design for static stability so cells keep running on cached configuration if the control plane fails. Roll out platform changes cell by cell with automated rollback, isolate tenants with quotas and per-tenant caches and indexes, and provide golden-path templates so teams adopt it willingly. Then walk the failure of each central component and show its blast radius is one cell or none.

**Q2 [Senior]: What's the difference between a control plane and a data plane for agents?**

The control plane manages configuration and governance — registering agents, issuing identities, defining policies, versions and budgets — and changes relatively slowly. The data plane handles live traffic: agent runtimes, gateways evaluating calls, memory and tool access. The key design rule is that the data plane mustn't depend synchronously on the control plane: it caches what it needs and keeps serving if the control plane is unavailable.

**Q3 [Architect]: How do you implement tenant isolation in a shared agent platform?**

Choose an isolation tier per risk: logical tenancy with tenant IDs, quotas and policies for low-risk internal agents; separate pools and secret scopes per business unit for most; dedicated cells or accounts for regulated data and external-facing agents. Then make sure isolation covers every shared resource — model prefix caches, memory stores, vector indexes with permission-aware filtering, queues, logs and traces — and enforce quotas so one tenant can't exhaust shared capacity. I'd test isolation explicitly, for example by trying to retrieve another tenant's documents.

**Q4 [Principal]: How do you stop agent sprawl in a large enterprise?**

Make registration the gate to everything useful: no identity, no credentials, no model or tool access without a registry entry, an owner and a risk tier. Discover existing agents through gateway logs, cloud accounts, repositories and API-key spend, and give unattributed agents a deadline. Then make the platform's golden path faster than going around it. Finally, review the registry regularly for duplicates and unused agents, and retire them properly — revoking identities and tool grants.

**Q5 [Architect]: Where should policy be enforced, and why outside the model?**

At the gateways — agent, tool and model — on every call, using policy as code that's versioned, tested and evaluated deterministically. The model can be manipulated by prompt injection or simply be wrong; policy evaluated outside it can't be talked out of a decision. Gateways also give one consistent enforcement point across agents built with different frameworks, and a single audit trail of allowed and denied actions.

**Q6 [Principal]: A single policy update took down every agent in the company. What would you change?**

Treat platform configuration as the highest-blast-radius change in the estate. Test policy changes in CI against recorded real traffic; roll them out cell by cell with automatic rollback on error-rate or denial-rate anomalies; cache last-known-good policies in the data plane; and separate customer-facing cells from internal ones so a bad change in one doesn't reach the other. I'd also review whether fail-closed behavior is scoped correctly — denying writes while allowing safe cached reads where policy permits.

**Q7 [Senior]: What does agent lifecycle management include?**

Defined stages from proposal through registration, development, evaluation, shadow, canary and production to deprecation and retirement, with an owner and evidence required at each transition. Immutable, addressable versions so the gateway can route canary traffic and roll back instantly. And proper retirement: revoking identities and tool grants, archiving traces per retention rules and updating the registry, because forgotten agents with live credentials are a security risk.

**Q8 [Architect]: Build on a managed agent platform or assemble your own?**

It depends on residency, control and team capacity. A managed platform gives runtime, gateway, identity, memory, evaluation and observability quickly and is run by the provider, at the cost of lock-in and dependence on its regions and features. Assembling open components gives control and portability but needs a strong platform team. Many banks go hybrid: managed services where data and residency allow, self-hosted components for regulated data, and their own registry, policy repository and FinOps layer on top so governance stays portable.
