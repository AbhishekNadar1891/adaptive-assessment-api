from collections import Counter

from openai import OpenAI

from app.config import get_settings
from app.models import StudyPlanResponse, UserSession


def build_context(session: UserSession) -> dict:
    missed_topics = [response.topic for response in session.responses if not response.is_correct]
    difficulty_reached = max((response.difficulty for response in session.responses), default=0.0)
    return {
        "ability_score": round(session.ability_score, 3),
        "questions_answered": len(session.responses),
        "missed_topics": dict(Counter(missed_topics)),
        "difficulty_reached": difficulty_reached,
    }


def generate_study_plan(session: UserSession) -> StudyPlanResponse:
    settings = get_settings()
    context = build_context(session)

    if not settings.openai_api_key:
        fallback = _fallback_plan(context)
        return StudyPlanResponse(
            session_id=session.session_id,
            provider="rule-based-fallback",
            study_plan=fallback,
            context=context,
        )

    client = OpenAI(api_key=settings.openai_api_key)
    prompt = (
        "You are an academic coach. Create exactly three concise study steps for a GRE learner. "
        "Use the performance context and focus on weak topics first.\n"
        f"Context: {context}"
    )
    response = client.responses.create(
        model=settings.openai_model,
        input=prompt,
    )
    text = response.output_text.strip()
    steps = [line.lstrip("-0123456789. ").strip() for line in text.splitlines() if line.strip()]
    study_plan = steps[:3] if steps else _fallback_plan(context)
    return StudyPlanResponse(
        session_id=session.session_id,
        provider=f"openai:{settings.openai_model}",
        study_plan=study_plan,
        context=context,
    )


def _fallback_plan(context: dict) -> list[str]:
    missed_topics = context.get("missed_topics") or {}
    weakest_topics = list(missed_topics)[:2] or ["mixed practice"]
    first_topic = weakest_topics[0]
    second_topic = weakest_topics[1] if len(weakest_topics) > 1 else weakest_topics[0]
    return [
        f"Review core concepts in {first_topic} and write short notes on the mistakes you made.",
        f"Complete a timed drill focused on {second_topic} at difficulty near {round(context['difficulty_reached'], 2)}.",
        "Finish with a mixed set of 5 questions and record why each wrong answer looked tempting.",
    ]
