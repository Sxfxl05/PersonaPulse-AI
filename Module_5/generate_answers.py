from Module_1.persona_generator import generate_persona
from Module_2.generate_behaviour import generate_behaviour

BEHAVIOR_RESPONSES = {
    "Price Conscious": (
        "As a price-conscious shopper, I look for clear pricing, discounts, "
        "and strong value for money before committing."
    ),
    "Technology Focused": (
        "As a tech-focused user, I care most about smart features, speed, "
        "and a smooth, reliable digital experience."
    ),
    "Value Focused": (
        "As a value-focused buyer, I evaluate how well a feature saves time, "
        "improves ROI, and delivers practical utility."
    ),
    "Value Education": (
        "I appreciate transparent information, clear comparisons, and practical "
        "benefits that help me make an informed choice."
    ),
    "Family Oriented": (
        "I prioritize reliability, safety, ease of use, and features that work "
        "well for everyday household needs."
    ),
}

TOPIC_ANGLES = {
    "pricing": "On cost and fees, hidden charges make me hesitate fast.",
    "speed": "On speed and workflow, delays or extra steps quickly test my patience.",
    "trust": "On fairness and trust, I want clear rules with zero catches.",
    "comparison": "When comparing options, clear trade-offs decide what I pick.",
}


def _detect_topic_angle(question):
    q = (question or "").lower()
    if any(w in q for w in ("price", "fee", "cost", "budget", "discount", "pay", "purchase")):
        return TOPIC_ANGLES["pricing"]
    if any(w in q for w in ("fast", "slow", "speed", "delivery", "checkout", "perform", "time")):
        return TOPIC_ANGLES["speed"]
    if any(w in q for w in ("fair", "trust", "safe", "reliable", "honest")):
        return TOPIC_ANGLES["trust"]
    if any(w in q for w in ("compare", "competitor", "feature", "option", "alternative")):
        return TOPIC_ANGLES["comparison"]
    return ""


def _get_recalled_item(memory, question):
    if not memory:
        return None
    if hasattr(memory, "recall_relevant"):
        return memory.recall_relevant(question)
    items = memory.get_memory()
    return items[-1] if items else None


def generate_answer(question, persona, psychology=None, memory=None):
    behavior = persona.get("behavior", "Convenience Focused")
    base_response = BEHAVIOR_RESPONSES.get(
        behavior,
        "I prefer a simple, straightforward, and convenient experience.",
    )

    topic_line = _detect_topic_angle(question)

    extras = []
    if psychology:
        style = psychology.get("decision_making_style")
        sensitivity = psychology.get("price_sensitivity")
        bias = psychology.get("cognitive_bias")
        patience = psychology.get("patience_level")
        if style:
            extras.append(f"my {style.lower()} approach")
        if sensitivity:
            extras.append(f"being {sensitivity.lower()}")
        if patience == "Low":
            extras.append("low patience for friction")
        if bias:
            extras.append(f"leaning toward {bias.lower()}")

    memory_note = ""
    recalled = _get_recalled_item(memory, question)
    if recalled:
        recent_q, recent_a = recalled
        memory_note = f" (Keeping in mind earlier note on '{recent_q}': {recent_a})"

    detail_str = f" Given {', '.join(extras)}," if extras else ""
    topic_part = f" {topic_line}" if topic_line else ""
    return (
        f"[{persona.get('name', 'User')} | {behavior}] Q: {question} ->"
        f"{detail_str} {base_response}{topic_part}{memory_note}"
    )


if __name__ == "__main__":
    user = generate_behaviour(generate_persona())
    questions = [
        "What are the key features of the product?",
        "How does the product perform under typical usage scenarios?",
        "What is the expected return on investment for this product?",
        "How does the product compare to its competitors?",
        "What is the user experience like when using this product?",
    ]
    for q in questions:
        print(generate_answer(q, user))