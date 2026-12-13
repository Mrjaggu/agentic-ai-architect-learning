# Build the Enterprise Banking Agent

The course's flagship project: **one Python application you grow over six milestones**, from a designed workflow to a deployed service you can defend in an architecture review. Every milestone has a starting point, a design decision, a failure you reproduce on purpose, and an observable result that a command checks for you.

The request the agent is built around, from start to finish:

> *"Please dispute chg-55120 and tell me when my EMI is due"*

One part only reads (the EMI date). The other changes another system's state, may need a reviewer's approval, and must happen exactly once. That difference drives every design decision below.

```bash
cd bank-agent
python -m bankagent reset
python -m bankagent run "Please dispute chg-55120 and tell me when my EMI is due" --trace
python -m unittest discover -s tests          # all six milestones' acceptance tests, ~3 seconds
```

Python 3.10+ and nothing else: the core uses only the standard library and runs offline with a deterministic model. Optional extras (DSPy, a cross-encoder) and a real LLM are switched on with environment variables. New to Python environments? Start with **[SETUP.md](SETUP.md)** — a Colab path and a local path.

## Reproduce the two workflow failures from Chapter 4

From this directory, run `python -m unittest -v tests.test_workflow`. Each test gets its own synthetic bank. To inspect the decision trace yourself, try these commands.

```bash
python -m bankagent run "Only check chg-55120. Do not raise a dispute." --trace
python -m bankagent run "Please dispute chg-55121 and tell me when my EMI is due" --trace
```

Look for `policy.operation` and the actual tool calls. The first command reads a charge without creating a dispute. For the second, use `python -m bankagent resume WORKFLOW_ID` with the printed ID. The workflow stays open while the charge is pending. The regression tests simulate posting and verify that the EMI lookup runs only once.

The offline simulator recognizes a small set of explicit commands such as `Dispute chg-55120` and `Please replace my card`. Unrecognized dispute phrasing with one valid reference permits a lookup only. In a deployed service, bind a separate authenticated confirmation to the selected transaction and terms. A lookup here checks one charge and cannot establish that two charges are duplicates.

## The six milestones

| # | Milestone | You start from | Design decision | Failure you reproduce | Observable result | Run | Chapters |
|---|---|---|---|---|---|---|---|
| 1 | **Design the workflow** | `bankagent/workflow.py` (the state list at the top) | Only routing and wording are model decisions; every state change is deterministic; completion is a state | A queued request reported as done | Each action ends in an explicit state; "done" appears only with a confirmed provider ID | `milestone 1` | 2, 3, 4 §3b, 13 §3c |
| 2 | **Ground it in bank policy** | `bankagent/retrieval.py`, `data/policies/` (a superseded v7, a staff-only playbook) | Filter by version and audience before ranking; rewrite customer words; rerank | Vector-only search serves the superseded rule | The model sees only current, permitted policy — and the trace proves which version | `milestone 2`, `experiments/retrieval_ladder.py` | 8, 10, 11, 12 |
| 3 | **Add tools, memory and approval** | `tools.py`, `mcp_server.py`, `memory.py`, `workflow.py` (approve/resume) | Tools over MCP with typed outcomes; memory for preferences only; approvals bound to their inputs, with expiry | Stale memory; an approval reused after the amount changed; a timeout after the provider committed | Preferences survive sessions; account state is re-read; approvals revalidate; exactly one dispute | `milestone 3`, `tools`, `memory c-102` | 6, 9 §8b, 13, 14, 20 |
| 4 | **Trace and break it** | `tracing.py`, `BANKAGENT_FAULTS` | Design the evidence first: who decided, which tool version ran, what state it saw, what the provider confirmed | A silent tool-version fallback; a slow provider — every span succeeds | The trace answers all four questions; an edited audit record breaks the hash chain | `milestone 4`, `trace <wf>`, `audit --verify` | 15 §8b, 16 §5b, 25, 29 |
| 5 | **Evaluate and tune it** | `evals.py`, `evals/cases.jsonl`, `evals/judge_labels.jsonl` | Compare the same app before and after one change; validate the judge against human labels | v1 misses customer vocabulary ("instalment", "billed twice", "new card") | A before-and-after report driven by the top failure mode; judge agreement and kappa | `milestone 5`, `report`, `experiments/` | 17, 24, 30, 32, 33, 38 |
| 6 | **Deploy and defend it** | `server.py`, `Dockerfile`, `deploy/` | Config is a versioned release; rollback is a redeploy; approvals need a different identity | Fault injection in production; an approval from the chat caller | A running service whose traces and audit records you bring to Ch 40 Simulation 5 | `milestone 6`, `serve`, `deploy/aws` | 7, 19, 36, 37, 40 |

Run any milestone with `python -m bankagent milestone N`. It prints the four headings above, runs the demonstration and checks the observable result — exit code 0 only if it holds.

### What each milestone asks of you

1. **Design.** Before reading the code, draw the dispute-and-EMI flow and mark each step *model decision*, *deterministic* or *changes external state*; list what the customer may be told in each action state. Compare with `workflow.py`. Then run `experiments/prompt_vs_dspy.py`: a hand-written router against one optimised on labelled examples, scored on held-out messages.
2. **Ground.** Run the retrieval ladder and decide which layer you'd ship and what the next costs. Add a policy document of your own with a superseded version, and prove with a test that v1 never reaches the model.
3. **Tools, memory, approval.** Call the tools over MCP (`python -m bankagent tools`), then explain which state survives across sessions (`memory c-102`) and why account status may not be used from memory. Add a tool of your own with a typed failure outcome.
4. **Break it.** Run the milestone, then the course labs `../labs/dispute-workflow.py` and `../labs/green-spans.py`. For one fault, answer from the trace alone: which agent decided, which tool version was routed, what state it saw, what the provider confirmed.
5. **Evaluate.** Write the report (`python -m bankagent report`), find the two cases that still fail on `v2-fixed`, fix the router, and show the new report has no regressions. Run `experiments/latency_vs_quality.py` and say which configuration you'd ship per intent.
6. **Deploy and defend.** Deploy with [deploy/aws](deploy/aws/README.md) (or [deploy/azure](deploy/azure/README.md)), run the staging drill, then bring your worksheet (Ch 42), eval report and one trace to Ch 40 Simulation 5.

## Commands

```bash
python -m bankagent reset                                   # fresh synthetic bank, memory and logs
python -m bankagent run "dispute chg-55122, never received it" [--customer c-101] [--trace] [--config v1-baseline]
python -m bankagent approve apr-0100 --approver ops.reviewer.42 [--at 2026-12-04T18:05:00+00:00]
python -m bankagent resume wf-0001 [--at 2026-12-07T09:10:00+00:00]
python -m bankagent trace wf-0001                           # spans for one workflow, including resumes
python -m bankagent audit --verify                          # the durable record and its hash chain
python -m bankagent memory c-102                            # what survives across sessions, and its authority
python -m bankagent tools                                   # the tools, listed over MCP
python -m bankagent eval --config v2-fixed                  # one configuration, all cases
python -m bankagent report --before v1-baseline --after v2-fixed
python -m bankagent serve --port 8080                       # the HTTP service
```

Fault injection (Milestone 4, never in production): `BANKAGENT_FAULTS=timeout-after-commit`, `version-fallback` or `provider-slow`.

## Configurations

| Config | Router | Rewrite | Rerank | top_k | Model tier |
|---|---|---|---|---|---|
| `v1-baseline` | keywords-v1 | no | no | 3 | small |
| `v2-fixed` (default) | keywords-v2 | yes | yes | 3 | small |
| `latency-first` | keywords-v2 | yes | no | 2 | small |
| `quality-first` | keywords-v2 | yes | yes | 6 | large |

Every trace and audit record carries the config name, so you always know which release produced an answer. `BANKAGENT_CONFIG` selects it; rolling back is setting it to the previous value.

## Using a real model

```bash
export BANKAGENT_LLM_BASE_URL=https://your-endpoint/v1      # any OpenAI-compatible endpoint: a provider, vLLM, Ollama
export BANKAGENT_LLM_MODEL=your-model
export BANKAGENT_LLM_API_KEY=...                            # if the endpoint needs one
```

The model then routes and words replies; everything that changes state stays deterministic. Model time is measured instead of simulated. The tests always use the deterministic model.

## Layout

```text
bankagent/
  workflow.py     the orchestrator: states, approvals, resume (M1, M3)
  model.py        the model boundary: deterministic or OpenAI-compatible (M1)
  retrieval.py    filters, hybrid search, rewrite, rerank (M2)
  tools.py        the bank's systems behind typed tool contracts (M3)
  mcp_server.py   a minimal MCP server over stdio (M3)
  gateway.py      one way to reach tools: MCP or in-process; version routing and refusal (M3, M4)
  memory.py       preferences across sessions, with an authority map (M3)
  tracing.py      OTel-shaped spans and a hash-chained audit log (M4)
  evals.py        cases, metrics, the before-and-after report, judge validation (M5)
  server.py       the HTTP service (M6)
  milestones.py   python -m bankagent milestone N
  data/           synthetic bank and policy documents
evals/            cases.jsonl, routing.jsonl, judge_labels.jsonl
experiments/      retrieval_ladder.py, prompt_vs_dspy.py, latency_vs_quality.py
deploy/           aws/, azure/, github-actions/
tests/            acceptance tests for all six milestones
```

## What this is not

All data is synthetic. SQLite keeps the course runnable anywhere; production state belongs in managed services (see the deploy guides). The MCP server implements the subset of the protocol the course needs, by hand, so you can read it; use an official SDK in production. The deterministic model makes every run reproducible; it is a stand-in for a model, not a claim about how well one performs.
