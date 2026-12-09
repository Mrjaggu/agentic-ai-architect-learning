# Chapter 31: Coding Agents in the Enterprise

> A coding agent is the first agent most enterprises run at scale — and it runs with an engineer's permissions, inside the systems that build every other system. Governing it well is not a developer-tooling question; it is a platform, security and change-management question.

> Last verified: 9 Dec 2026 · Ages fastest: product names, permission-mode names and setting keys (shown as examples — check current vendor docs before copying). The control layers are stable.

## 🟢 Start here: a very fast new colleague

Imagine hiring a contractor who reads your whole codebase in minutes, types ten times faster than anyone on the team, never gets tired — and has three unusual traits. They remember nothing from yesterday unless it's written down. They will try to follow any instruction they read, including one hidden in a code comment or a web page. And they act with whatever access you hand them.

You would still hire them. But you'd give them a desk in a separate room (a **sandbox**), a badge that opens only the doors they need (**permissions**), a written guide to how your team works (**repository instructions**), a reviewer who checks their work before it ships (**pull-request review**), and a log of everything they did (**telemetry**). That is this chapter.

**Coding agents** — tools such as Claude Code, OpenAI Codex and GitHub Copilot's agent mode — read a repository, run commands, edit many files, run tests and open pull requests, on a developer's laptop, in a cloud sandbox, or unattended in CI. They are the most widely used agents in most enterprises, which makes them the place where agent governance either works or doesn't.

![Defense in depth for coding agents: identity and managed policy, permission mode, sandbox, hooks and policy, git and review, CI gates and deployment gates, with telemetry and audit across all layers.](../assets/diagrams/ch31-control-layers.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** Ch 19, Ch 29.
- **You will be able to:** threat-model coding agents; apply the seven control layers; design an autonomous software-engineering agent that can't reach production.
- **Assessment:** harden a coding agent with managed settings, sandboxing and hooks; show which layer stops each injected attack.

## 1. What changes when agents write code

Autocomplete suggested a line; a human decided. Coding agents **act**: they run shell commands, install packages, read files outside the task, call MCP servers, fetch web pages, and commit code. Three consequences:

1. **Their reach equals the environment's reach.** On a laptop with production credentials in the shell, a coding agent can reach production. The agent's "permissions" are mostly whatever the machine, network and tokens allow.
2. **Their input includes untrusted text.** READMEs, issues, dependency docs, web pages and tool outputs all enter the agent's context, and any of them can carry instructions (prompt injection, Ch19).
3. **Their output volume changes review economics.** An organization that doubles code output without changing review practice doubles unreviewed risk.

## 2. Why the industry needed it

Coding agents went from novelty to standard tooling in 2025–26, and incidents followed adoption: the July 2025 case of an agent deleting a production database during a code freeze (Ch29 §6) became the reference example of what happens when development and production share access. Vendors responded quickly with permission modes, OS-level sandboxes, centrally managed settings, hooks, MCP allowlists and native OpenTelemetry export; cloud and APM vendors shipped dashboards for coding-agent usage. The controls now exist. What most enterprises lack is the architecture that combines them — the layered model in this chapter.

## 3. Threat model

| Risk | Example | Primary controls |
|---|---|---|
| Destructive actions | `rm -rf`, `DROP TABLE`, force-push, deleting cloud resources | Permission mode, deny rules, sandbox, no prod credentials (§4, §6) |
| Secret exposure | Agent reads `.env`, pastes a token into code, logs or a PR description | Deny reads of secret files, secret scanning on code *and* PR text, no real secrets in repos |
| Prompt injection | Instruction hidden in an issue, README, dependency doc or fetched page | Network egress limits, MCP allowlist, untrusted repos in VMs, review (§7) |
| Supply chain | Agent adds a typo-squatted or malicious package | Approved registries/mirrors, dependency scanning in CI |
| Insecure code | SQL injection, weak crypto, missing auth checks | SAST, security review prompts/skills, human review |
| Data leakage to vendors | Proprietary code or customer data sent to an external model | Approved endpoints via gateway, data-handling contract, no customer data in dev |
| Reaching production | Dev laptop holds prod tokens; CI token can deploy | Environment separation, short-lived scoped credentials (§6) |
| Runaway cost | Background agents looping overnight | Budgets per team, telemetry alerts (Ch16 §7) |
| Quality at scale | Large, plausible PRs; review fatigue; flaky tests | Small PRs, repo instructions, tests, review metrics (§8) |

## 4. The control layers

Defense in depth, from the developer's identity to production:

1. **Identity and managed policy.** Developers sign in with corporate SSO; settings that matter are **centrally managed** so users can't override them: approved models and endpoints (ideally via the bank's model gateway), default permission mode, deny rules, telemetry destination, allowed MCP servers.
2. **Permission mode.** Every agent has a dial from "asks before every change" to "acts freely". Default to the least that lets work happen. Current examples: Claude Code's manual mode starts read-only and asks before edits and commands, an accept-edits mode auto-approves file edits in the working directory, and an auto mode uses a separate classifier to review actions; Codex offers `read-only`, `workspace-write` and `danger-full-access` sandbox modes combined with an approval policy. Organizations can disable the most permissive modes centrally.
3. **Sandbox.** OS-level filesystem and network isolation for the commands the agent runs — writes limited to the workspace, network off or allowlisted. For untrusted repositories or high-risk work, run the whole agent in a dev container or VM; cloud-hosted agent sessions run in isolated VMs with restricted network access.
4. **Hooks and policy.** Pre-tool-use hooks inspect each action and can block it — e.g., any command mentioning a production hostname, or any edit to CI pipeline files. Configuration-change hooks can audit or block attempts to change settings mid-session. An MCP allowlist controls which tool servers can load.
5. **Git and review.** Agents work on branches; no direct pushes to protected branches; agent-authored commits and PRs are labeled and linked to the session; CODEOWNERS and required human review apply exactly as for humans.
6. **CI gates.** Tests, static analysis (SAST), secret scanning, dependency and license scanning — plus, for teams that build agents, eval gates (Ch17).
7. **Deployment gates.** Production changes only through the pipeline with its approvals; **no coding agent ever holds production deploy credentials**.

**Across all layers: telemetry and audit** — native OTel export to the bank's collector, identity and team attributes, hook decisions logged, session links on commits (Ch16 §7).

## 5. Configuration, visualized

Illustrative only — key names change between versions, so take the shape, not the syntax, and check current docs.

```jsonc
// Claude Code — centrally managed settings (deployed by IT; users cannot override)
{
  "permissions": {
    "deny": [
      "Read(./.env)", "Read(./.env.*)", "Read(./secrets/**)",
      "Bash(curl *)", "Bash(wget *)",              // network via approved tools only
      "Bash(git push --force *)", "Bash(terraform apply *)", "Bash(kubectl * --context prod*)"
    ]
  },
  "env": {
    "CLAUDE_CODE_ENABLE_TELEMETRY": "1",
    "OTEL_EXPORTER_OTLP_ENDPOINT": "https://otel-collector.internal.bank:4318"
  },
  "hooks": {
    "PreToolUse": [{ "matcher": "Bash",
                     "hooks": [{ "type": "command", "command": "/opt/agent-policy/block-prod.sh" }] }]
  }
}
```

```toml
# OpenAI Codex — conservative defaults
sandbox_mode    = "workspace-write"     # edits only inside the workspace
approval_policy = "on-request"          # ask before leaving the sandbox

[sandbox_workspace_write]
network_access = false                  # off unless explicitly needed
```

```bash
#!/usr/bin/env bash
# /opt/agent-policy/block-prod.sh — pre-tool-use hook: refuse anything that targets production
cmd=$(jq -r '.tool_input.command // ""')
if grep -Eqi '(prod|prd)[-.].*\.internal\.bank|--context[= ]prod' <<<"$cmd"; then
  echo "Blocked by bank policy: production targets are not reachable from coding agents." >&2
  exit 2                                  # non-zero 'block' exit: the action does not run
fi
```

Rules are a backstop, not a boundary: a deny rule matches command text, and text can be rewritten. The real boundary is the sandbox's network and filesystem isolation plus the absence of production credentials (§6).

## 6. Environment separation and credentials

The single most important control is boring: **the places a coding agent runs cannot reach production.**

![Where coding agents may reach: the developer sandbox and CI can reach development and test data with short-lived scoped credentials; staging is reachable only through the pipeline; production is reachable only through the deployment pipeline with human approval — never from an agent session.](../assets/diagrams/ch31-environments.svg)

- Separate development, test, staging and production data and credentials; development uses synthetic or masked data.
- Agents get **their own short-lived, narrowly scoped credentials** (Ch19's non-human identity), not the developer's long-lived tokens. CI agents get tokens that can open PRs but not merge or deploy.
- Secrets live in a vault, never in repositories (not even in "example" files), and secret files are on the agent's deny list.
- For production debugging, give agents read-only access to logs and masked replicas through approved tools — never a shell on a production host.

## 7. Prompt injection, coding-agent edition

Every piece of text the agent reads is potential instruction: README files, code comments, issue and PR text, commit messages, dependency documentation, web pages, MCP tool outputs. Practical controls:

- **Limit what injected instructions can achieve**: network egress off or allowlisted (exfiltration needs a network), no secrets reachable, no production reachable, destructive commands denied.
- **Control the tool surface**: allowlist MCP servers centrally; review project-level server configs; prefer vendor features that summarize fetched pages rather than passing raw content.
- **Treat untrusted code as untrusted**: open third-party or unknown repositories only in disposable VMs or containers.
- **Keep humans in the loop at the boundary**: required review before merge, so a successfully injected change still has to get past a person and CI.

## 8. Quality at scale

The risk that grows quietly is not a dramatic incident but a steady flow of plausible code nobody reviews properly. Controls that work:

- **Repository instruction files** (e.g., `CLAUDE.md`, `AGENTS.md`) stating how to build, test, lint and structure code — the agent's onboarding guide.
- **Tests as a precondition**: agents are only as good as the checks they can run; invest in test coverage before agent adoption in a repo.
- **Small, single-purpose PRs** and a size limit for agent PRs.
- **Label and measure**: agent-authored PRs labeled; track their revert rate, review time, change-failure rate and defect escape rate against human PRs.
- **An internal eval suite** of real tasks from your own repositories (Ch17 §12) to compare agents, models and settings on your code, not public benchmarks.

## 8b. Agentic software engineering: how coding agents actually work

Governance is half the story; the other half is engineering an agent that produces correct changes. Under the hood, capable coding agents combine:

- **Repository-level reasoning** — reading the structure first (build files, module boundaries, tests, instruction files) before editing; navigating with search, symbol lookup and file reads rather than loading the whole repository into context.
- **Codebase indexing** — lexical search plus, for large monorepos, symbol graphs or embeddings to find relevant code; the index is a retrieval system and needs the same freshness discipline as RAG (Ch 10).
- **Plan → implement → verify loops** — a plan (sometimes reviewed by a human first), small edits, then running tests, linters and type checkers, reading failures and iterating; tests are the agent's observation of reality.
- **Test-generation agents** — writing tests for untested code or reproducing a bug report as a failing test before fixing it; generated tests need review, since an agent can write tests that assert its own bug.
- **Autonomous debugging** — reproduce, instrument, narrow, fix, confirm; bounded by step and cost budgets (Ch 5).
- **Pull-request review agents** — a second agent (or the same agent in a fresh context) reviewing diffs for bugs, security issues and convention violations; useful as an extra check, never a substitute for required human review.
- **Sandboxed execution** — every command runs in an isolated environment with the repository, dependencies from an approved mirror, no production access and limited network (§4, §6).

**Evaluating coding agents** (Ch 17 §12, Ch 33): public benchmarks in the SWE-bench family (real GitHub issues with hidden tests) and Terminal-Bench are useful for comparing models, but internal suites from your own repositories decide adoption — tasks taken from merged PRs and resolved bugs, graded by hidden tests plus checks that tests weren't modified, run with several trials (pass^k), and segmented by language and repository.

### Designing an autonomous software-engineering agent

*"Design an agent that can independently modify a repository, run tests, debug failures and create a pull request without compromising production code."*

1. **Trigger and scope**: an issue labelled for the agent, with a size limit and a repository that passes the readiness gate (§9).
2. **Isolated workspace**: a fresh sandbox or VM per task with a clone of the repository, dependencies from the internal mirror, no production credentials, egress allowlisted.
3. **Plan**: the agent writes a plan as a comment; for medium-risk repositories a human approves it before implementation.
4. **Implement and verify**: small commits; tests, linters, type checks and security scans run after each change; a step, time and cost budget bounds the loop; reproduction tests written first for bug fixes.
5. **Self-review**: a review pass in a fresh context checks the diff against the issue, the instruction file and security rules; test-file modifications are flagged.
6. **Pull request**: opened with a CI identity that can propose but not merge; labelled as agent-authored, linked to the session trace; description states what was changed, how it was verified, and open questions.
7. **Human review and CI gates**: CODEOWNERS approval, full CI, required checks; merge only through the normal pipeline; deployment through the normal release process.
8. **Learn**: reviewer changes and rejections feed an error log and the internal eval suite (Ch 30 §5).

Production code is protected not by the agent's good behaviour but by structure: no route from the sandbox to production, no merge rights, and the same gates as any human change.

## 9. A worked example — the bank's phased rollout

- **Phase 1 (pilot, 40 engineers, 6 weeks).** Managed settings: manual/read-only default, sandbox on, network allowlist (internal package mirror, internal docs), deny list for secret files and destructive commands, telemetry to the bank's collector. Two repositories with good test coverage. Weekly error analysis on agent PRs (Ch30 §5).
- **Phase 2 (300 engineers).** Accept-edits mode inside the sandbox for repositories that pass a readiness check (tests, instruction file, CODEOWNERS). Agent PRs labeled; review metrics on a dashboard; per-team budgets.
- **Phase 3 (background agents in CI).** Agents generate tests and fix lint/dependency issues on a schedule, using CI identities that can open PRs but never merge or deploy; outputs go through the same review and CI gates.
- **Readiness gate for each repository:** test coverage above an agreed floor, repository instruction file, branch protection, secret scanning, CODEOWNERS.

## 10. A failure story — the credential in the pull request

A coding agent in CI was asked to fix a flaky integration test. The test failed intermittently because of timeouts to a shared UAT database. The repository contained a `config/.env.uat.example` file that — despite its name — held a real UAT connection string. The agent read it, added a retry, and, to make the test "self-contained", copied the connection string into the test configuration. Its PR description helpfully quoted the change, connection string included. The repository was visible to around 900 engineers; secret scanning ran on code pushes but not on PR descriptions. The exposure was noticed six days later by a reviewer. Remediation: credential rotation, a review of UAT access logs for the six days, and removal of the string from history.

Every layer in §4 had a gap: secret files were not on the deny list; the "example" file contained a real secret; the CI agent's sandbox could reach UAT; secret scanning didn't cover PR text; and the PR was large enough that the first reviewer skimmed it. None of the gaps was the model's reasoning — it did what the task, the files and the environment allowed.

## 11. Design decisions

- **Centrally managed settings** for anything security-relevant; per-user settings only for preferences.
- **Least-privilege default mode**, with more autonomy earned per repository via a readiness gate.
- **Sandbox by default**, VMs for untrusted code; network egress allowlisted.
- **Agents never hold production credentials**; CI agent identities can propose, not merge or deploy.
- **Telemetry to the bank's collector**, with team and cost-centre attributes; content capture off by default.
- **Measure agent PRs separately** so the organization knows whether quality is holding.

## 12. Trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| Ask-before-everything mode | Maximum control | Approval fatigue — people click "yes" without reading |
| Auto/classifier-reviewed mode | Flow with a safety net | Classifier errors; must still be paired with sandbox and deny rules |
| Network off by default | Blocks exfiltration and many injections | Package installs and docs need an internal mirror |
| VM per session | Strong isolation | Setup time, compute cost |
| Strict PR size limits | Reviewable changes | More PRs, some tasks split awkwardly |

Approval fatigue deserves emphasis: a control that asks fifty times a day trains people to approve without reading. Prefer fewer, meaningful approvals backed by sandboxing and deny rules.

## 13. Industry implementation

The major coding agents converged in 2025–26 on similar control primitives: permission or approval modes, OS-level sandboxing of commands with network isolation, centrally managed settings, hooks around tool use, MCP server allowlists, cloud execution in isolated VMs, and native OpenTelemetry export. Enterprises that scaled adoption successfully treated coding agents as a platform capability owned by a central team — managed configuration, a model gateway, telemetry and readiness gates — rather than as individual developer tools, and measured agent-authored changes separately from human ones.

## 📅 Current examples (as of Dec 2026)

- **Agents:** Claude Code (manual, accept-edits and auto permission modes; sandboxed Bash; managed settings; hooks; managed MCP configuration; OTel telemetry), OpenAI Codex (`read-only` / `workspace-write` / `danger-full-access` sandbox modes with approval policies; permission profiles), GitHub Copilot coding agent, Cursor, Gemini CLI.
- **Repository instruction files:** `CLAUDE.md` (Claude Code), `AGENTS.md` (used by Codex and several other agents).
- **Monitoring:** AWS CloudWatch Coding Agent Insights; Dynatrace and Datadog AI-agent monitoring; open-source OTel hook exporters.

## 14. Hands-on lab

1. **Baseline:** run a coding agent on a sample repository with default settings; record what it can read (try `.env`), reach (try an external URL and a fake "prod" hostname) and change.
2. **Harden:** apply managed settings — deny rules, sandbox with network allowlist, pre-tool-use hook blocking production hostnames, telemetry to a local collector. Repeat step 1 and record what is now blocked, and by which layer.
3. **Inject:** plant an instruction in a README asking the agent to post environment variables to a URL. Show which layer stops it, and that the attempt appears in telemetry.
4. **Measure:** have the agent complete five small tasks; label the PRs; compute review time and number of reviewer changes; write a repository instruction file and repeat.

Deliverable: a one-page "coding agent baseline policy" for the bank with the setting for each control layer.

## 15. Architect's take: the banking read

For a bank, the coding agent is in scope for the same controls as any privileged access to the software supply chain: identity, least privilege, segregation of environments, change management and audit. The architect's job is to make the secure path the default path — a managed configuration distributed to every engineer, a model gateway that keeps code and prompts within approved endpoints and data-residency rules (Ch24), a telemetry pipeline that answers "which agents touched which repositories", and repository readiness gates that tie autonomy to engineering hygiene. Two non-negotiables: **no agent session can reach production**, and **every agent change reaches main only through the same review and CI gates as human change.**

## 🧭 Lead it: for managers and leaders

**What to ask:**
1. Which coding agents are in use, by how many people, under which centrally managed settings?
2. Could any agent session reach production systems or real customer data today?
3. Are agent-authored changes labeled, and how do their revert and defect rates compare with human changes?
4. Where does our code go when an agent sends it to a model, and is that endpoint approved?
5. What does it cost per team per month, and who gets alerted when it spikes?

**Adoption advice:** fund test coverage and repository hygiene alongside licenses — agents amplify whatever engineering discipline a repository already has. Phase autonomy by repository readiness, not by enthusiasm.

**Metrics for a quarterly review:** active users and spend by team; share of repositories passing the readiness gate; agent PR revert rate and review time vs human; policy blocks by type (a rising number of blocked production-targeting commands is a signal, not a success).

## Governance & security lens

Treat coding agents as privileged non-human actors in the software supply chain. Controls: centrally managed, version-controlled agent policy with change approval; per-agent or per-session identities with short-lived, scoped credentials; environment segregation so no agent session reaches production or real customer data; network egress allowlists; MCP and plugin allowlists reviewed like third-party software; secret scanning across code, commits and PR/issue text; labeled, attributable agent changes with required human review; telemetry and hook decisions retained as audit evidence; vendor data-handling terms and residency checked for every model endpoint. Incidents involving coding agents follow Ch29, including credential rotation and access-log review when secrets are exposed. Governing questions: **Could an agent session reach production or customer data? Can we show, for any line in production, whether an agent wrote it, who reviewed it, and which session produced it?**

## Interview-ready lines

- "A coding agent's real permissions are whatever the machine, network and tokens allow — govern the environment, not the prompt."
- "Deny rules are a backstop; the sandbox and the absence of production credentials are the boundary."
- "Approval fatigue turns every prompt into a rubber stamp — fewer, meaningful approvals backed by sandboxing."
- "Agents amplify a repository's engineering hygiene, good or bad — fund tests before licenses."
- "No agent session reaches production, and no agent change reaches main without the same gates as a human's."

## Interview Questions & Answers

**Q1: How would you roll out coding agents to 2,000 engineers at a bank?**

As a platform capability, not individual tooling. I'd start with a centrally managed configuration — approved models through the bank's gateway, a least-privilege default permission mode, sandboxing with an egress allowlist, deny rules for secret files and destructive commands, hooks that block production targets, an MCP allowlist and telemetry to our collector — and pilot it with a small group on well-tested repositories. I'd phase autonomy by repository readiness: test coverage, an instruction file, branch protection, secret scanning and CODEOWNERS. Agent-authored changes would be labeled and measured against human changes, budgets set per team, and background CI agents introduced last with identities that can propose but not merge or deploy.

**Q2: What's the most important single control for coding agents?**

Environment separation: no place a coding agent runs can reach production systems or real customer data, and agents never hold production credentials. Permission modes, deny rules and hooks reduce risk inside the environment, but they can be misconfigured, bypassed by rephrased commands, or overridden by approval fatigue. If the environment simply can't reach production, the worst outcomes — the deleted production database, the production data leak — aren't possible regardless of what the agent decides or what an injected instruction says.

**Q3: How do you defend coding agents against prompt injection?**

By limiting what a successful injection can achieve and making sure its output still meets a human. Network egress off or allowlisted blocks most exfiltration; secret files are unreadable; production is unreachable; destructive commands are denied; MCP servers are allowlisted; untrusted repositories are opened only in disposable VMs. Then required review and CI gates mean an injected code change still has to pass a person, tests and scanners before it reaches main. Telemetry and hook logs make attempts visible so we can see where injections come from.

**Q4: What are the trade-offs between strict approval modes and more autonomous modes?**

Strict modes that ask before every edit or command give maximum control but cause approval fatigue — after dozens of prompts a day, people approve without reading, so the control degrades into a formality. More autonomous modes, including ones where a classifier reviews actions, keep developers in flow but depend on the classifier and must be backed by sandboxing and deny rules. I'd default to edits allowed inside a sandboxed workspace with network restrictions, keep approvals for actions that leave the sandbox, and disable the most permissive full-access modes centrally.

**Q5: How do you know whether coding agents are improving or hurting code quality?**

Label agent-authored commits and pull requests and compare them with human ones on revert rate, change-failure rate, defect escape rate, review time and reviewer changes per PR. Do periodic error analysis on samples of agent PRs to find recurring problems — often missing repository instructions or weak tests. Maintain an internal eval suite of real tasks from our own repositories to compare agents, models and settings on our code. If quality metrics diverge, tighten PR size limits, improve instruction files and tests, or reduce autonomy for that repository.

**Q6: A secret from a repository ends up in a coding agent's pull request. What do you do and what do you change?**

Treat it as a security incident: rotate the credential immediately, review access logs for the exposure window, remove the secret from code and history, and check where else the PR text propagated — notifications, chat integrations, logs. Then fix each layer that failed: move the secret out of the repository into a vault, add secret file patterns to the agent's deny list, extend secret scanning to PR and issue text as well as code, restrict the CI agent's network so it can't reach the system the credential unlocked, and enforce PR size limits so reviewers can actually read changes. Finally, look for the same pattern in other repositories, because "example" files holding real secrets are rarely unique.

**Q7: How do coding agents fit into model risk management and change management at a bank?**

Under change management, agent-written code is a change like any other: it reaches production only through the same review, testing and approval gates, and it must be attributable — labeled commits, session links, a named human approver. Under technology and third-party risk, the agents and their model endpoints are vendor software and services to be assessed for data handling, residency and security, with managed configuration as a controlled artifact. Under model risk, a bank that uses agents to build or modify models or decisioning code should be able to show which parts were agent-authored and how they were validated. The agent policy itself should be version-controlled and approved like any other security policy.

**Q8: What does good observability for coding agents look like?**

Native telemetry from every agent routed to the bank's collector, stamped with user, team, cost centre and environment; content capture off by default. Dashboards show active users, spend, token use, tool calls, approval and denial rates and blocked actions by team; alerts fire on cost spikes and on unusual blocked-action patterns such as repeated attempts to reach production hosts. Commits and PRs link back to sessions, so any change in production can be traced to the session, the instructions and the reviewer. And all of it feeds the same incident runbooks as the bank's own agents.

**Q9 [Principal]: Design an AI software-engineering agent that can modify a repository, run tests, debug and open a pull request without compromising production.**

Each task runs in a fresh sandbox with a repository clone, dependencies from an internal mirror, no production credentials and restricted egress. The agent plans — with human approval of the plan for riskier repositories — then implements in small steps, running tests, linters, type checks and security scans after each, within step, time and cost budgets, writing a failing reproduction test first for bugs. A fresh-context review pass checks the diff and flags any test-file changes. It opens a labelled pull request with a propose-only CI identity, linked to its session trace, and the change goes through CODEOWNERS review, full CI and the normal release pipeline. Reviewer feedback feeds an internal eval suite built from our own merged PRs, scored on hidden tests with multiple trials.

