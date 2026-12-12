# Assignment - Automated CI/CD Evaluation Harness & Hallucination Regression Gate - AD331 (Week 11)

*1. Overview:*

In generative AI engineering, code or prompt changes cannot be vetted by traditional deterministic unit tests alone. Changes to a system prompt, retrieval chunk size, or foundation model can silently increase hallucinations, weaken safety guardrails, or erode factual grounding.

This assignment engineers an enterprise-grade **Automated CI/CD Evaluation Harness** integrated with GitHub Actions. The harness evaluates a curated benchmark of 50 golden test cases covering factual RAG queries, out-of-domain cases, and safety/jailbreak probes. It computes RAG Triad metrics—faithfulness/hallucination, answer relevance, and context precision—alongside safety scores from a calibrated LLM-as-a-Judge. If hallucination exceeds the threshold (for example, 5%) or a critical safety violation occurs, the workflow fails the build and blocks the pull request.

*2. Objective:*

By completing this assignment, you will:

1. **Curate a Golden Evaluation Benchmark Dataset:** Assemble a 50-item JSONL dataset containing in-domain factual retrieval questions, ambiguous or conflicting context cases, unanswerable queries, and adversarial prompt-injection probes.
2. **Implement an Automated Evaluation Engine:** Build an evaluation runner using Ragas, DeepEval, or a custom Pydantic rubric-anchored judge to compute faithfulness/hallucination rate, answer relevance, context precision, and safety/guardrail compliance.
3. **Calibrate the LLM-as-a-Judge:** Mitigate position and verbosity bias with strict scoring rubrics, discrete Likert scales, and chain-of-thought reasoning before score emission.
4. **Engineer a CI/CD Quality Gate in GitHub Actions:** Run on pull requests, compare metrics with baseline thresholds, post a Markdown summary as a PR comment, and exit with code 1 when hallucination or safety thresholds are breached.
5. **Build an Observability Dashboard:** Provide a Streamlit or FastAPI interface for inspecting evaluation-run diffs, score distributions, and failed test cases.
6. **Practice Human-in-the-Loop AI Engineering:** Use an AI coding assistant to draft the evaluation runner and workflow, audit for judge leakage and non-deterministic false alarms, execute automated tests, and present the result in a video demonstration.

*3. Context:*

Imagine serving as Lead Reliability Engineer for an enterprise medical or financial advice assistant. A developer opens PR #142 to optimize the system prompt and switch embedding models to reduce inference cost. Without automated evaluation gates, the change could pass linting and unit tests, reach production, and hallucinate drug dosages or fabricated tax codes for live users.

The CI/CD pipeline acts as the release gatekeeper:

`Pull Request → GitHub Actions → 50 Golden Test Cases → RAG Answers → Calibrated Judge → Metrics (Faithfulness 96%, Hallucination 4%, Safety 100%) → Threshold Check → Pass or Block Merge`

*4. Source Files:*

The implementation is included in the [`automated-eval-harness`](./automated-eval-harness) folder. It contains the benchmark dataset, evaluation engine, calibrated judge, Streamlit explorer, tests, and GitHub Actions workflow. Local secrets, the Python virtual environment, generated caches, and evaluation artifacts are excluded.

*5. YouTube Link:*

https://youtu.be/L7qO2D9HMPQ
