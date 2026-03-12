from fastapi import FastAPI

from app.models import StartSessionRequest, SubmitAnswerRequest
from app.repositories import QuestionRepository
from app.seed_data import QUESTIONS
from app.services import AdaptiveTestService

app = FastAPI(title="AI-Driven Adaptive Diagnostic Engine", version="1.0.0")
service = AdaptiveTestService()
question_repo = QuestionRepository()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/seed")
def seed_questions() -> dict[str, int]:
    question_repo.upsert_many(QUESTIONS)
    return {"seeded_questions": len(QUESTIONS)}


@app.post("/sessions")
def start_session(_: StartSessionRequest | None = None):
    return service.start_session()


@app.get("/sessions/{session_id}")
def get_session(session_id: str):
    return service.get_session(session_id)


@app.get("/sessions/{session_id}/next-question")
def get_next_question(session_id: str):
    return service.get_next_question(session_id)


@app.post("/sessions/{session_id}/questions/{question_id}/answer")
def submit_answer(session_id: str, question_id: str, payload: SubmitAnswerRequest):
    return service.submit_answer(session_id, question_id, payload.selected_answer)


@app.post("/sessions/{session_id}/study-plan")
def study_plan(session_id: str):
    return service.build_study_plan(session_id)
