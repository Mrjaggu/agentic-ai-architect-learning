# Chapter 0: Primer — Agentic AI From Zero

> Everything in this course rests on seven ideas: model, token, context, prompt, tool, loop and evaluation. Learn them once, in plain words, and every later chapter is a deeper look at one of them.

> Last verified: 9 Dec 2026 · Ages fastest: model names and context-window sizes. The seven ideas do not.

## 🟢 Start here: who this course is for, and how to read it

This course was written for an architect designing an agent platform for a bank. It now serves six readers, and each can take a different path through the same chapters. Use the **Reading path** selector at the top of any chapter: sections outside your path fold up (they are never removed — tap to open).

| You are… | Your path through each chapter | Start with |
|---|---|---|
| **Beginner** (new to AI engineering) | 🟢 Start here, the core concept sections, worked examples, failure stories | This primer → Ch 1 → Ch 2 → Ch 16 → Ch 17 |
| **AI Engineer** (builds agents) | Core sections, labs, interview Q&A | Ch 2 → Ch 4–6 → Ch 13 → Ch 16–17 |
| **Senior AI Engineer** (makes them survive production) | + design decisions, trade-offs, failure stories | Ch 5–8 → Ch 16–18 → Ch 25 → Ch 29 |
| **Principal AI Engineer** (owns cross-team technical direction) | + industry practice, architect's take, governance | Ch 5 → Ch 16–21 → Ch 24–27 → Ch 30 |
| **Architect** (designs the platform) | Everything except labs | Ch 21 → Ch 27 → then any module in depth |
| **Manager / Leader** (funds, staffs, approves) | 🟢 Start here, 🧭 Lead it, trade-offs, governance | This primer → 🧭 boxes in Ch 16, 17, 29, 30, 31 |

![The course map: Start Here, then Modules A to H from foundations through orchestration, knowledge, tools, production, governance, the architect's toolkit and operating and recovering live systems.](../assets/diagrams/primer-course-map.svg)

## 🎯 Prerequisites, outcomes and assessment

- **Prerequisites:** none — start here.
- **You will be able to:** explain model, token, context, prompt, tool, loop and eval in plain words; tell a workflow from an agent; choose your reading path.
- **Assessment:** explain the §7 dispute example to someone non-technical in three minutes without notes.

## 1. The model: a very good next-word predictor

A **large language model (LLM)** is a program trained on a huge amount of text to do one thing: given some text, predict what comes next. Asked "The capital of France is", it predicts "Paris". Done billions of times on enough text, that one skill turns into something that can summarize, translate, write code and reason through problems step by step.

Two facts follow that explain most of what you will meet later:

1. **The model has no memory of its own between requests.** Each request starts fresh. Anything it should "remember" has to be sent to it again (Ch 8–9).
2. **The model can be fluently wrong.** It produces the most plausible continuation, not a checked fact. Plausible-but-wrong output is called a **hallucination**, and much of this course is about building systems where that matters less.

## 2. Tokens and the context window

Models read and write **tokens** — chunks of text roughly three-quarters of an English word on average (Indian-language text usually needs more tokens per word). Everything is measured in tokens: what you pay, how long it takes, and how much the model can see at once.

The **context window** is the maximum number of tokens the model can look at in one request: the instructions, the conversation so far, any documents, any tool results, and its own answer. Think of it as the model's desk: big, but finite. When the desk is cluttered with irrelevant papers, the model works worse even before it runs out of room. Deciding what goes on the desk at each moment is **context engineering** (Ch 8).

## 3. The prompt: instructions plus material

A **prompt** is everything you send the model. In practice it has parts:

- A **system prompt**: standing instructions ("You are the bank's dispute assistant. Never promise refund dates.").
- The **user's message**.
- **Material**: retrieved documents, records, earlier conversation.

Good prompts are clear, specific and give the model the material it needs. But in agent systems the prompt is only one part of what matters — the rest of the system around the model (the **harness**, Ch 5) matters more.

## 4. Tools: how a model acts

On its own a model can only produce text. **Tool calling** (also "function calling") lets it ask the surrounding program to do something: "call `get_transactions` with customer 4417, last 30 days." The program runs that function, sends the result back, and the model continues with real data. Tools are how agents read systems (look up a balance) and change them (create a dispute case). Designing tools a model can use well is Ch 13; connecting tools through a standard protocol (MCP) is Ch 14.

## 5. The agent loop

An **agent** is a model running in a loop with tools and a goal:

![The agent loop: a goal goes to the model, which decides on an action; a tool runs it; the result is observed and fed back; the loop repeats until the model decides it is done, then returns an answer — with a step limit and guardrails around the loop.](../assets/diagrams/primer-agent-loop.svg)

1. **Think** — the model reads the goal and everything so far, and decides the next step.
2. **Act** — it calls a tool.
3. **Observe** — the tool's result is added to its context.
4. **Repeat** until it decides it is done, then **answer**.

That is the whole idea. Everything else — graphs (Ch 4), harnesses (Ch 5), backends (Ch 6), memory (Ch 9), multiple agents (Ch 15) — is about making this loop reliable, safe, affordable and accountable.

**Agent or workflow?** If you can write the steps down in advance, use a **workflow**: ordinary code that calls the model at fixed points. Use an agent only when the next step genuinely depends on what was found. Most good production systems are mostly workflow with a little agent inside (Ch 1, Ch 3, Ch 27).

## 6. Knowledge: RAG, graphs and memory

Models don't know your bank's policies or a customer's transactions. Three techniques bring that knowledge in:

- **RAG (retrieval-augmented generation)** — search your documents for the passages relevant to the question and put them in the prompt (Ch 10).
- **Knowledge graphs** — store entities and relationships (customer → account → transaction → merchant) so the agent can follow connections (Ch 11).
- **Memory** — save useful facts from past interactions and bring them back later, with rules about what may be remembered and for how long (Ch 9).

## 7. A worked example — the dispute assistant, end to end

A customer writes: *"There's a ₹4,300 charge from 12 August I don't recognize."*

1. The **harness** builds the context: system prompt, the customer's verified identity, the message.
2. The model decides to **call a tool**: `get_transactions(customer, around 12 Aug)`.
3. The result comes back: one ₹4,300 POS charge at an electronics store.
4. The model **retrieves** the dispute policy (RAG) to find the right category.
5. It calls `create_case(category="unrecognized transaction", txn_id=…)` — an action that changes a system, so the harness checks it is allowed (Ch 19–20).
6. It answers the customer, citing the transaction and the case number, and avoids promising a refund date (a rule from the system prompt).
7. Every step is **traced** (Ch 16). Later, this run — if it went wrong — becomes an **eval** case (Ch 17) so the same mistake is caught before the next release.

Every chapter in the course zooms into one of those numbered steps.

## 8. Why agents fail, in one paragraph

Agents rarely fail because the model is "stupid". They fail because the system handed the model the wrong material (an outdated policy), let it take an action it shouldn't (no permission check), let it loop (no step limit), or changed underneath it without anyone noticing (a prompt tweak, a model upgrade). That is why this course spends as much time on **observability** (seeing what happened, Ch 16), **evals** (measuring quality before release, Ch 17), **reliability** (Ch 18), **security and governance** (Ch 19–20) and **operating and recovering live systems** (Ch 29–31) as on building agents.

## 🧭 Lead it: for managers and leaders

Five questions that cut through most agent proposals:

1. **Does this need an agent, or a workflow?** If the steps are known in advance, a workflow is cheaper, faster and easier to govern.
2. **What can it change, not just read?** Actions on money or customer records need permission checks and, often, human approval (Ch 20).
3. **How will we know it's working?** Ask to see the eval suite and the dashboards before launch (Ch 16–17).
4. **What happens when it goes wrong at 2 a.m.?** There should be a named owner, a kill switch and a runbook (Ch 29).
5. **What will it cost per task, not per month?** Cost per successful task is the number that scales (Ch 18).

## Governance & security lens

Even at primer level, three rules hold: an agent is an identity with permissions, so give it the least access it needs (Ch 19); anything it does to money or customer data must be recorded and reversible (Ch 16, Ch 20); and every change to its instructions, tools or model is a change that needs approval and testing, just like code (Ch 16 §5, Ch 17 §11).

## Glossary

| Term | Plain meaning | Chapter |
|---|---|---|
| LLM | A model that predicts the next token of text | 0, 1 |
| Token | A chunk of text the model reads/writes; the unit of cost | 0, 8 |
| Context window | How much the model can see in one request | 0, 8 |
| System prompt | Standing instructions sent with every request | 0, 5 |
| Tool / function calling | The model asking the program to run a function | 13 |
| Agent | A model in a loop with tools and a goal | 2 |
| Workflow | Fixed steps in code that call a model at set points | 1, 3, 4 |
| Harness | Everything around the model that makes it reliable | 5 |
| RAG | Retrieving relevant documents into the prompt | 10 |
| MCP | A standard protocol for connecting tools to agents | 14 |
| Trace / span | Record of a run / of one step in it | 16 |
| Eval | A repeatable, graded test of agent quality | 17 |
| pass^k | Chance the agent succeeds on all of k tries | 17 |
| Guardrail | A check that blocks unsafe input, output or action | 19 |
| HITL | Human-in-the-loop: a person approves or corrects | 20 |
| Kill switch | A way to stop an agent immediately | 20, 29 |

## Interview-ready lines

- "An LLM predicts the next token; an agent is that model in a loop with tools and a goal."
- "If you can write the steps down, it's a workflow — use an agent only where the next step depends on what you find."
- "Agents rarely fail because the model is weak; they fail because the system around it handed over bad material or too much power."
