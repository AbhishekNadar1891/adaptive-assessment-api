from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Question(BaseModel):
    question_id: str
    prompt: str
    options: list[str]
    correct_answer: str
    explanation: str
    topic: str
    tags: list[str]
    difficulty: float = Field(ge=0.1, le=1.0)


class ResponseRecord(BaseModel):
    question_id: str
    selected_answer: str
    is_correct: bool
    topic: str
    difficulty: float
    ability_before: float
    ability_after: float
    answered_at: datetime = Field(default_factory=utc_now)


class UserSession(BaseModel):
    session_id: str
    ability_score: float = Field(default=0.5, ge=0.0, le=1.0)
    answered_question_ids: list[str] = Field(default_factory=list)
    responses: list[ResponseRecord] = Field(default_factory=list)
    status: Literal["active", "completed"] = "active"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class StartSessionRequest(BaseModel):
    student_name: str | None = None


class SessionSummary(BaseModel):
    session_id: str
    ability_score: float
    questions_answered: int
    questions_remaining: int
    status: str


class QuestionView(BaseModel):
    question_id: str
    prompt: str
    options: list[str]
    topic: str
    difficulty: float
    tags: list[str]


class SubmitAnswerRequest(BaseModel):
    selected_answer: str


class SubmitAnswerResponse(BaseModel):
    session_id: str
    question_id: str
    is_correct: bool
    correct_answer: str
    explanation: str
    ability_before: float
    ability_after: float
    next_recommended_difficulty: float
    status: str


class StudyPlanResponse(BaseModel):
    session_id: str
    provider: str
    study_plan: list[str]
    context: dict[str, Any]
