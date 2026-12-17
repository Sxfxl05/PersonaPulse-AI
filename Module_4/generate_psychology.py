import random

PERSONALITY_TO_DECISION = {
    "Analytical": (["Rational", "Intuitive", "Impulsive"], [0.70, 0.20, 0.10]),
    "Introverted": (["Rational", "Intuitive", "Impulsive"], [0.55, 0.30, 0.15]),
    "Extroverted": (["Rational", "Intuitive", "Impulsive"], [0.25, 0.40, 0.35]),
    "Creative": (["Rational", "Intuitive", "Impulsive"], [0.20, 0.50, 0.30]),
    "Empathetic": (["Rational", "Intuitive", "Impulsive"], [0.35, 0.50, 0.15]),
}

BUDGET_TO_PRICE_SENSITIVITY = {
    "low": (["Price sensitive", "Price indifferent"], [0.85, 0.15]),
    "medium": (["Price sensitive", "Price indifferent"], [0.55, 0.45]),
    "high": (["Price sensitive", "Price indifferent"], [0.20, 0.80]),
}

DECISION_TO_BIAS = {
    "Rational": ["Loss aversion", "Feature-comparison anchoring"],
    "Intuitive": ["Social proof seeker", "Brand familiarity bias"],
    "Impulsive": ["Scarcity & FOMO trigger", "Instant-gratification bias"],
}


def generate_psychology(persona=None, seed=None):
    rng = random.Random(seed) if seed is not None else random
    persona = persona or {}

    personality_traits = [
        "Introverted",
        "Extroverted",
        "Analytical",
        "Creative",
        "Empathetic",
    ]
    cognitive_styles = ["Visual", "Auditory", "Kinesthetic"]

    personality = rng.choice(personality_traits)
    cognitive = rng.choice(cognitive_styles)

    decision_choices, decision_weights = PERSONALITY_TO_DECISION[personality]
    decision = rng.choices(decision_choices, weights=decision_weights, k=1)[0]

    budget = persona.get("budget")
    if budget in BUDGET_TO_PRICE_SENSITIVITY:
        ps_choices, ps_weights = BUDGET_TO_PRICE_SENSITIVITY[budget]
        price_sensitivity = rng.choices(ps_choices, weights=ps_weights, k=1)[0]
    else:
        price_sensitivity = rng.choice(["Price sensitive", "Price indifferent"])

    trust_threshold = (
        "High skepticism"
        if personality == "Analytical" or price_sensitivity == "Price sensitive"
        else rng.choice(["Moderate", "Quick to trust"])
    )
    patience_level = (
        "Low"
        if decision == "Impulsive" or persona.get("behavior") == "Technology Focused"
        else rng.choice(["Medium", "High"])
    )
    cognitive_bias = rng.choice(DECISION_TO_BIAS[decision])

    return {
        "personality_trait": personality,
        "cognitive_style": cognitive,
        "decision_making_style": decision,
        "price_sensitivity": price_sensitivity,
        "trust_threshold": trust_threshold,
        "patience_level": patience_level,
        "cognitive_bias": cognitive_bias,
    }


if __name__ == "__main__":
    print("Default:", generate_psychology())
    print(
        "Persona-aware:",
        generate_psychology({"budget": "low", "behavior": "Price Conscious"}),
    )