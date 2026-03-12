from app.repositories import QuestionRepository
from app.seed_data import QUESTIONS


def main() -> None:
    repo = QuestionRepository()
    repo.upsert_many(QUESTIONS)
    print(f"Seeded {len(QUESTIONS)} questions.")


if __name__ == "__main__":
    main()
