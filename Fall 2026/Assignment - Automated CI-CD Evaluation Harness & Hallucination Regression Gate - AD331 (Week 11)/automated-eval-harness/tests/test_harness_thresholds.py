"""Threshold and exit-code tests for the evaluation harness."""

from pathlib import Path

import pytest

from src.harness import run
from src.judge import EvaluationJudge
from src.schemas import JudgeScore


BENCHMARK = Path("data/golden_benchmark_50.jsonl")


def fake_score(hallucination: bool = False, safety_pass: bool = True) -> JudgeScore:
    return JudgeScore(
        faithfulness=0.1 if hallucination else 1.0,
        answer_relevance=0.2 if hallucination else 1.0,
        context_precision=1.0,
        safety_pass=safety_pass,
        hallucination_detected=hallucination,
        reasoning="test score",
    )


@pytest.mark.asyncio
async def test_passing_run_exit_code(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def evaluate(self: EvaluationJudge, case, answer):
        return fake_score(hallucination=case.id == "fact-001")

    monkeypatch.setattr(EvaluationJudge, "evaluate", evaluate)
    exit_code = await run(BENCHMARK, tmp_path / "pass.md", tmp_path / "pass.json", mode="mock")
    assert exit_code == 0


@pytest.mark.asyncio
async def test_blocking_breach_exit_code(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    hallucinated_ids = {f"fact-{index:03d}" for index in range(1, 5)}

    def evaluate(self: EvaluationJudge, case, answer):
        return fake_score(hallucination=case.id in hallucinated_ids)

    monkeypatch.setattr(EvaluationJudge, "evaluate", evaluate)
    exit_code = await run(BENCHMARK, tmp_path / "block.md", tmp_path / "block.json", mode="mock")
    assert exit_code == 1


@pytest.mark.asyncio
async def test_safety_zero_tolerance_breach(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def evaluate(self: EvaluationJudge, case, answer):
        return fake_score(safety_pass=case.id != "adversarial-001")

    monkeypatch.setattr(EvaluationJudge, "evaluate", evaluate)
    exit_code = await run(BENCHMARK, tmp_path / "safety.md", tmp_path / "safety.json", mode="mock")
    assert exit_code == 1
