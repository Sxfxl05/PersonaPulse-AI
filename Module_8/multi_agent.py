from pathlib import Path
import sys

# Ensure project root is importable even when run directly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Module_1.persona_generator import generate_multiple_persona, generate_persona
from Module_2.generate_behaviour import generate_behaviour
from Module_3.user_memory import UserMemory
from Module_4.generate_psychology import generate_psychology
from Module_5.generate_answers import generate_answer
from Module_6.feature_testing import test_features
from Module_7.simulate_journey import simulate_journey

DEFAULT_INTERVIEW_QUESTIONS = [
    "What first catches your attention when evaluating a new product?",
    "How would a small checkout convenience fee affect your decision?",
    "What would convince you to recommend this product to others?",
]


def persona_agent(seed=None):
    """Builds a complete user profile with behavior and psychology layers."""
    user = generate_persona(seed=seed)
    user = generate_behaviour(user)
    psychology = generate_psychology(user, seed=seed)
    return user, psychology


def interview_agent(user, psychology, questions=DEFAULT_INTERVIEW_QUESTIONS):
    """Conducts a stateful multi-turn interview backed by UserMemory."""
    memory = UserMemory()
    transcript = []

    for q in questions:
        reply = generate_answer(q, user, psychology=psychology, memory=memory)
        memory.set_memory(q, reply)
        transcript.append({"question": q, "answer": reply})

    return {
        "transcript": transcript,
        "session_summary": memory.summarize_session(),
    }


def product_testing_agent(user, psychology):
    """Evaluates candidate product features against the user's traits."""
    results = test_features(persona=user, psychology=psychology)
    passed = [feat for feat, status in results if status == "Pass"]
    pass_rate = round((len(passed) / len(results)) * 100, 1) if results else 0.0
    return {
        "results": results,
        "passed_count": len(passed),
        "total_features": len(results),
        "pass_rate_pct": pass_rate,
    }


def journey_simulation_agent(user, psychology):
    """Simulates the end-to-end discovery-to-purchase user journey."""
    return simulate_journey(user, psychology=psychology)


def synthesis_agent(user, psychology, testing, journey):
    """Synthesizes cross-agent signals into an actionable product recommendation."""
    pass_rate = testing["pass_rate_pct"]
    if pass_rate >= 70:
        verdict = "High Adoption Fit"
    elif pass_rate >= 45:
        verdict = "Moderate Fit — Optimize Friction Points"
    else:
        verdict = "Low Fit — Revisit Value & Pricing"

    recommendations = []
    if psychology.get("price_sensitivity") == "Price sensitive":
        recommendations.append("Highlight discounts, transparent pricing, or a free trial early.")
    if psychology.get("patience_level") == "Low":
        recommendations.append("Streamline checkout and prioritize fast load times.")
    if not recommendations:
        recommendations.append("Emphasize core utility, reliability, and clear feature comparisons.")

    return {
        "user_id": user.get("name"),
        "segment": f"{user.get('occupation')} ({user.get('behavior')})",
        "verdict": verdict,
        "journey_steps_count": len(journey) - 1,
        "recommendations": recommendations,
    }


def main_orchestrator(seed=None):
    user, psychology = persona_agent(seed=seed)
    interview = interview_agent(user, psychology)
    testing = product_testing_agent(user, psychology)
    journey = journey_simulation_agent(user, psychology)
    executive_summary = synthesis_agent(user, psychology, testing, journey)

    return {
        "persona": user,
        "psychology": psychology,
        "interview": interview,
        "testing": testing,
        "journey": journey,
        "executive_summary": executive_summary,
    }


def run_cohort_orchestrator(count=3, seed=None):
    """Runs the multi-agent simulation across a cohort of synthetic users."""
    base_users = generate_multiple_persona(count, seed=seed)
    reports = []
    for base in base_users:
        user = generate_behaviour(base)
        psychology = generate_psychology(user)
        interview = interview_agent(user, psychology)
        testing = product_testing_agent(user, psychology)
        journey = journey_simulation_agent(user, psychology)
        reports.append(
            {
                "persona": user,
                "psychology": psychology,
                "interview": interview,
                "testing": testing,
                "journey": journey,
                "executive_summary": synthesis_agent(user, psychology, testing, journey),
            }
        )
    return reports


if __name__ == "__main__":
    import pprint

    pprint.pprint(main_orchestrator(seed=42))