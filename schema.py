from typing import Dict, List, Optional, Literal
from pydantic import BaseModel, Field
from pydantic import ConfigDict


class TestCase(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    id: str
    input: str
    system_prompt: str
    model_output: str
    expected_output: str | None = None
    criteria: list[str] | None = None


class CriterionVerdict(BaseModel):
    score: int = Field(ge=0, le=10)
    rationale: str


class PointwiseVerdict(BaseModel):
    per_criterion: Dict[str, CriterionVerdict]
    overall: int = Field(ge=0, le=10)
    summary: str
    decision: Literal["pass", "fail"] = "fail"


class PairwiseCriterionVerdict(BaseModel):
    A: int = Field(ge=0, le=10)
    B: int = Field(ge=0, le=10) 
    rationale: str


class PairwiseVerdict(BaseModel):
    winner: Literal["A", "B", "tie"]
    overall_reason: str
    per_criterion: Dict[str, PairwiseCriterionVerdict]