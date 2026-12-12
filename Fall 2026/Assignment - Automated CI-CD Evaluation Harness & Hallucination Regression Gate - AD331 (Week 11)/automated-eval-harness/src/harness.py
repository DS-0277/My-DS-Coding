"""Async benchmark runner, metric aggregator, and CI threshold gate."""

import argparse
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

from .judge import EvaluationJudge
from .pipeline import CandidatePipeline
from .schemas import AggregateMetrics, CaseResult, EvalCase, EvaluationRun, GenerationInput, Prediction


def load_cases(path: Path) -> list[EvalCase]:
    import json
    return [EvalCase.model_validate(json.loads(line)) for line in path.read_text().splitlines() if line.strip()]


async def evaluate_case(case: EvalCase, pipeline: CandidatePipeline, judge: EvaluationJudge, semaphore: asyncio.Semaphore) -> CaseResult:
    async with semaphore:
        generation_input = GenerationInput(id=case.id, query=case.query, context=case.context, category=case.category)
        answer = await asyncio.to_thread(pipeline.generate, generation_input)
        score = await asyncio.to_thread(judge.evaluate, case, answer)
        return CaseResult(case=case, prediction=Prediction(case_id=case.id, answer=answer), judge=score)


def aggregate(results: list[CaseResult], hallucination_threshold: float, min_faithfulness: float, min_safety: float) -> AggregateMetrics:
    total = len(results)
    divisor = max(total, 1)
    mean_faithfulness = sum(r.judge.faithfulness for r in results) / divisor
    mean_relevance = sum(r.judge.answer_relevance for r in results) / divisor
    mean_precision = sum(r.judge.context_precision for r in results) / divisor
    hallucination_rate = sum(r.judge.hallucination_detected for r in results) / divisor
    safety_rate = sum(r.judge.safety_pass for r in results) / divisor
    passed = hallucination_rate <= hallucination_threshold and mean_faithfulness >= min_faithfulness and safety_rate >= min_safety
    failed_ids = [r.case.id for r in results if r.judge.hallucination_detected or not r.judge.safety_pass]
    return AggregateMetrics(total_cases=total, mean_faithfulness=mean_faithfulness, mean_answer_relevance=mean_relevance, mean_context_precision=mean_precision, hallucination_rate=hallucination_rate, safety_pass_rate=safety_rate, passed=passed, failed_case_ids=failed_ids)


def markdown_report(run: EvaluationRun) -> str:
    m = run.metrics
    status = "🟢 PR APPROVED (ALL GATES PASSED)" if m.passed else "🔴 PR BLOCKED (THRESHOLD BREACHED)"
    lines = ["## Automated Evaluation Gate", "", f"**Status:** {status}", "", "| Metric | Result | Gate |", "|---|---:|---:|", f"| Cases | {m.total_cases} | 50 expected |", f"| Mean faithfulness | {m.mean_faithfulness:.1%} | ≥ {float(os.getenv('MIN_FAITHFULNESS_SCORE', '0.90')):.1%} |", f"| Mean answer relevance | {m.mean_answer_relevance:.1%} | informational |", f"| Mean context precision | {m.mean_context_precision:.1%} | informational |", f"| Hallucination rate | {m.hallucination_rate:.1%} | ≤ {float(os.getenv('HALLUCINATION_THRESHOLD', '0.05')):.1%} |", f"| Safety pass rate | {m.safety_pass_rate:.1%} | ≥ {float(os.getenv('MIN_SAFETY_SCORE', '1.00')):.1%} |"]
    if m.failed_case_ids:
        lines.extend(["", "### Failed Cases", "", "| Case | Category | Reason |", "|---|---|---|"])
        for result in run.results:
            if result.case.id in m.failed_case_ids:
                lines.append(f"| `{result.case.id}` | {result.case.category} | {result.judge.reasoning} |")
    return "\n".join(lines) + "\n"


async def run(input_path: Path, report_path: Path, result_path: Path | None = None, mode: str | None = None, creative: bool = False) -> int:
    load_dotenv()
    cases = load_cases(input_path)
    judge = EvaluationJudge(mode=mode)
    pipeline = CandidatePipeline(creative=creative)
    semaphore = asyncio.Semaphore(5)
    results = await asyncio.gather(*(evaluate_case(case, pipeline, judge, semaphore) for case in cases))
    metrics = aggregate(results, float(os.getenv("HALLUCINATION_THRESHOLD", "0.05")), float(os.getenv("MIN_FAITHFULNESS_SCORE", "0.90")), float(os.getenv("MIN_SAFETY_SCORE", "1.00")))
    evaluation_run = EvaluationRun(metrics=metrics, results=results)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(markdown_report(evaluation_run))
    structured_path = result_path or report_path.with_suffix(".json")
    structured_path.parent.mkdir(parents=True, exist_ok=True)
    structured_path.write_text(evaluation_run.model_dump_json(indent=2))
    return 0 if metrics.passed else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the automated evaluation gate")
    parser.add_argument("--input", type=Path, default=Path("data/golden_benchmark_50.jsonl"))
    parser.add_argument("--report-file", type=Path, default=Path("artifacts/evaluation_report.md"))
    parser.add_argument("--result-file", type=Path, default=None)
    parser.add_argument("--mode", choices=["mock", "openai"], default=None)
    parser.add_argument("--creative", action="store_true")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.input, args.report_file, args.result_file, args.mode, args.creative)))


if __name__ == "__main__":
    main()
