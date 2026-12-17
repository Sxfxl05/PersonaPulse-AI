import argparse
from datetime import datetime
from Module_1.persona_generator import generate_persona
from Module_2.generate_behaviour import generate_behaviour
from Module_3.user_memory import UserMemory
from Module_4.generate_psychology import generate_psychology
from Module_5.generate_answers import generate_answer
from Module_6.feature_testing import benchmark_features, test_features
from Module_7.simulate_journey import simulate_journey
from Module_8.multi_agent import run_cohort_orchestrator, synthesis_agent


def run_single_demo(seed=None):
    user = generate_persona(seed=seed)
    user = generate_behaviour(user)
    psychology = generate_psychology(user, seed=seed)

    memory = UserMemory()
    memory.set_memory("What is your shopping budget?", f"Budget tier: {user['budget']}")
    memory.set_memory("What is your main interest?", user["interests"])

    sample_question = "What do you expect from this product?"
    sample_answer = generate_answer(
        sample_question, user, psychology=psychology, memory=memory
    )
    memory.set_memory(sample_question, sample_answer)

    feature_results = test_features(persona=user, psychology=psychology)
    passed = sum(1 for _, status in feature_results if status == "Pass")
    pass_rate = round((passed / len(feature_results)) * 100, 1) if feature_results else 0.0

    journey = simulate_journey(user, psychology=psychology)
    verdict = synthesis_agent(
        user,
        psychology,
        {
            "results": feature_results,
            "passed_count": passed,
            "total_features": len(feature_results),
            "pass_rate_pct": pass_rate,
        },
        journey,
    )

    print("User:", user)
    print("Psychology:", psychology)
    print("Memory:", memory.get_memory())
    print("Sample Answer:", sample_answer)
    print("Feature Test:", feature_results)
    print("Journey Steps:", len(journey) - 1, "| First Action:", journey[1])
    print("Executive Verdict:", verdict["verdict"], "->", verdict["recommendations"])


def run_cohort_demo(count=5, seed=None):
    reports = run_cohort_orchestrator(count=count, seed=seed)
    profiles = [(r["persona"], r["psychology"]) for r in reports]
    feature_ranking = benchmark_features(profiles, seed=seed)

    print(f"=== Cohort Simulation ({count} Synthetic Users | {datetime.now().strftime('%Y-%m-%d')}) ===")
    for r in reports:
        summary = r["executive_summary"]
        print(
            f"- {summary['user_id']} | {summary['segment']} | "
            f"Pass Rate: {r['testing']['pass_rate_pct']}% | Verdict: {summary['verdict']}"
        )

    print("\nFeature Pass Rate Ranking Across Cohort:")
    for feat, pct in feature_ranking.items():
        print(f"  {feat}: {pct}%")


def main():
    parser = argparse.ArgumentParser(description="Synthetic Persona Simulation Runner")
    parser.add_argument("--seed", type=int, default=None, help="Optional random seed for reproducible demos")
    parser.add_argument("--cohort", type=int, default=0, help="Run a multi-user cohort benchmark of N users")
    args = parser.parse_args()

    if args.cohort > 0:
        run_cohort_demo(count=args.cohort, seed=args.seed)
    else:
        run_single_demo(seed=args.seed)


if __name__ == "__main__":
    main()