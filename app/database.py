import mongomock
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

from app.config import get_settings


class MongoContext:
    def __init__(self) -> None:
        settings = get_settings()
        if settings.use_mock_db:
            self.client = mongomock.MongoClient()
        else:
            self.client = MongoClient(settings.mongodb_uri)
        self.db: Database = self.client[settings.mongodb_db]

    @property
    def questions(self) -> Collection:
        return self.db["questions"]

    @property
    def sessions(self) -> Collection:
        return self.db["user_sessions"]


mongo = MongoContext()
