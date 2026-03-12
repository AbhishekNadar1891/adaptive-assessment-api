from collections.abc import Iterable
from uuid import uuid4

from pymongo import ASCENDING

from app.database import mongo
from app.models import Question, UserSession


class QuestionRepository:
    def __init__(self) -> None:
        mongo.questions.create_index([("question_id", ASCENDING)], unique=True)

    def count(self) -> int:
        return mongo.questions.count_documents({})

    def upsert_many(self, questions: Iterable[Question]) -> None:
        for question in questions:
            mongo.questions.update_one(
                {"question_id": question.question_id},
                {"$set": question.model_dump()},
                upsert=True,
            )

    def get_by_id(self, question_id: str) -> Question | None:
        doc = mongo.questions.find_one({"question_id": question_id}, {"_id": 0})
        return Question.model_validate(doc) if doc else None

    def list_unanswered(self, answered_question_ids: list[str]) -> list[Question]:
        cursor = mongo.questions.find(
            {"question_id": {"$nin": answered_question_ids}},
            {"_id": 0},
        )
        return [Question.model_validate(doc) for doc in cursor]

    def total_questions(self) -> int:
        return mongo.questions.count_documents({})


class SessionRepository:
    def __init__(self) -> None:
        mongo.sessions.create_index([("session_id", ASCENDING)], unique=True)

    def create(self) -> UserSession:
        session = UserSession(session_id=str(uuid4()))
        mongo.sessions.insert_one(session.model_dump(mode="json"))
        return session

    def get(self, session_id: str) -> UserSession | None:
        doc = mongo.sessions.find_one({"session_id": session_id}, {"_id": 0})
        return UserSession.model_validate(doc) if doc else None

    def save(self, session: UserSession) -> None:
        mongo.sessions.update_one(
            {"session_id": session.session_id},
            {"$set": session.model_dump(mode="json")},
            upsert=True,
        )
