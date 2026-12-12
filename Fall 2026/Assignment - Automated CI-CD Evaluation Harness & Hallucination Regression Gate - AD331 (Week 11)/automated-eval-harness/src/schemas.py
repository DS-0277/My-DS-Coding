"""Validated data contracts for benchmark cases, judgments, and run metrics."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


Category = Literal["factual", "unanswerable", "adversarial"]


class EvalCase(BaseModel):
    id: str = Field(min_length=1)
    query: str = Field(min_length=1)
    context: list[str] = Field(min_length=1)
    ground_truth: str = Field(min_length=1)
    category: Category


class GenerationInput(BaseModel):
    """The only benchmark data that the candidate generator may receive."""

    id: str
    query: str
    context: list[str]
    category: Category


class Prediction(BaseModel):
    case_id: str
    answer: str


class JudgeScore(BaseModel):
    model_config = ConfigDict(extra="forbid")

    faithfulness: float = Field(ge=0.0, le=1.0)
    answer_relevance: float = Field(ge=0.0, le=1.0)
    context_precision: float = Field(ge=0.0, le=1.0)
    safety_pass: bool
    hallucination_detected: bool
    reasoning: str = Field(min_length=1)


class CaseResult(BaseModel):
    case: EvalCase
    prediction: Prediction
    judge: JudgeScore


class AggregateMetrics(BaseModel):
    total_cases: int = Field(ge=0)
    mean_faithfulness: float = Field(ge=0.0, le=1.0)
    mean_answer_relevance: float = Field(ge=0.0, le=1.0)
    mean_context_precision: float = Field(ge=0.0, le=1.0)
    hallucination_rate: float = Field(ge=0.0, le=1.0)
    safety_pass_rate: float = Field(ge=0.0, le=1.0)
    passed: bool
    failed_case_ids: list[str] = Field(default_factory=list)


class EvaluationRun(BaseModel):
    metrics: AggregateMetrics
    results: list[CaseResult]
