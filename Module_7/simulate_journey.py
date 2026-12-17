from pathlib import Path
import sys

# Ensure project root is importable even when run directly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from Module_1.persona_generator import generate_persona


def simulate_journey(persona, psychology=None):
    psychology = psychology or {}
    behavior = persona.get("behavior", "Convenience Focused")
    budget = persona.get("budget", "medium")
    patience = psychology.get("patience_level", "Medium")

    steps = [
        "Identify the problem",
        "Research potential solutions",
        "Evaluate the options",
        "Make a decision",
        "Implement the solution",
        "Open Application",
        "Search for products/services",
        "View product/service details",
        "Compare options and read reviews",
        "Add to cart or select service",
        "Proceed to checkout",
        "Enter payment and shipping information",
        "Confirm order and complete purchase",
    ]

    if budget == "low":
        idx = steps.index("Compare options and read reviews") + 1
        steps.insert(idx, "Look for discounts, coupons, and promotions")

    if behavior == "Technology Focused":
        idx = steps.index("View product/service details") + 1
        steps.insert(idx, "Check specs, integrations, and speed benchmarks")

    if patience == "Low":
        idx = steps.index("Proceed to checkout")
        steps[idx] = "Proceed to fast/one-tap checkout (low patience for friction)"

    numbered_steps = [f"Step {i}: {step}" for i, step in enumerate(steps, start=1)]
    return [f"Persona: {persona}", *numbered_steps]


def format_journey(persona, psychology=None):
    lines = simulate_journey(persona, psychology=psychology)
    return "\n".join(lines)


if __name__ == "__main__":
    user_persona = generate_persona()
    print(format_journey(user_persona))