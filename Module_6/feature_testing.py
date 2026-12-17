import random

FEATURES = [
    "User-friendly interface",
    "Fast loading times",
    "Free trial period",
    "Cashback rewards",
    "Intuitive navigation",
    "Responsive design",
    "Robust search functionality",
]

# Positive and negative affinity weights by user attribute
FEATURE_WEIGHTS = {
    "Cashback rewards": {
        "behavior": {"Price Conscious": 0.25, "Technology Focused": -0.05},
        "price_sensitivity": {"Price sensitive": 0.20, "Price indifferent": -0.10},
        "budget": {"low": 0.15, "high": -0.08},
    },
    "Free trial period": {
        "behavior": {"Price Conscious": 0.20, "Value Education": 0.15},
        "price_sensitivity": {"Price sensitive": 0.20, "Price indifferent": -0.05},
    },
    "Fast loading times": {
        "behavior": {"Technology Focused": 0.25},
        "interests": {"technology": 0.15},
        "patience_level": {"Low": 0.12},
    },
    "Robust search functionality": {
        "behavior": {"Technology Focused": 0.20, "Value Focused": 0.15},
        "interests": {"technology": 0.15},
    },
    "User-friendly interface": {
        "behavior": {"Convenience Focused": 0.20, "Family Oriented": 0.15},
        "patience_level": {"Low": 0.08},
    },
    "Intuitive navigation": {
        "behavior": {"Convenience Focused": 0.15, "Family Oriented": 0.15},
    },
    "Responsive design": {
        "behavior": {"Convenience Focused": 0.15, "Technology Focused": 0.10},
        "interests": {"shopping": 0.10},
    },
}


def calculate_feature_score(feature, persona=None, psychology=None):
    """Engineers a bounded [0.1, 0.9] pass probability from user and psychology traits."""
    score = 0.45
    weights = FEATURE_WEIGHTS.get(feature, {})

    persona = persona or {}
    psychology = psychology or {}

    score += weights.get("behavior", {}).get(persona.get("behavior"), 0.0)
    score += weights.get("interests", {}).get(persona.get("interests"), 0.0)
    score += weights.get("budget", {}).get(persona.get("budget"), 0.0)
    score += weights.get("price_sensitivity", {}).get(
        psychology.get("price_sensitivity"), 0.0
    )
    score += weights.get("patience_level", {}).get(
        psychology.get("patience_level"), 0.0
    )

    return round(max(0.1, min(0.9, score)), 2)


def test_features(features=FEATURES, persona=None, psychology=None, rng=None):
    roller = rng if rng is not None else random
    results = []
    for feature in features:
        prob = calculate_feature_score(feature, persona=persona, psychology=psychology)
        outcome = "Pass" if roller.random() < prob else "Fail"
        results.append((feature, outcome))
    return results


def evaluate_feature_details(features=FEATURES, persona=None, psychology=None, rng=None):
    """Returns detailed pass/fail outcomes along with engineered probability."""
    roller = rng if rng is not None else random
    detailed = []
    for feature in features:
        prob = calculate_feature_score(feature, persona=persona, psychology=psychology)
        outcome = "Pass" if roller.random() < prob else "Fail"
        detailed.append(
            {
                "feature": feature,
                "probability": prob,
                "outcome": outcome,
            }
        )
    return detailed


def benchmark_features(profiles, features=FEATURES, seed=None):
    """Computes pass percentage across a list of (persona, psychology) or persona dicts."""
    if not profiles:
        return {}

    roller = random.Random(seed) if seed is not None else random
    pass_counts = {f: 0 for f in features}

    for entry in profiles:
        if isinstance(entry, tuple) and len(entry) == 2:
            persona, psychology = entry
        else:
            persona, psychology = entry, None

        for feature, outcome in test_features(
            features=features, persona=persona, psychology=psychology, rng=roller
        ):
            if outcome == "Pass":
                pass_counts[feature] += 1

    total = len(profiles)
    ranked = {
        feat: round((count / total) * 100, 1)
        for feat, count in sorted(
            pass_counts.items(), key=lambda item: item[1], reverse=True
        )
    }
    return ranked


if __name__ == "__main__":
    print("Standard test_features:", test_features())
    print(
        "Detailed check:",
        evaluate_feature_details(
            persona={"behavior": "Price Conscious", "interests": "shopping", "budget": "low"},
            psychology={"price_sensitivity": "Price sensitive", "patience_level": "Low"},
        ),
    )