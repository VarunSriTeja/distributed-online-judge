from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.problem import Difficulty


class ProblemCreate(BaseModel):
    title: str
    slug: str
    difficulty: Difficulty
    statement: str
    input_format: str
    output_format: str
    constraints: str
    sample_input: str
    sample_output: str


class ProblemUpdate(BaseModel):
    title: Optional[str] = None
    slug: Optional[str] = None
    difficulty: Optional[Difficulty] = None
    statement: Optional[str] = None
    input_format: Optional[str] = None
    output_format: Optional[str] = None
    constraints: Optional[str] = None
    sample_input: Optional[str] = None
    sample_output: Optional[str] = None


class ProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    difficulty: Difficulty
    statement: str
    input_format: str
    output_format: str
    constraints: str
    sample_input: str
    sample_output: str
    created_by: int
    created_at: datetime
    updated_at: datetime


class TestCaseCreate(BaseModel):
    input_data: str
    expected_output: str
    is_sample: bool = False
    is_hidden: bool = True


class TestCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    input_data: str
    expected_output: str
    is_sample: bool
    is_hidden: bool
    created_at: datetime
