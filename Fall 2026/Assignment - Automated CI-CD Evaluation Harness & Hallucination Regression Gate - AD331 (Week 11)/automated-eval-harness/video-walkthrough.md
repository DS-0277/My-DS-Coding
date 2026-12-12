# Video Walkthrough Guide

Keep the presentation between 5 and 7 minutes. Follow the assignment’s six
steps in order.

## Step 1 — Environment setup

State: “I created the Python project, repository layout, configuration, and
50-case benchmark.”

Optional navigation command:

```bash
cd /Users/sendara/Documents/Codex/automated-eval-harness
```

Show the project files and explain the 30 factual, 10 unanswerable, and 10
adversarial cases.

## Step 2 — AI-generated draft

State: “I used an AI coding assistant to draft the schemas, judge, harness,
dashboard, and CI workflow.”

Show the initial prompt in `ai_prompt_log.md`.

## Step 3 — Audit and verification

State: “I audited leakage, thresholds, judge reliability, secrets, and request
concurrency, then documented the fixes.”

Show the findings in `ai_prompt_log.md`.

## Step 4 — Interactive dashboard

State: “This Streamlit dashboard shows saved evaluation results visually.”

Run:

```bash
uv run streamlit run src/app.py
```

Open `http://localhost:8501` and show the approval status, metrics, failed
cases, case comparison, and threshold simulator.

## Step 5 — QA test suite

State: “The six tests verify grounded answers, hallucinations, safety refusals,
and threshold exits.”

Run:

```bash
uv run pytest -v
```

Show that all six tests pass.

## Step 6 — GitHub Actions demonstration

State: “The baseline passes, the feature branch introduces speculation, and
GitHub Actions blocks the pull request when the gate fails.”

In GitHub, show:

- Repository: `https://github.com/DS-0277/automated-eval-harness`
- Pull request base: `main`
- Pull request compare: `feature/prompt-update`
- GitHub Actions evaluation run.
- Markdown evaluation comment.
- Blocked merge status.

Never display `.env` or an API key.
