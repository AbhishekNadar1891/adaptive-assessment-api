from datetime import datetime, timezone

from fastapi import HTTPException

from app.adaptive import recommended_target_difficulty, update_ability
from app.ai import generate_study_plan
from app.config import get_settings
from app.models import (
    QuestionView,
    ResponseRecord,
    SessionSummary,
    SubmitAnswerResponse,
    UserSession,
)
from app.repositories import QuestionRepository, SessionRepository


class AdaptiveTestService:
    def __init__(self) -> None:
        self.questions = QuestionRepository()
        self.sessions = SessionRepository()
        self.settings = get_settings()

    def start_session(self) -> SessionSummary:
        session = self.sessions.create()
        return self._summary(session)

    def get_session(self, session_id: str) -> UserSession:
        session = self.sessions.get(session_id)
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found")
        return session

    def get_next_question(self, session_id: str) -> QuestionView:
        session = self.get_session(session_id)
        if session.status == "completed":
            raise HTTPException(status_code=400, detail="Session already completed")

        unanswered = self.questions.list_unanswered(session.answered_question_ids)
        if not unanswered:
            session.status = "completed"
            session.updated_at = datetime.now(timezone.utc)
            self.sessions.save(session)
            raise HTTPException(status_code=400, detail="No remaining questions")

        target = session.ability_score
        if session.responses:
            target = recommended_target_difficulty(
                session.ability_score,
                session.responses[-1].is_correct,
            )

        question = min(unanswered, key=lambda item: abs(item.difficulty - target))
        return QuestionView(
            question_id=question.question_id,
            prompt=question.prompt,
            options=question.options,
            topic=question.topic,
            difficulty=question.difficulty,
            tags=question.tags,
        )

    def submit_answer(self, session_id: str, question_id: str, selected_answer: str) -> SubmitAnswerResponse:
        session = self.get_session(session_id)
        if session.status == "completed":
            raise HTTPException(status_code=400, detail="Session already completed")

        question = self.questions.get_by_id(question_id)
        if question is None:
            raise HTTPException(status_code=404, detail="Question not found")
        if question_id in session.answered_question_ids:
            raise HTTPException(status_code=409, detail="Question already answered")

        ability_before = session.ability_score
        is_correct = selected_answer.strip() == question.correct_answer
        ability_after = update_ability(ability_before, question.difficulty, is_correct)

        response_record = ResponseRecord(
            question_id=question.question_id,
            selected_answer=selected_answer,
            is_correct=is_correct,
            topic=question.topic,
            difficulty=question.difficulty,
            ability_before=ability_before,
            ability_after=ability_after,
        )
        session.ability_score = ability_after
        session.answered_question_ids.append(question.question_id)
        session.responses.append(response_record)
        if len(session.responses) >= self.settings.test_length:
            session.status = "completed"
        session.updated_at = datetime.now(timezone.utc)
        self.sessions.save(session)

        return SubmitAnswerResponse(
            session_id=session.session_id,
            question_id=question.question_id,
            is_correct=is_correct,
            correct_answer=question.correct_answer,
            explanation=question.explanation,
            ability_before=ability_before,
            ability_after=ability_after,
            next_recommended_difficulty=recommended_target_difficulty(ability_after, is_correct),
            status=session.status,
        )

    def build_study_plan(self, session_id: str):
        session = self.get_session(session_id)
        if not session.responses:
            raise HTTPException(status_code=400, detail="Answer at least one question first")
        return generate_study_plan(session)

    def _summary(self, session: UserSession) -> SessionSummary:
        total = self.questions.total_questions()
        return SessionSummary(
            session_id=session.session_id,
            ability_score=session.ability_score,
            questions_answered=len(session.responses),
            questions_remaining=max(total - len(session.answered_question_ids), 0),
            status=session.status,
        )
