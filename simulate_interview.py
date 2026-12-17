import random


def _get_behavior(persona):
    return persona.get("behavior") or persona.get("behaviour") or "Convenience Focused"


def simulate_interview(persona, questions):
    behavior = _get_behavior(persona)
    interests = persona.get("interests", "general topics")
    budget = persona.get("budget", "medium")
    age = persona.get("age", "unknown")
    occupation = persona.get("occupation", "professional")

    responses = {}
    for question in questions:
        q_lower = question.lower()
        if any(k in q_lower for k in ("age", "old")):
            responses[question] = f"I'm {age} years old."
        elif any(k in q_lower for k in ("occupation", "job", "work", "role", "do")):
            responses[question] = f"I work as a {occupation}."
        elif any(k in q_lower for k in ("interest", "like", "enjoy", "hobby")):
            responses[question] = f"My main interest is {interests}."
        elif any(k in q_lower for k in ("budget", "price", "cost", "spend", "afford")):
            responses[question] = f"My budget is {budget}, so I weigh cost carefully."
        else:
            responses[question] = (
                f"As someone who is {behavior.lower()} and into {interests}, "
                f"I look for clear value and an easy experience."
            )

    return responses


def simulate_product_testing(persona, features, seed=None):
    rng = random.Random(seed) if seed is not None else random
    behavior = _get_behavior(persona)
    interests = persona.get("interests", "")
    interest_list = interests if isinstance(interests, list) else [interests]

    high_affinity = (
        behavior in {"excited", "Technology Focused", "Value Focused"}
        or any(item in {"technology", "shopping"} for item in interest_list)
    )

    results = {}
    for feature in features:
        if high_affinity:
            rating = rng.randint(4, 5)
            results[feature] = f"Liked - Rating: {rating}"
        else:
            rating = rng.randint(1, 3)
            results[feature] = f"Mixed/Low Fit - Rating: {rating}"
    return results


def simulate_journey(persona, seed=None):
    rng = random.Random(seed) if seed is not None else random
    behavior = _get_behavior(persona)
    budget = persona.get("budget", "medium")

    journey_steps = [
        ("Visited homepage", 0.90),
        ("Browsed products", 0.78),
        ("Added product to cart", 0.62),
        ("Proceeded to checkout", 0.48),
        ("Completed purchase", 0.36),
    ]

    bonus = 0.0
    if behavior in {"excited", "Technology Focused", "Value Focused"}:
        bonus += 0.22
    if budget == "high":
        bonus += 0.12
    elif budget == "low":
        bonus -= 0.14

    journey_results = {}
    for step, base_prob in journey_steps:
        prob = max(0.10, min(0.95, base_prob + bonus))
        journey_results[step] = (
            "Completed successfully" if rng.random() < prob else "Abandoned"
        )
    return journey_results


if __name__ == "__main__":
    sample = {
        "age": 22,
        "occupation": "Student",
        "interests": "technology",
        "budget": "low",
        "behavior": "Price Conscious",
    }
    qs = [
        "What is your age?",
        "What is your occupation?",
        "What are your interests?",
        "What is your budget?",
        "Would you try a new app?",
    ]
    print("Interview:", simulate_interview(sample, qs))
    print("Testing:", simulate_product_testing(sample, ["Fast checkout", "Cashback"], seed=42))
    print("Journey:", simulate_journey(sample, seed=42))