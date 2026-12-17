import random

OCCUPATION_CONFIG = {
    "Student": {
        "age": (18, 25),
        "budget": (["low", "medium", "high"], [0.65, 0.30, 0.05]),
        "interests": (
            ["technology", "education", "shopping", "finance", "healthcare"],
            [0.35, 0.30, 0.20, 0.10, 0.05],
        ),
        "tension": "Stretching a tight budget while keeping up with peers",
    },
    "Software Engineer": {
        "age": (22, 48),
        "budget": (["low", "medium", "high"], [0.10, 0.45, 0.45]),
        "interests": (
            ["technology", "finance", "shopping", "healthcare", "education"],
            [0.45, 0.25, 0.15, 0.08, 0.07],
        ),
        "tension": "High willingness to pay, low patience for clunky UX",
    },
    "Business Owner": {
        "age": (26, 60),
        "budget": (["low", "medium", "high"], [0.08, 0.32, 0.60]),
        "interests": (
            ["finance", "technology", "shopping", "healthcare", "education"],
            [0.40, 0.25, 0.15, 0.10, 0.10],
        ),
        "tension": "Focused on ROI and time saved over flashy extras",
    },
    "Teacher": {
        "age": (24, 60),
        "budget": (["low", "medium", "high"], [0.25, 0.55, 0.20]),
        "interests": (
            ["education", "healthcare", "shopping", "finance", "technology"],
            [0.45, 0.20, 0.15, 0.10, 0.10],
        ),
        "tension": "Values clear practical benefit and steady reliability",
    },
    "Homemaker": {
        "age": (24, 60),
        "budget": (["low", "medium", "high"], [0.25, 0.55, 0.20]),
        "interests": (
            ["shopping", "healthcare", "education", "finance", "technology"],
            [0.38, 0.27, 0.15, 0.12, 0.08],
        ),
        "tension": "Balancing household needs, safety, and everyday value",
    },
}


def generate_persona(seed=None, user_num=None):
    rng = random.Random(seed) if seed is not None else random
    occupations = list(OCCUPATION_CONFIG.keys())
    occupation = rng.choice(occupations)
    cfg = OCCUPATION_CONFIG[occupation]

    min_age, max_age = cfg["age"]
    budgets, budget_weights = cfg["budget"]
    interests, interest_weights = cfg["interests"]
    num = user_num if user_num is not None else rng.randint(100, 999)

    return {
        "name": f"user_{num}",
        "age": rng.randint(min_age, max_age),
        "occupation": occupation,
        "interests": rng.choices(interests, weights=interest_weights, k=1)[0],
        "budget": rng.choices(budgets, weights=budget_weights, k=1)[0],
        "life_tension": cfg["tension"],
    }


def generate_multiple_persona(count, seed=None):
    rng = random.Random(seed) if seed is not None else random
    pool_size = min(max(count, 0), 900)
    unique_nums = rng.sample(range(100, 1000), k=pool_size)
    return [generate_persona(user_num=num) for num in unique_nums]


if __name__ == "__main__":
    print(generate_persona())
    print(generate_multiple_persona(3))