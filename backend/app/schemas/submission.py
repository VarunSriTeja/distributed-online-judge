from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.submission import Language, SubmissionStatus, Verdict


class SubmissionCreate(BaseModel):
    problem_id: int
    language: Language
    source_code: str


class SubmissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    problem_id: int
    language: Language
    source_code: str
    status: SubmissionStatus
    verdict: Verdict
    runtime_ms: Optional[int] = None
    memory_kb: Optional[int] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime
