# Setup

Two ways in. Pick the one that matches where you are today; both run every milestone.

## Path A — Google Colab (nothing to install)

Best if you're new to Python environments or on a locked-down laptop.

1. Open the notebook: **[bank-agent quickstart in Colab](https://colab.research.google.com/github/Mrjaggu/agentic-ai-architect-learning/blob/main/bank-agent/notebooks/quickstart.ipynb)**.
2. Run the cells top to bottom. The first cell clones the repository and moves into `bank-agent/`; the rest run the six milestones, the experiments and the evaluation report.
3. To keep your changes, save a copy to your Drive (File → Save a copy in Drive) and commit from your own fork.

Colab sessions are temporary: the `.bankagent/` state folder disappears when the runtime resets, which is fine — `python -m bankagent reset` recreates it.

## Path B — local (recommended for Milestones 4–6)

You need Python 3.10 or newer and git. Nothing else for the core.

```bash
git clone https://github.com/Mrjaggu/agentic-ai-architect-learning.git
cd agentic-ai-architect-learning/bank-agent
python3 --version                              # 3.10+
python3 -m unittest discover -s tests          # milestone and workflow tests
python3 -m bankagent milestone 1
```

On Windows, use `py` instead of `python3`.

### Optional extras

Only for the DSPy and cross-encoder experiments. Use a virtual environment so they don't touch your system Python:

```bash
python3 -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-extras.txt
BANKAGENT_RERANKER=cross-encoder python experiments/retrieval_ladder.py   # downloads a small model once
```

### A real model (optional)

Any OpenAI-compatible endpoint works — a hosted provider, a vLLM server, or a local model:

```bash
# a local model with Ollama, for example
export BANKAGENT_LLM_BASE_URL=http://localhost:11434/v1 BANKAGENT_LLM_MODEL=llama3.1:8b
python -m bankagent run "When is my instalment due?"
python experiments/prompt_vs_dspy.py --dspy             # needs the extras too
```

Use synthetic data only. Don't point the course app at real customer data or a production endpoint.

### Docker and the cloud (Milestone 6)

Docker Desktop (or another container runtime) to build the image, and an AWS or Azure account to deploy it — see `deploy/aws/README.md` and `deploy/azure/README.md`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `No module named bankagent` | Run commands from inside `bank-agent/`. |
| A milestone fails after you changed code | Read the FAIL line: it names the observable result that no longer holds. `python -m bankagent reset` clears state. |
| `Refusing to start: BANKAGENT_FAULTS is set in production` | Working as designed. Unset `BANKAGENT_FAULTS`, or set `BANKAGENT_ENV=staging` for a drill. |
| Cross-encoder not used | Install the extras and set `BANKAGENT_RERANKER=cross-encoder`; without network access the app falls back to the lexical reranker and says so. |
