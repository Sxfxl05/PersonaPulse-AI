import argparse
from Module_1.persona_generator import generate_persona
from Module_2.generate_behaviour import generate_behaviour
from Module_3.user_memory import UserMemory
from Module_4.generate_psychology import generate_psychology
from Module_5.generate_answers import generate_answer


def run_interview(turns=4, seed=None):
    user = generate_behaviour(generate_persona(seed=seed))
    psychology = generate_psychology(user, seed=seed)
    memory = UserMemory()

    user_id = f"SYN_{user['name'].split('_')[-1]}"
    header = f"[USER | {user_id} - {user['occupation']}, Age {user['age']}]"

    scripted_questions = [
        "What do you think about adding a small convenience fee for faster checkout?",
        "How would that affect whether you complete your purchase?",
        "What if we offered a no-fee option with slightly slower delivery?",
        "Overall, what would make this feel fair to you?",
    ]

    max_turns = min(turns, len(scripted_questions))
    for turn in range(1, max_turns + 1):
        q = scripted_questions[turn - 1]
        print(f"\n--- Turn {turn}/{max_turns} ---")
        print(f"[QUESTIONER]:\n{q}")

        reply = generate_answer(q, user, psychology=psychology, memory=memory)
        memory.set_memory(q, reply)
        print(f"{header}:\n{reply}")

    debrief = memory.summarize_session()
    print("\n--- Interview Debrief ---")
    print(f"Participant: {user_id} ({user['behavior']} | {psychology['price_sensitivity']})")
    print(f"Turns Recorded: {debrief['total_turns']} | Themes: {', '.join(debrief['detected_themes'])}")
    return memory


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Multi-Turn Synthetic User Interview Simulator")
    parser.add_argument("--turns", type=int, default=4, help="Number of interview turns to run (max 4)")
    parser.add_argument("--seed", type=int, default=None, help="Optional random seed for reproducibility")
    args = parser.parse_args()
    run_interview(turns=args.turns, seed=args.seed)
if __name__ == "__main__":
    run_interview(turns=4)