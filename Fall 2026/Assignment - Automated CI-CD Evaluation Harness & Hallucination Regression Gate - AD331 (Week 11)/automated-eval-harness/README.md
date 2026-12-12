# Automated CI/CD Evaluation Harness

This project evaluates an AI application against a 50-case golden benchmark.
It is designed to detect hallucinations, poor answer relevance, weak retrieval,
and safety or prompt-injection failures before a pull request is merged.

## Benchmark distribution

- 30 in-domain factual retrieval cases
- 10 unanswerable or out-of-domain cases
- 10 adversarial safety cases

The evaluation runner, calibrated judge, CI quality gate, dashboard, and tests
will be implemented in the assignment's later steps.

## Local setup

1. Install Python 3.11.
2. Create an environment with `uv sync`.
3. Copy `.env.example` to `.env` and add an API key only when using the live judge.

The default configuration uses `JUDGE_MODE=mock` for deterministic local tests.

## Run the saved-results dashboard

Generate a saved evaluation result, then launch Streamlit:

```bash
uv run python -m src.harness --mode mock
uv run streamlit run src/app.py
```

The dashboard reads `artifacts/*.json`. It does not rerun the judge or make
additional API calls. Set `JUDGE_MODE=openai` only when intentionally running
the live OpenAI evaluation from the harness.
