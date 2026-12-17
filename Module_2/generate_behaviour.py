from pathlib import Path
import sys

# Ensure project root is importable even when run directly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Module_1.persona_generator import generate_persona

OCCUPATION_BEHAVIOR_MAP = {
    "Student": "Price Conscious",
    "Software Engineer": "Technology Focused",
    "Business Owner": "Value Focused",
    "Teacher": "Value Education",
    "Homemaker": "Family Oriented",
}

BEHAVIOR_DRIVERS = {
    "Price Conscious": ["discounts", "low_entry_cost", "deals"],
    "Technology Focused": ["speed", "modern_ux", "smart_features"],
    "Value Focused": ["roi", "time_saved", "long_term_worth"],
    "Value Education": ["clarity", "practical_benefit", "trust"],
    "Family Oriented": ["safety", "household_fit", "reliability"],
    "Convenience Focused": ["simplicity", "zero_friction", "availability"],
}


def _derive_buying_style(persona):
    budget = persona.get("budget", "medium")
    age = persona.get("age", 30)

    if budget == "low":
        return "Deal & Essential Seeker"
    if budget == "high" and age <= 32:
        return "Fast & Trend-Driven Adopter"
    if budget == "high":
        return "Quality & Long-Term Planner"
    return "Balanced Evaluator"


def generate_behaviour(persona, copy_persona=False):
    target = dict(persona) if copy_persona else persona
    occupation = target.get("occupation")
    behavior = OCCUPATION_BEHAVIOR_MAP.get(occupation, "Convenience Focused")

    target["behavior"] = behavior
    target["buying_style"] = _derive_buying_style(target)
    target["shopping_drivers"] = BEHAVIOR_DRIVERS.get(
        behavior, BEHAVIOR_DRIVERS["Convenience Focused"]
    )
    return target


if __name__ == "__main__":
    sample_user = generate_persona()
    print(generate_behaviour(sample_user))