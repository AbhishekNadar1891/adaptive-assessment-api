# AI-Driven Adaptive Diagnostic Engine

This project implements the assignment prototype as a FastAPI service backed by MongoDB. It seeds GRE-style questions, runs a 1D adaptive assessment, updates learner ability after every answer using a lightweight IRT-style step, and can generate a personalized three-step study plan.

## Stack

- Python + FastAPI
- MongoDB via `pymongo`
- Optional OpenAI integration for study-plan generation

## How to Run

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Start MongoDB locally or point `MONGODB_URI` to MongoDB Atlas.

3. Copy `.env.example` to `.env` and update values as needed.

For local verification without a running MongoDB server, set `USE_MOCK_DB=true` in `.env`. That mode uses an in-memory mock database and is intended for development/tests only.

4. Seed the question bank:

```powershell
python seed_questions.py
```

5. Start the API:

```powershell
uvicorn app.main:app --reload
```

## Adaptive Algorithm

The engine begins each learner at `ability_score = 0.5`.

- Question selection: the next question is chosen from unanswered items whose difficulty is closest to the learner's current target difficulty.
- Directionality: after a correct answer, the target difficulty increases slightly; after an incorrect answer, it decreases.
- IRT-style update: after every response, the engine computes an expected success probability using a 1-parameter logistic style curve:

```text
P(correct) = 1 / (1 + exp(-5 * (ability - difficulty)))
```

Then the ability is updated with:

```text
new_ability = old_ability + learning_rate * (observed - expected)
```

This keeps the update mathematically grounded instead of jumping to arbitrary difficulty buckets.

## API Endpoints

- `GET /health`
- `POST /seed`
- `POST /sessions`
- `GET /sessions/{session_id}`
- `GET /sessions/{session_id}/next-question`
- `POST /sessions/{session_id}/questions/{question_id}/answer`
- `POST /sessions/{session_id}/study-plan`

## Example Flow

1. `POST /seed`
2. `POST /sessions`
3. `GET /sessions/{session_id}/next-question`
4. `POST /sessions/{session_id}/questions/{question_id}/answer`
5. Repeat steps 3 and 4 until the session reaches `completed`
6. `POST /sessions/{session_id}/study-plan`

## AI Log

- Used AI assistance to accelerate project scaffolding, data generation for GRE-style questions, and the first pass on the adaptive algorithm structure.
- The main manual work was validating the IRT-style update logic, tightening the repository boundaries, and making the API flow coherent for a live coding assignment.
- The remaining challenge AI did not solve automatically was environment realism: the code assumes a running MongoDB instance and an optional OpenAI API key, which must be supplied externally for full end-to-end execution.

## Notes

- The `/study-plan` endpoint falls back to a rule-based plan when `OPENAI_API_KEY` is not set.
- The question seed currently includes 24 GRE-style questions across algebra, geometry, statistics, reading comprehension, quantitative comparison, and vocabulary.
