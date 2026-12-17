from datetime import datetime, timezone
from io import BytesIO
import base64
import hashlib
import json
import os
from pathlib import Path
import random
import re
import time
import urllib.request
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except ImportError:
    pass

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from google import genai
    from google.genai import types
    GEMINI_SDK_AVAILABLE = True
except ImportError:
    genai = None
    types = None
    GEMINI_SDK_AVAILABLE = False

# =============================================================================
# DIRECT IMPORTS FROM YOUR EXISTING BACKEND MODULES (MODULES 1–9)
# =============================================================================
from Module_1.persona_generator import generate_multiple_persona, generate_persona
from Module_2.generate_behaviour import generate_behaviour
from Module_3.user_memory import UserMemory
from Module_4.generate_psychology import generate_psychology
from Module_5.generate_answers import generate_answer
from Module_6.feature_testing import (
    FEATURES,
    benchmark_features,
    evaluate_feature_details,
)
from Module_7.simulate_journey import simulate_journey

try:
    from Module_8.orchestrator import run_cohort_orchestrator, synthesis_agent
except ImportError:
    synthesis_agent = None
    run_cohort_orchestrator = None

try:
    from Module_9.feedback_analysis import DEFAULT_FEEDBACK, analyze_feedback
except ImportError:
    DEFAULT_FEEDBACK = [
        {"user": "User1", "feedback": "I love the new interface, it's very intuitive and user-friendly.", "feature": "Free delivery", "rating": 5},
        {"user": "User2", "feedback": "The app is too slow and crashes frequently.", "feature": "Fast loading times", "rating": 2},
        {"user": "User3", "feedback": "I appreciate the cashback rewards, but the process is confusing.", "feature": "Cashback rewards", "rating": 3},
        {"user": "User4", "feedback": "The search functionality is robust and helps me find products quickly.", "feature": "Robust search functionality", "rating": 4},
        {"user": "User5", "feedback": "The navigation is intuitive, but I wish there were more customization options.", "feature": "Intitive navigation", "rating": 4},
    ]
    analyze_feedback = None


# =============================================================================
# PAGE CONFIGURATION & NEON GREENISH-BLUE 3D THEME CSS
# =============================================================================
st.set_page_config(
    page_title="PersonaPulse AI • Multi-Agent Simulation Studio",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --neon-mint: #00f5d4;
        --neon-cyan: #00bbf9;
        --neon-teal: #059669;
        --bg-abyss: #020c12;
        --bg-surface: rgba(4, 24, 34, 0.78);
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Deep Neon Greenish-Blue Ambient Canvas */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 12% 10%, rgba(0, 245, 212, 0.16), transparent 36%),
            radial-gradient(circle at 88% 18%, rgba(0, 187, 249, 0.18), transparent 40%),
            radial-gradient(circle at 50% 92%, rgba(0, 245, 212, 0.10), transparent 45%),
            linear-gradient(145deg, #020b10 0%, #031922 50%, #020f17 100%);
        color: #f0fdfa;
    }

    /* High-Contrast Global Typography Overrides for Streamlit Widgets */
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] span,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div {
        color: #e6fffb;
    }

    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] h4,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4 {
        color: #ffffff !important;
        text-shadow: 0 2px 10px rgba(0, 245, 212, 0.18);
    }

    [data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #99f6e4 !important;
    }

    /* Metric Card Numbers & Labels */
    [data-testid="stMetricLabel"] p,
    [data-testid="stMetricLabel"] label {
        color: #7dd3fc !important;
        font-weight: 600 !important;
        letter-spacing: 0.02em;
    }

    [data-testid="stMetricValue"] div {
        color: #ffffff !important;
        font-weight: 800 !important;
        text-shadow: 0 0 14px rgba(0, 245, 212, 0.28);
    }

    /* Tabs Bar High-Contrast Styling */
    button[data-baseweb="tab"] p,
    button[data-baseweb="tab"] span {
        color: #a5f3fc !important;
        font-weight: 600 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] p,
    button[data-baseweb="tab"][aria-selected="true"] span {
        color: #00f5d4 !important;
        font-weight: 700 !important;
    }

    /* Widget Labels */
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {
        color: #ccfbf1 !important;
        font-weight: 600 !important;
    }

    /* Dark Neon Inputs */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    input {
        background-color: #041e29 !important;
        color: #ffffff !important;
        border-color: rgba(0, 245, 212, 0.4) !important;
    }

    /* Secondary Buttons */
    button[kind="secondary"] {
        background-color: rgba(4, 30, 41, 0.9) !important;
        color: #e6fffb !important;
        border: 1px solid rgba(0, 245, 212, 0.45) !important;
    }

    button[kind="secondary"]:hover {
        border-color: #00f5d4 !important;
        color: #00f5d4 !important;
    }

    /* Expander Headers */
    [data-testid="stExpander"],
    details[data-testid="stExpander"] {
        background-color: rgba(4, 24, 34, 0.85) !important;
        border: 1px solid rgba(0, 245, 212, 0.35) !important;
        border-radius: 0.75rem !important;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] > summary,
    details summary {
        background-color: #041e29 !important;
        color: #00f5d4 !important;
        border-radius: 0.75rem !important;
    }

    [data-testid="stExpander"] summary p,
    [data-testid="stExpander"] summary span,
    details summary p,
    details summary span {
        color: #00f5d4 !important;
        font-weight: 600 !important;
    }

    [data-testid="stHeader"] {
        background: rgba(2, 11, 16, 0.65);
        backdrop-filter: blur(12px);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #03151e 0%, #020d14 100%);
        border-right: 1px solid rgba(0, 245, 212, 0.25);
    }

    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2.5rem;
        max-width: 1380px;
        perspective: 1400px;
    }

    /* 3D Executive Glass Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, rgba(0, 245, 212, 0.15) 0%, rgba(3, 25, 34, 0.88) 52%, rgba(0, 187, 249, 0.18) 100%);
        border: 1px solid rgba(0, 245, 212, 0.45);
        border-radius: 1.15rem;
        padding: 1.35rem 1.6rem;
        margin-bottom: 1.25rem;
        box-shadow:
            0 18px 40px rgba(0, 0, 0, 0.55),
            0 0 28px rgba(0, 245, 212, 0.14),
            inset 0 1px 0 rgba(255, 255, 255, 0.14);
        transform-style: preserve-3d;
        transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.35s ease;
    }

    .hero-banner:hover {
        transform: translateY(-4px) rotateX(1.2deg);
        box-shadow:
            0 24px 48px rgba(0, 0, 0, 0.65),
            0 0 38px rgba(0, 245, 212, 0.26),
            inset 0 1px 0 rgba(255, 255, 255, 0.22);
    }

    .avatar-circle {
        width: 56px;
        height: 56px;
        border-radius: 16px;
        background: linear-gradient(135deg, #00f5d4, #00bbf9);
        color: #021219;
        font-weight: 800;
        font-size: 1.18rem;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow:
            0 10px 24px rgba(0, 245, 212, 0.38),
            inset 0 2px 4px rgba(255, 255, 255, 0.55);
        transform: translateZ(18px);
        flex-shrink: 0;
    }

    .pill-tag {
        display: inline-block;
        padding: 0.24rem 0.68rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-top: 0.35rem;
        border: 1px solid rgba(0, 245, 212, 0.32);
        background: rgba(4, 28, 38, 0.85);
        color: #ccfbf1;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.25);
    }

    .pill-cyan {
        border-color: rgba(0, 187, 249, 0.52);
        background: rgba(0, 187, 249, 0.18);
        color: #7dd3fc;
    }

    .pill-mint {
        border-color: rgba(0, 245, 212, 0.55);
        background: rgba(0, 245, 212, 0.18);
        color: #5eead4;
    }

    .pill-amber {
        border-color: rgba(45, 212, 191, 0.5);
        background: rgba(13, 148, 136, 0.22);
        color: #99f6e4;
    }

    .pill-purple {
        border-color: rgba(56, 189, 248, 0.5);
        background: rgba(2, 132, 199, 0.22);
        color: #bae6fd;
    }

    /* 3D Elevated Metric Cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(160deg, rgba(6, 36, 48, 0.82), rgba(2, 17, 24, 0.92));
        border: 1px solid rgba(0, 245, 212, 0.32);
        padding: 1rem 1.15rem;
        border-radius: 1rem;
        box-shadow:
            0 12px 26px rgba(0, 0, 0, 0.45),
            0 0 18px rgba(0, 187, 249, 0.12),
            inset 0 1px 0 rgba(0, 245, 212, 0.25);
        transition: transform 0.28s ease, border-color 0.28s ease, box-shadow 0.28s ease;
    }

    div[data-testid="stMetric"]:hover {
        transform: translateY(-5px) scale(1.015);
        border-color: #00f5d4;
        box-shadow:
            0 18px 34px rgba(0, 0, 0, 0.58),
            0 0 26px rgba(0, 245, 212, 0.24);
    }

    /* 3D Glass Module Cards */
    .glass-card {
        background: linear-gradient(165deg, rgba(5, 32, 43, 0.85), rgba(2, 16, 23, 0.92));
        border: 1px solid rgba(0, 187, 249, 0.34);
        border-radius: 1rem;
        padding: 1.15rem 1.25rem;
        margin-bottom: 0.9rem;
        box-shadow:
            0 14px 30px rgba(0, 0, 0, 0.45),
            inset 0 1px 0 rgba(0, 245, 212, 0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
    }

    .glass-card:hover {
        transform: translateY(-4px) rotateX(1.5deg);
        border-color: #00f5d4;
        box-shadow:
            0 20px 38px rgba(0, 0, 0, 0.58),
            0 0 24px rgba(0, 245, 212, 0.18);
    }

    .step-card {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.68rem 0.95rem;
        border-radius: 0.8rem;
        margin-bottom: 0.5rem;
        border: 1px solid rgba(0, 187, 249, 0.25);
        background: rgba(4, 24, 34, 0.72);
        font-size: 0.86rem;
        box-shadow: 0 6px 14px rgba(0, 0, 0, 0.28);
        transition: transform 0.22s ease, border-color 0.22s ease;
    }

    .step-card:hover {
        transform: translateX(5px);
        border-color: rgba(0, 245, 212, 0.55);
    }

    .step-friction {
        border-color: rgba(244, 63, 94, 0.55);
        background: rgba(244, 63, 94, 0.12);
    }

    .step-boost {
        border-color: rgba(0, 245, 212, 0.55);
        background: rgba(0, 245, 212, 0.12);
    }

    .agent-pill {
        border-radius: 0.8rem;
        padding: 0.6rem 0.9rem;
        border: 1px solid rgba(0, 245, 212, 0.38);
        background: linear-gradient(90deg, rgba(0, 245, 212, 0.12), rgba(0, 187, 249, 0.10));
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.48rem;
        box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease;
    }

    .agent-pill:hover {
        transform: translateX(4px);
    }

    /* Neon Button Polish */
    button[kind="primary"] {
        background: linear-gradient(135deg, #00f5d4 0%, #00bbf9 100%) !important;
        color: #021219 !important;
        font-weight: 700 !important;
        border: none !important;
        box-shadow: 0 8px 22px rgba(0, 245, 212, 0.32) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# CONSTANTS & REALISTIC ENRICHMENT HELPERS
# =============================================================================
FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Priya", "Vikram", "Neha", "Kabir", "Meera",
    "Arjun", "Diya", "Siddharth", "Kavya", "Aditya", "Ishita", "Dev", "Nandini",
    "Maya", "Liam", "Noah", "Elena", "Ethan", "Sophia", "Lucas", "Aria",
]

LAST_NAMES = [
    "Sharma", "Patel", "Verma", "Nair", "Mehta", "Reddy", "Kapoor", "Iyer",
    "Joshi", "Malhotra", "Kulkarni", "Gupta", "Bhatia", "Sen", "Rao", "Das",
    "Chen", "Carter", "Bennett", "Kim", "Rivera", "Brooks", "Hayes", "Singh",
]

LIFE_TENSIONS = {
    "Student": "Stretching a tight monthly budget while keeping up with campus peers",
    "Software Engineer": "High willingness to pay, zero patience for laggy or bloated UX",
    "Business Owner": "Focused strictly on measurable ROI and saving operational time",
    "Teacher": "Values clear practical benefit, fairness, and steady reliability",
    "Homemaker": "Balancing household needs, safety, and everyday family value",
}

SCRIPTED_QUESTIONS = [
    "What do you think about adding a small convenience fee for faster checkout?",
    "How would that affect whether you complete your purchase?",
    "What if we offered a no-fee option with slightly slower delivery?",
    "Overall, what would make this feel fair to you?",
]

EXPERIMENT_FILE = Path("experiment_results.json")


def assign_human_identity(user_dict, seed=None):
    """Enriches backend user dict with a realistic human name & initials without breaking keys."""
    rng = random.Random(seed) if seed is not None else random
    full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
    parts = full_name.split()
    initials = f"{parts[0][0]}{parts[-1][0]}".upper()
    enriched = dict(user_dict)
    enriched["full_name"] = full_name
    enriched["initials"] = initials
    enriched.setdefault("life_tension", LIFE_TENSIONS.get(enriched.get("occupation"), "Seeking balanced everyday value"))
    return enriched


def generate_persona_avatar_svg(user, size=64):
    """Generates a deterministic, realistic illustrated SVG portrait tailored to age, occupation, and name."""
    key = f"{user.get('full_name', '')}-{user.get('name', '')}-{user.get('occupation', '')}"
    digest = int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16)

    skin_tones = ["#f5cba7", "#e0ac69", "#c68642", "#8d5524", "#f1c27d", "#d2996c"]
    hair_colors = ["#1c1917", "#292524", "#451a03", "#0f172a", "#3f2e21"]
    outfit_by_occ = {
        "Student": "#00bbf9",
        "Software Engineer": "#00f5d4",
        "Business Owner": "#38bdf8",
        "Teacher": "#2dd4bf",
        "Homemaker": "#34d399",
    }

    skin = skin_tones[digest % len(skin_tones)]
    hair = hair_colors[(digest >> 4) % len(hair_colors)]
    shirt = outfit_by_occ.get(user.get("occupation"), "#00f5d4")
    has_glasses = (user.get("occupation") in ("Software Engineer", "Teacher")) or ((digest >> 8) % 3 == 0)
    is_female_style = user.get("full_name", "").split()[0] in {
        "Ananya", "Priya", "Neha", "Meera", "Diya", "Kavya", "Ishita", "Nandini", "Maya", "Elena", "Sophia", "Aria"
    }

    back_hair = (
        f'<path d="M22 44 C20 22, 80 22, 78 44 L80 76 C70 82, 30 82, 20 76 Z" fill="{hair}"/>'
        if is_female_style
        else ""
    )
    front_hair = (
        f'<path d="M26 42 C26 22, 74 22, 74 42 C66 31, 46 31, 26 42 Z" fill="{hair}"/>'
        if is_female_style
        else f'<path d="M27 41 C27 21, 73 21, 73 41 C65 29, 35 29, 27 41 Z" fill="{hair}"/>'
    )
    glasses_svg = (
        '<g stroke="#0f172a" stroke-width="2.2" fill="rgba(255,255,255,0.18)">'
        '<rect x="33" y="43" width="13" height="9" rx="2.5"/>'
        '<rect x="54" y="43" width="13" height="9" rx="2.5"/>'
        '<line x1="46" y1="47" x2="54" y2="47"/>'
        '</g>'
        if has_glasses
        else ""
    )
    tie_or_collar = (
        '<polygon points="50,74 46,84 50,94 54,84" fill="#021219" opacity="0.85"/>'
        if user.get("occupation") == "Business Owner"
        else '<path d="M39 73 Q50 82 61 73" fill="none" stroke="#021219" stroke-width="2.2" opacity="0.7"/>'
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="{size}" height="{size}">
      <defs>
        <linearGradient id="bg_{digest % 9999}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#06394d"/>
          <stop offset="100%" stop-color="#02131c"/>
        </linearGradient>
        <clipPath id="clip_{digest % 9999}">
          <rect x="3" y="3" width="94" height="94" rx="22"/>
        </clipPath>
      </defs>
      <rect x="2" y="2" width="96" height="96" rx="23" fill="url(#bg_{digest % 9999})" stroke="#00f5d4" stroke-width="2.5"/>
      <g clip-path="url(#clip_{digest % 9999})">
        <circle cx="50" cy="34" r="34" fill="#00f5d4" opacity="0.12"/>
        {back_hair}
        <path d="M16 98 C18 76, 82 76, 84 98 Z" fill="{shirt}"/>
        {tie_or_collar}
        <rect x="43" y="61" width="14" height="15" rx="6" fill="{skin}"/>
        <ellipse cx="50" cy="47" rx="20" ry="23" fill="{skin}"/>
        <circle cx="42" cy="47" r="2.3" fill="#0f172a"/>
        <circle cx="58" cy="47" r="2.3" fill="#0f172a"/>
        <path d="M44 56 Q50 61 56 56" fill="none" stroke="#7c2d12" stroke-width="2.2" stroke-linecap="round"/>
        {front_hair}
        {glasses_svg}
      </g>
    </svg>"""
    b64 = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f'<img src="data:image/svg+xml;base64,{b64}" width="{size}" height="{size}" style="border-radius:16px; box-shadow:0 8px 22px rgba(0,245,212,0.35); flex-shrink:0;" alt="Persona Avatar"/>'


def build_new_profile(seed=None, overrides=None):
    overrides = overrides or {}
    try:
        user = generate_persona(seed=seed)
    except TypeError:
        if seed is not None:
            random.seed(seed)
        user = generate_persona()

    user = assign_human_identity(user, seed=seed)
    for k, v in overrides.items():
        if v is not None:
            user[k] = v
    user["life_tension"] = LIFE_TENSIONS.get(user.get("occupation"), user.get("life_tension"))

    user = generate_behaviour(user)

    try:
        psychology = generate_psychology(user, seed=seed)
    except TypeError:
        psychology = generate_psychology()

    memory = UserMemory()
    memory.set_memory("What is your shopping budget?", f"Budget tier: {user.get('budget', 'medium')}")
    memory.set_memory("What is your main interest?", user.get("interests", "technology"))
    return user, psychology, memory


def apply_ab_scenario_to_features(base_details, user, psychology, scenario):
    """Adjusts Module 6 probabilities dynamically based on live A/B product settings."""
    adjusted = []
    for item in base_details:
        feat = item["feature"]
        prob = float(item["probability"])

        if feat == "Cashback rewards":
            if scenario["cashback"] == 0:
                prob -= 0.30
            elif scenario["cashback"] >= 10:
                prob += 0.15
        elif feat == "Free trial period":
            if scenario["trial"] == 0:
                prob -= 0.32
            elif scenario["trial"] >= 30:
                prob += 0.12
        elif feat == "Fast loading times":
            if scenario["speed"] == "slow":
                prob -= 0.30
            elif scenario["speed"] == "moderate":
                prob -= 0.10

        if scenario["fee"] >= 4.99 and psychology.get("price_sensitivity") == "Price sensitive":
            prob -= 0.06

        prob = round(max(0.10, min(0.90, prob)), 2)
        outcome = "Pass" if prob >= 0.50 else "Fail"
        adjusted.append({"feature": feat, "probability": prob, "outcome": outcome})
    return adjusted


def build_scenario_aware_journey(base_lines, user, psychology, scenario):
    """Enriches Module 7 journey steps with live A/B friction/boost tags & conversion probability."""
    raw_steps = [line for line in base_lines if not line.startswith("Persona:")]
    steps = []

    for idx, line in enumerate(raw_steps, start=1):
        clean_text = re.sub(r"^Step\s*\d+:\s*", "", line)
        tag = None
        status = "smooth"

        if "Open Application" in clean_text and scenario["speed"] == "slow":
            clean_text = "Open Application — experiences 4.8s cold-start lag"
            tag = "Latency Friction"
            status = "friction"
        elif "discounts" in clean_text.lower() or "promotions" in clean_text.lower():
            if scenario["cashback"] > 0:
                clean_text = f"Applies {scenario['cashback']}% cashback & searches promo codes"
                tag = "Cashback Boost"
                status = "boost"
            else:
                clean_text = "Hunts for promo codes (0% cashback offered)"
                tag = "Price-Check Trigger"
                status = "friction"
        elif "specs" in clean_text.lower() or "benchmarks" in clean_text.lower():
            tag = "Tech-Focused Trigger"
            status = "boost"
        elif "checkout" in clean_text.lower():
            if scenario["fee"] > 0 and psychology.get("price_sensitivity") == "Price sensitive":
                clean_text = f"Hesitates at checkout over ${scenario['fee']:.2f} convenience fee"
                tag = "High Drop-Off Risk" if scenario["fee"] >= 4.99 else "Fee Friction"
                status = "friction"
            elif psychology.get("patience_level") == "Low":
                tag = "Fast-Track Checkout"
                status = "boost"

        steps.append({"num": idx, "text": clean_text, "tag": tag, "status": status})

    conv = 68
    is_ps = psychology.get("price_sensitivity") == "Price sensitive"
    if scenario["fee"] == 0:
        conv += 14
    elif scenario["fee"] >= 4.99 and is_ps:
        conv -= 24
    elif scenario["fee"] > 0 and is_ps:
        conv -= 11

    if scenario["trial"] >= 30:
        conv += 9
    if scenario["cashback"] >= 5:
        conv += 7
    if scenario["speed"] == "slow":
        conv -= 18
    if psychology.get("patience_level") == "Low" and scenario["speed"] == "fast":
        conv += 6

    conv = max(15, min(96, conv))
    return steps, conv


def compute_synthesis(user, psychology, feature_details, conv_prob, scenario):
    passed = [f for f in feature_details if f["outcome"] == "Pass"]
    pass_rate = round((len(passed) / len(feature_details)) * 100, 1) if feature_details else 0.0
    composite_fit = round(pass_rate * 0.5 + conv_prob * 0.5)

    if composite_fit >= 70:
        verdict = "High Adoption Fit"
        tone = "emerald"
    elif composite_fit >= 48:
        verdict = "Moderate Fit — Optimize Friction Points"
        tone = "amber"
    else:
        verdict = "Low Fit — Revisit Value & Pricing"
        tone = "rose"

    recs = []
    if scenario["fee"] > 0 and psychology.get("price_sensitivity") == "Price sensitive":
        recs.append(f"Waive the ${scenario['fee']:.2f} convenience fee or offer a zero-fee standard delivery default.")
    if scenario["speed"] == "slow":
        recs.append("Optimize initial page load under 1.0s to prevent immediate bounce.")
    if scenario["trial"] == 0 and psychology.get("trust_threshold") == "High skepticism":
        recs.append("Introduce a 14- or 30-day risk-free trial to overcome high skepticism.")
    if not recs:
        recs.append("Current pricing, speed, and incentive mix aligns strongly with this segment.")

    return {
        "user_id": user.get("name"),
        "full_name": user.get("full_name", user.get("name")),
        "segment": f"{user.get('occupation')} ({user.get('behavior')})",
        "verdict": verdict,
        "tone": tone,
        "pass_rate_pct": pass_rate,
        "conv_prob": conv_prob,
        "composite_fit": composite_fit,
        "recommendations": recs,
    }


def enrich_natural_reply(raw_reply, question, user, psychology, scenario):
    """Wraps Module 5 output with occupation cadence & live A/B scenario awareness."""
    q_lower = question.lower()
    is_ps = psychology.get("price_sensitivity") == "Price sensitive"
    if any(k in q_lower for k in ("fee", "price", "cost", "pay", "checkout")):
        if scenario["fee"] == 0:
            scenario_note = " Since checkout is currently $0.00 fee, that removes my biggest hesitation right away."
        elif is_ps:
            scenario_note = f" Seeing a ${scenario['fee']:.2f} fee right at checkout definitely makes me pause and compare alternatives."
        else:
            scenario_note = f" A ${scenario['fee']:.2f} fee is acceptable to me if delivery is genuinely fast."
        if scenario_note.strip() not in raw_reply:
            return f"{raw_reply} {scenario_note.strip()}"
    return raw_reply


def is_ollama_running(base_url="http://localhost:11434"):
    """Checks whether local Ollama server is reachable and returns installed model names."""
    try:
        with urllib.request.urlopen(f"{base_url}/api/tags", timeout=1.5) as resp:
            if resp.status != 200:
                return False, []
            data = json.loads(resp.read().decode("utf-8"))
            models = [m.get("name") for m in data.get("models", []) if m.get("name")]
            return True, models
    except Exception:
        return False, []


def call_ollama_local(prompt, model="qwen3.5:4b", base_url="http://localhost:11434", temperature=0.7):
    """Calls local Ollama REST API with fast non-thinking inference and generous cold-load timeout."""
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "think": False,
            "keep_alive": "15m",
            "options": {
                "temperature": temperature,
                "num_predict": 140,
            },
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        return (data.get("response") or "").strip()


def get_gemini_client():
    """Creates a google-genai Client supporting both standard AIzaSy keys and AI Studio AQ. auth keys."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key.startswith("AQ."):
        return genai.Client(vertexai=True, api_key=api_key)
    return genai.Client(api_key=api_key)


def generate_gemini_interview_reply(
    question,
    user,
    psychology,
    memory,
    scenario,
    enabled=True,
    provider="Ollama (Local Free)",
    ollama_model="qwen3.5:4b",
):
    """Generates an authentic first-person interview response using local Ollama or Gemini."""
    if not enabled:
        return None
    past_turns = "\n".join(
        f"- Q: {q} | A: {a}" for q, a in memory.get_memory()[-4:]
    ) or "None yet."
    prompt = f"""
You are roleplaying strictly as a synthetic user participant in a product research interview.
Stay completely in character and respond naturally in 2-3 concise sentences.

USER PROFILE:
- Name: {user.get('full_name')} ({user.get('occupation')}, Age {user.get('age')})
- Budget Tier: {user.get('budget')} | Interest: {user.get('interests')}
- Behavior & Buying Style: {user.get('behavior')} / {user.get('buying_style')}
- Life Tension: {user.get('life_tension')}

PSYCHOLOGY:
- Personality: {psychology.get('personality_trait')} | Decision Style: {psychology.get('decision_making_style')}
- Price Sensitivity: {psychology.get('price_sensitivity')} | Trust: {psychology.get('trust_threshold')}
- Patience: {psychology.get('patience_level')} | Cognitive Bias: {psychology.get('cognitive_bias')}

ACTIVE PRODUCT A/B SETTINGS:
- Checkout Convenience Fee: ${scenario['fee']:.2f}
- Free Trial: {scenario['trial']} days
- Cashback Rewards: {scenario['cashback']}%
- App Load Speed: {scenario['speed']}

RECENT MEMORY:
{past_turns}

INTERVIEWER QUESTION:
"{question}"
"""
    try:
        if provider == "Ollama (Local Free)":
            text = call_ollama_local(prompt, model=ollama_model, temperature=0.7)
            if text:
                st.session_state.gemini_last_error = None
                return f"[Ollama • {ollama_model}] {text}"
            return None

        if not (GEMINI_SDK_AVAILABLE and os.getenv("GEMINI_API_KEY")):
            return None
        client = get_gemini_client()
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.7, max_output_tokens=180),
        )
        text = (response.text or "").strip()
        if text:
            st.session_state.gemini_last_error = None
            return f"[Gemini 2.5] {text}"
        return None
    except Exception as exc:
        st.session_state.gemini_last_error = str(exc)
        return None


def generate_gemini_synthesis_notes(
    user,
    psychology,
    syn_data,
    scenario,
    enabled=True,
    provider="Ollama (Local Free)",
    ollama_model="qwen3.5:4b",
):
    """Generates sharp executive product recommendations via local Ollama or Gemini."""
    if not enabled:
        return None
    prompt = f"""
As a Principal Product Strategist, write 2 crisp, actionable bullet recommendations (max 18 words each)
to improve adoption for this user segment under the active A/B settings.

Segment: {syn_data['segment']} | Age: {user.get('age')} | Budget: {user.get('budget')}
Psychology: {psychology.get('price_sensitivity')}, {psychology.get('trust_threshold')}, Bias: {psychology.get('cognitive_bias')}
Active A/B: Fee=${scenario['fee']:.2f}, Trial={scenario['trial']}d, Cashback={scenario['cashback']}%, Speed={scenario['speed']}
Scores: Feature Pass={syn_data['pass_rate_pct']}%, Checkout Conversion={syn_data['conv_prob']}%, Composite Fit={syn_data['composite_fit']}%
"""
    try:
        if provider == "Ollama (Local Free)":
            raw_text = call_ollama_local(prompt, model=ollama_model, temperature=0.4)
        else:
            if not (GEMINI_SDK_AVAILABLE and os.getenv("GEMINI_API_KEY")):
                return None
            client = get_gemini_client()
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.4, max_output_tokens=140),
            )
            raw_text = response.text or ""
        lines = [
            re.sub(r"^[-*•\d.)\s]+", "", ln).strip()
            for ln in raw_text.splitlines()
            if ln.strip()
        ]
        return lines[:3] if lines else None
    except Exception:
        return None


def generate_focus_group_debate(
    topic,
    panel_profiles,
    scenario,
    enabled=True,
    provider="Ollama (Local Free)",
    ollama_model="qwen3.5:4b",
):
    """Simulates a 3-persona contrasting focus group debate on a product topic."""
    turns = []
    if enabled:
        try:
            panel_desc = "\n".join(
                f"- {p[0]['full_name']} ({p[0]['occupation']}, Age {p[0]['age']}, Budget: {p[0]['budget']}, "
                f"Sensitivity: {p[1]['price_sensitivity']}, Patience: {p[1]['patience_level']}, Bias: {p[1]['cognitive_bias']})"
                for p in panel_profiles
            )
            prompt = f"""
Simulate a realistic 3-person focus group discussion reacting to this product question:
"{topic}"

Active A/B Settings: Checkout Fee=${scenario['fee']:.2f}, Trial={scenario['trial']}d, Cashback={scenario['cashback']}%, Speed={scenario['speed']}.

Participants:
{panel_desc}

Return EXACTLY 3 lines formatted as:
Name | 2-sentence reaction referencing the A/B settings and contrasting with other panelists.
"""
            if provider == "Ollama (Local Free)":
                raw_out = call_ollama_local(prompt, model=ollama_model, temperature=0.75)
                tag = f"[Ollama • {ollama_model}]"
            elif GEMINI_SDK_AVAILABLE and os.getenv("GEMINI_API_KEY"):
                client = get_gemini_client()
                resp = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                    config=types.GenerateContentConfig(temperature=0.75, max_output_tokens=320),
                )
                raw_out = resp.text or ""
                tag = "[Gemini 2.5]"
            else:
                raw_out = ""
                tag = ""

            for line in raw_out.splitlines():
                if "|" in line:
                    speaker, msg = line.split("|", 1)
                    turns.append({"speaker": speaker.strip(), "message": f"{tag} {msg.strip()}"})
            if len(turns) == 3:
                return turns
        except Exception:
            pass

    turns = []
    for pu, ppsych in panel_profiles:
        raw = generate_answer(topic, pu, psychology=ppsych)
        enriched = enrich_natural_reply(raw, topic, pu, ppsych, scenario)
        turns.append({
            "speaker": f"{pu['full_name']} ({pu['occupation']}, {pu['budget'].upper()} budget)",
            "message": enriched,
        })
    return turns


def build_executive_pdf_bytes(user, psychology, feature_details, verdict_data, recs, scenario):
    """Builds an in-memory executive PDF report with embedded chart & recommendation summary."""
    if not REPORTLAB_AVAILABLE:
        return None
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], textColor=colors.HexColor("#0f766e"), spaceBefore=10, spaceAfter=6)

    fig, ax = plt.subplots(figsize=(6.8, 2.7), dpi=160)
    feats = [f["feature"] for f in feature_details]
    probs = [f["probability"] * 100 for f in feature_details]
    bar_colors = ["#0d9488" if p >= 50 else "#e11d48" for p in probs]
    ax.barh(feats[::-1], probs[::-1], color=bar_colors[::-1], height=0.55)
    ax.axvline(50, color="#64748b", linestyle="--", linewidth=1, label="50% Pass Threshold")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Pass Probability (%)")
    ax.set_title("Feature Adoption Probability Breakdown", fontsize=10, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    chart_buf = BytesIO()
    plt.savefig(chart_buf, format="png")
    plt.close(fig)
    chart_buf.seek(0)

    story = [
        Paragraph("PersonaPulse AI — Executive Simulation Report", styles["Title"]),
        Paragraph(
            f"<b>Participant:</b> {user.get('full_name')} ({user.get('name')}) &nbsp;|&nbsp; "
            f"<b>Occupation:</b> {user.get('occupation')} &nbsp;|&nbsp; <b>Budget:</b> {user.get('budget', '').upper()}",
            styles["Normal"],
        ),
        Paragraph(
            f"<b>Active A/B Scenario:</b> Fee ${scenario['fee']:.2f} | Trial {scenario['trial']}d | "
            f"Cashback {scenario['cashback']}% | Speed {scenario['speed']}",
            styles["Normal"],
        ),
        Spacer(1, 10),
        Paragraph(
            f"<b>Executive Verdict:</b> {verdict_data['verdict']} "
            f"(Composite Fit: {verdict_data['composite_fit']}% | Est. Conversion: {verdict_data['conv_prob']}%)",
            styles["Normal"],
        ),
        Spacer(1, 10),
        Paragraph("1. Visual Feature Adoption Chart", h2),
        Image(chart_buf, width=480, height=190),
        Spacer(1, 8),
        Paragraph("2. Feature Validation Scorecard (Module 6)", h2),
    ]

    t_data = [["Product Feature", "Pass Probability", "Outcome"]]
    for item in feature_details:
        t_data.append([item["feature"], f"{item['probability']:.2f}", item["outcome"]])

    tbl = Table(t_data, colWidths=[240, 130, 130])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdfa")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(tbl)
    story.append(Spacer(1, 12))
    story.append(Paragraph("3. Executive Recommendation Summary (Module 8)", h2))
    for r in recs:
        story.append(Paragraph(f"• {r}", styles["Normal"]))
        story.append(Spacer(1, 4))

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()


def load_experiment_log():
    if not EXPERIMENT_FILE.exists():
        return []
    raw = EXPERIMENT_FILE.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    data = json.loads(raw)
    return data if isinstance(data, list) else [data]


def append_experiment_log(num_users, summary_text, metrics=None):
    records = load_experiment_log()
    next_id = f"exp_{len(records) + 1:03d}"
    entry = {
        "experiment_id": next_id,
        "product": "Product X",
        "version": "2.0-streamlit-studio",
        "date": datetime.now().strftime("%Y-%m-%d"),
        "number_of_users": num_users,
        "status": "completed",
        "results": summary_text,
        "saved_at": datetime.now(timezone.utc).isoformat(),
    }
    if metrics:
        entry["metrics"] = metrics
    records.append(entry)
    EXPERIMENT_FILE.write_text(json.dumps(records, indent=4), encoding="utf-8")
    return records


def run_feedback_analysis(records):
    if analyze_feedback is not None:
        return analyze_feedback(records)

    df = pd.DataFrame(records)
    summary = (
        df.groupby("feature", as_index=False)
        .agg(avg_rating=("rating", "mean"), responses=("rating", "count"))
        .sort_values(by="avg_rating", ascending=True)
    )
    summary["avg_rating"] = summary["avg_rating"].round(2)
    return df, summary


def render_3d_persona_orb(user, psychology, composite_fit, conv_prob):
    """Renders an interactive Three.js 3D behavioral telemetry lattice inside Streamlit."""
    pass_score = max(0.2, min(1.0, composite_fit / 100.0))
    conv_score = max(0.2, min(1.0, conv_prob / 100.0))
    patience_mult = {"Low": 2.4, "Medium": 1.4, "High": 0.8}.get(psychology.get("patience_level", "Medium"), 1.4)
    html_code = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        html, body {{
          margin: 0;
          padding: 0;
          width: 100%;
          height: 100%;
          overflow: hidden;
          background: radial-gradient(circle at center, #052634 0%, #020d13 100%);
          font-family: 'Inter', sans-serif;
        }}
        #hud {{
          position: absolute;
          top: 12px;
          left: 14px;
          right: 14px;
          display: flex;
          justify-content: space-between;
          pointer-events: none;
          color: #99f6e4;
          font-size: 11px;
          font-family: monospace;
          letter-spacing: 0.04em;
        }}
        #hint {{
          position: absolute;
          bottom: 10px;
          right: 14px;
          color: rgba(125, 211, 252, 0.75);
          font-size: 10px;
          font-family: monospace;
          pointer-events: none;
        }}
      </style>
      <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    </head>
    <body>
      <div id="hud">
        <span>3D BEHAVIORAL LATTICE // {user.get('name', 'SYN_USER').upper()}</span>
        <span>FIT: {composite_fit}% | CONV: {conv_prob}%</span>
      </div>
      <div id="hint">DRAG TO ORBIT 3D MODEL</div>
      <script>
        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 100);
        camera.position.z = 5.4;

        const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        document.body.appendChild(renderer.domElement);

        const coreGeo = new THREE.IcosahedronGeometry(1.35 * {pass_score} + 0.65, 1);
        const coreMat = new THREE.MeshStandardMaterial({{
          color: 0x00f5d4,
          emissive: 0x007f6e,
          emissiveIntensity: 0.65,
          wireframe: true
        }});
        const coreMesh = new THREE.Mesh(coreGeo, coreMat);
        scene.add(coreMesh);

        const innerGeo = new THREE.OctahedronGeometry(0.78 * {conv_score} + 0.35, 0);
        const innerMat = new THREE.MeshStandardMaterial({{
          color: 0x00bbf9,
          emissive: 0x006699,
          emissiveIntensity: 0.85,
          roughness: 0.25,
          metalness: 0.6
        }});
        const innerMesh = new THREE.Mesh(innerGeo, innerMat);
        scene.add(innerMesh);

        const ringGeo = new THREE.TorusGeometry(2.15, 0.025, 16, 100);
        const ringMat = new THREE.MeshBasicMaterial({{ color: 0x00bbf9, transparent: true, opacity: 0.65 }});
        const ring1 = new THREE.Mesh(ringGeo, ringMat);
        ring1.rotation.x = Math.PI / 3;
        scene.add(ring1);

        const ring2 = new THREE.Mesh(ringGeo, new THREE.MeshBasicMaterial({{ color: 0x00f5d4, transparent: true, opacity: 0.45 }}));
        ring2.rotation.y = Math.PI / 2.5;
        scene.add(ring2);

        const pCount = 90;
        const pPos = new Float32Array(pCount * 3);
        for (let i = 0; i < pCount * 3; i++) {{
          pPos[i] = (Math.random() - 0.5) * 7.5;
        }}
        const pGeo = new THREE.BufferGeometry();
        pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
        const pMat = new THREE.PointsMaterial({{ color: 0x00f5d4, size: 0.055 }});
        const particles = new THREE.Points(pGeo, pMat);
        scene.add(particles);

        const light1 = new THREE.PointLight(0x00f5d4, 2.2, 20);
        light1.position.set(4, 4, 4);
        scene.add(light1);

        const light2 = new THREE.PointLight(0x00bbf9, 2.0, 20);
        light2.position.set(-4, -3, 3);
        scene.add(light2);

        let isDragging = false;
        let prevX = 0, prevY = 0;
        let rotX = 0.2, rotY = 0.4;

        window.addEventListener('mousedown', (e) => {{ isDragging = true; prevX = e.clientX; prevY = e.clientY; }});
        window.addEventListener('mouseup', () => {{ isDragging = false; }});
        window.addEventListener('mousemove', (e) => {{
          if (!isDragging) return;
          rotY += (e.clientX - prevX) * 0.008;
          rotX += (e.clientY - prevY) * 0.008;
          prevX = e.clientX;
          prevY = e.clientY;
        }});

        window.addEventListener('resize', () => {{
          camera.aspect = window.innerWidth / window.innerHeight;
          camera.updateProjectionMatrix();
          renderer.setSize(window.innerWidth, window.innerHeight);
        }});

        const speed = 0.0045 * {patience_mult};
        function animate() {{
          requestAnimationFrame(animate);
          if (!isDragging) {{
            rotY += speed;
            rotX += speed * 0.4;
          }}
          coreMesh.rotation.set(rotX, rotY, 0);
          innerMesh.rotation.set(-rotX * 1.4, -rotY * 1.4, 0);
          ring1.rotation.z += speed * 1.2;
          ring2.rotation.x -= speed * 0.9;
          particles.rotation.y += 0.0012;
          renderer.render(scene, camera);
        }}
        window.onload = animate;
      </script>
    </body>
    </html>
    """
    components.html(html_code, height=255)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
if "user" not in st.session_state:
    u, psych, mem = build_new_profile(seed=42)
    st.session_state.user = u
    st.session_state.psychology = psych
    st.session_state.memory = mem
    st.session_state.chat_history = []
    st.session_state.base_feature_details = evaluate_feature_details(persona=u, psychology=psych)
    st.session_state.base_journey_lines = simulate_journey(u, psychology=psych)
    st.session_state.feedback_records = list(DEFAULT_FEEDBACK)
    st.session_state.cohort_ranking = None
    st.session_state.cohort_count = 10
    st.session_state.llm_recommendations = None
    st.session_state.debate_transcript = []
    st.session_state.gemini_last_error = None
    st.session_state.agent_trace = [
        {"agent": "persona_agent", "status": "DONE", "detail": f"{u['full_name']} ({u['occupation']})"},
        {"agent": "product_testing_agent", "status": "DONE", "detail": "7 features evaluated"},
        {"agent": "journey_agent", "status": "DONE", "detail": "Funnel initialized"},
    ]


# =============================================================================
# SIDEBAR: SIMULATION ENGINE & LIVE A/B PRODUCT CONTROLS
# =============================================================================
with st.sidebar:
    st.markdown("### PERSONAPULSE AI")
    st.caption("Multi-Agent Behavioral Simulation Studio")

    with st.expander("Local & Cloud LLM Engine", expanded=True):
        try:
            if not os.getenv("GEMINI_API_KEY") and "GEMINI_API_KEY" in st.secrets:
                os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass

        llm_provider = st.selectbox(
            "AI Provider",
            options=["Ollama (Local Free)", "Gemini 2.5 Flash"],
            index=0,
        )

        ollama_model = "qwen3.5:4b"
        if llm_provider == "Ollama (Local Free)":
            ollama_ok, installed_models = is_ollama_running()
            default_model = installed_models[0] if installed_models else "qwen3.5:4b"
            if installed_models:
                ollama_model = st.selectbox("Ollama Model", options=installed_models, index=0)
            else:
                ollama_model = st.text_input(
                    "Ollama Model",
                    value=default_model,
                    help="Run `ollama pull qwen3.5:4b` in terminal",
                )
            use_gemini = st.toggle("Enable Live AI Agents", value=ollama_ok)
            if ollama_ok and use_gemini:
                st.success(f"Ollama Active ({ollama_model} • 100% Free)")
            else:
                st.caption("Start Ollama (`ollama serve` & `ollama pull qwen3.5:4b`). Rule-Based Fallback active meanwhile.")
        else:
            has_env_key = bool(os.getenv("GEMINI_API_KEY"))
            use_gemini = st.toggle(
                "Enable Live AI Agents",
                value=has_env_key,
                disabled=not (GEMINI_SDK_AVAILABLE and has_env_key),
            )
            if use_gemini and has_env_key:
                st.success("Gemini 2.5 Flash Active (Server Env)")
            else:
                st.caption("Set `GEMINI_API_KEY` in `.env` or switch to Ollama above.")

        if st.session_state.get("gemini_last_error"):
            st.error(f"LLM Error (Fallback Active): {st.session_state.gemini_last_error}")

    use_seed = st.toggle("Reproducible Seed", value=True)
    seed_val = (
        st.number_input("Seed", min_value=0, max_value=999999, value=42, step=1)
        if use_seed
        else None
    )

    if st.button("Generate New Persona", width="stretch", type="primary"):
        u, psych, mem = build_new_profile(seed=seed_val)
        st.session_state.user = u
        st.session_state.psychology = psych
        st.session_state.memory = mem
        st.session_state.chat_history = []
        st.session_state.llm_recommendations = None
        st.session_state.base_feature_details = evaluate_feature_details(persona=u, psychology=psych)
        st.session_state.base_journey_lines = simulate_journey(u, psychology=psych)
        st.toast(f"Generated {u['full_name']} ({u['occupation']})")

    st.divider()
    st.markdown("#### Live A/B Scenario Controls")
    ab_fee = st.select_slider(
        "Checkout Convenience Fee",
        options=[0.0, 1.99, 4.99],
        value=1.99,
        format_func=lambda x: f"${x:.2f}" if x > 0 else "$0.00 (Free)",
    )
    ab_trial = st.select_slider(
        "Free Trial Period",
        options=[0, 7, 30],
        value=30,
        format_func=lambda x: f"{x} Days" if x > 0 else "None",
    )
    ab_cashback = st.select_slider(
        "Cashback Rewards",
        options=[0, 5, 10],
        value=5,
        format_func=lambda x: f"{x}%",
    )
    ab_speed = st.selectbox(
        "App Load Speed",
        options=["fast", "moderate", "slow"],
        index=0,
        format_func=lambda s: {"fast": "Fast (0.8s)", "moderate": "Moderate (2.4s)", "slow": "Slow (4.8s)"}[s],
    )

    scenario = {
        "fee": ab_fee,
        "trial": ab_trial,
        "cashback": ab_cashback,
        "speed": ab_speed,
    }

    st.divider()
    st.markdown("#### Cohort Benchmark (M6)")
    cohort_n = st.slider("Audience Size (N)", min_value=5, max_value=50, value=10, step=5)
    if st.button("Run Cohort Benchmark", width="stretch"):
        base_users = generate_multiple_persona(cohort_n, seed=seed_val)
        profiles = []
        for b in base_users:
            bu = generate_behaviour(assign_human_identity(b))
            bp = generate_psychology(bu)
            profiles.append((bu, bp))
        ranking = benchmark_features(profiles, seed=seed_val)
        st.session_state.cohort_ranking = ranking
        st.session_state.cohort_count = cohort_n
        top_feats = ", ".join(f"{k} ({v}%)" for k, v in list(ranking.items())[:2])
        append_experiment_log(
            cohort_n,
            f"Cohort benchmark across {cohort_n} synthetic users (Fee: ${ab_fee:.2f}, Cashback: {ab_cashback}%, Speed: {ab_speed}). Top features: {top_feats}.",
            metrics={"cohort_size": cohort_n, "scenario": scenario},
        )
        st.session_state.agent_trace = [
            {"agent": "cohort_generator", "status": "DONE", "detail": f"N={cohort_n} synthetic users"},
            {"agent": "feature_benchmark", "status": "DONE", "detail": f"Top: {top_feats}"},
            {"agent": "audit_logger", "status": "SAVED", "detail": "experiment_results.json"},
        ]
        st.toast(f"Benchmarked {cohort_n} synthetic personas")

    st.divider()
    st.markdown("#### Live Agent Telemetry")
    for tr in st.session_state.agent_trace:
        st.markdown(
            f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:0.42rem 0.65rem; margin-bottom:0.35rem; border-radius:0.55rem; background:rgba(4,28,38,0.8); border:1px solid rgba(0,245,212,0.24); font-size:0.74rem; font-family:'JetBrains Mono', monospace;">
                <span style="color:#ccfbf1;">{tr['agent']}</span>
                <span style="color:#00f5d4; font-weight:700;">{tr['status']}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =============================================================================
# COMPUTE REAL-TIME DERIVED TELEMETRY ACROSS ALL MODULES
# =============================================================================
user = st.session_state.user
psychology = st.session_state.psychology
memory = st.session_state.memory

feature_details = apply_ab_scenario_to_features(
    st.session_state.base_feature_details, user, psychology, scenario
)
journey_steps, conv_prob = build_scenario_aware_journey(
    st.session_state.base_journey_lines, user, psychology, scenario
)
verdict_data = compute_synthesis(user, psychology, feature_details, conv_prob, scenario)

syn_id = f"SYN_{user['name'].split('_')[-1]}"
passed_count = sum(1 for f in feature_details if f["outcome"] == "Pass")


# =============================================================================
# EXECUTIVE PERSONA HERO BANNER & KPI TELEMETRY CARDS
# =============================================================================
hero_avatar_html = generate_persona_avatar_svg(user, size=66)
st.markdown(
    f"""
    <div class="hero-banner">
        <div style="display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:1rem;">
            <div style="display:flex; align-items:center; gap:1rem;">
                {hero_avatar_html}
                <div>
                    <div style="font-size:0.75rem; font-family:'JetBrains Mono', monospace; color:#00f5d4; letter-spacing:0.06em;">
                        ACTIVE SYNTHETIC PARTICIPANT // {syn_id} ({user['name']})
                    </div>
                    <div style="font-size:1.38rem; font-weight:800; color:#ffffff; margin-top:1px;">
                        {user.get('full_name', user['name'])} <span style="font-weight:500; font-size:1rem; color:#bae6fd;">— {user['occupation']}, Age {user['age']}</span>
                    </div>
                    <div>
                        <span class="pill-tag pill-mint">{user.get('behavior')}</span>
                        <span class="pill-tag pill-amber">Budget: {user.get('budget', 'medium').upper()}</span>
                        <span class="pill-tag pill-cyan">Interest: {user.get('interests')}</span>
                        <span class="pill-tag pill-purple">{psychology.get('price_sensitivity')}</span>
                    </div>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:0.72rem; text-transform:uppercase; letter-spacing:0.06em; color:#7dd3fc;">Composite Fit Score</div>
                <div style="font-size:1.95rem; font-weight:800; font-family:'JetBrains Mono', monospace; color:#00f5d4; text-shadow: 0 0 18px rgba(0, 245, 212, 0.45);">
                    {verdict_data['composite_fit']}%
                </div>
                <div style="font-size:0.76rem; color:#ccfbf1;">{verdict_data['verdict']}</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Feature Pass Rate (M6)", f"{verdict_data['pass_rate_pct']}%", f"{passed_count}/{len(feature_details)} features passed")
k2.metric("Est. Checkout Conversion (M7)", f"{conv_prob}%", f"{len(journey_steps)} dynamic funnel steps")
k3.metric("Active Memory Turns (M3)", f"{len(memory.get_memory())} Turns", ", ".join(memory.summarize_session()["detected_themes"]))
k4.metric("Cognitive Bias Trigger (M4)", psychology.get("cognitive_bias", "Balanced"), f"Patience: {psychology.get('patience_level')}")


# =============================================================================
# 5-TAB INTERACTIVE STUDIO
# =============================================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    [
        "01. Persona & Psychology (M1–M4)",
        "02. Interview & Memory (M3 & M5)",
        "03. Feature Lab & Cohort (M6)",
        "04. Journey & Agents (M7 & M8)",
        "05. Feedback & Audit JSON (M9)",
    ]
)

# -----------------------------------------------------------------------------
# TAB 1: PERSONA, BEHAVIOR & PSYCHOLOGY SANDBOX
# -----------------------------------------------------------------------------
with tab1:
    col_sandbox, col_orb = st.columns([1.45, 1])
    with col_sandbox:
        st.subheader("Live Profile Sandbox")
        st.caption("Override occupation, budget, or interest to observe Module 1 guardrails, Module 2 shopping drivers, and Module 4 psychological shifts in real time.")

        c_occ, c_bud, c_int, c_apply = st.columns([2, 1.6, 1.8, 1.5])
        occupations_list = ["Student", "Software Engineer", "Business Owner", "Teacher", "Homemaker"]
        budgets_list = ["low", "medium", "high"]
        interests_list = ["technology", "shopping", "education", "finance", "healthcare"]

        with c_occ:
            sel_occ = st.selectbox(
                "Occupation",
                occupations_list,
                index=occupations_list.index(user["occupation"]) if user["occupation"] in occupations_list else 0,
            )
        with c_bud:
            sel_bud = st.selectbox(
                "Budget Tier",
                budgets_list,
                index=budgets_list.index(user["budget"]) if user["budget"] in budgets_list else 1,
            )
        with c_int:
            sel_int = st.selectbox(
                "Primary Interest",
                interests_list,
                index=interests_list.index(user["interests"]) if user["interests"] in interests_list else 0,
            )
        with c_apply:
            st.write("")
            st.write("")
            if st.button("Apply Overrides", width="stretch", type="primary"):
                updated = dict(user)
                updated["occupation"] = sel_occ
                updated["budget"] = sel_bud
                updated["interests"] = sel_int
                updated["life_tension"] = LIFE_TENSIONS.get(sel_occ, updated.get("life_tension"))
                updated = generate_behaviour(updated)
                updated_psych = generate_psychology(updated, seed=seed_val)
                updated_mem = UserMemory()
                updated_mem.set_memory("What is your shopping budget?", f"Budget tier: {updated['budget']}")
                updated_mem.set_memory("What is your main interest?", updated["interests"])

                st.session_state.user = updated
                st.session_state.psychology = updated_psych
                st.session_state.memory = updated_mem
                st.session_state.chat_history = []
                st.session_state.base_feature_details = evaluate_feature_details(persona=updated, psychology=updated_psych)
                st.session_state.base_journey_lines = simulate_journey(updated, psychology=updated_psych)
                st.rerun()

    with col_orb:
        render_3d_persona_orb(user, psychology, verdict_data["composite_fit"], conv_prob)

    col_m1, col_m2, col_m4 = st.columns(3)
    with col_m1:
        st.markdown("#### Module 1 • Synthetic Persona")
        card_avatar_html = generate_persona_avatar_svg(user, size=54)
        st.markdown(
            f"""
            <div class="glass-card">
                <div style="display:flex; align-items:center; gap:0.85rem; margin-bottom:0.75rem;">
                    {card_avatar_html}
                    <div>
                        <div style="font-size:1.05rem; font-weight:700; color:#ffffff;">{user.get('full_name')}</div>
                        <div style="font-size:0.78rem; color:#7dd3fc;"><code>{user['name']}</code> • {syn_id}</div>
                    </div>
                </div>
                <div><b>Age:</b> {user['age']} yrs</div>
                <div><b>Occupation:</b> {user['occupation']}</div>
                <div><b>Primary Interest:</b> {user['interests']}</div>
                <div><b>Budget Tier:</b> <code>{user['budget'].upper()}</code></div>
                <hr style="border-color:rgba(0, 245, 212, 0.2); margin:0.7rem 0;">
                <div style="font-size:0.76rem; color:#7dd3fc;">LIFE-STAGE TENSION</div>
                <div style="font-size:0.86rem; color:#e6fffb; margin-top:0.25rem;">{user.get('life_tension')}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_m2:
        st.markdown("#### Module 2 • Behavioral Profile")
        drivers_html = "".join(
            f"<span class='pill-tag pill-mint'>{d}</span>" for d in user.get("shopping_drivers", [])
        )
        st.markdown(
            f"""
            <div class="glass-card">
                <div><b>Behavior Segment:</b> {user.get('behavior')}</div>
                <div style="margin-top:0.4rem;"><b>Dynamic Buying Style:</b> <span class="pill-tag pill-cyan">{user.get('buying_style')}</span></div>
                <div style="margin-top:0.7rem; font-size:0.76rem; color:#7dd3fc;">ACTIONABLE SHOPPING DRIVERS</div>
                <div style="margin-top:0.2rem;">{drivers_html}</div>
                <hr style="border-color:rgba(0, 245, 212, 0.2); margin:0.7rem 0;">
                <div style="font-size:0.8rem; color:#bae6fd;">
                    Combines occupation affinity with age and budget tier heuristics to prevent identical clone mindsets.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_m4:
        st.markdown("#### Module 4 • Psychology & Biases")
        st.markdown(
            f"""
            <div class="glass-card">
                <div><b>Personality Trait:</b> {psychology.get('personality_trait')}</div>
                <div><b>Cognitive Style:</b> {psychology.get('cognitive_style')}</div>
                <div><b>Decision Style:</b> {psychology.get('decision_making_style')}</div>
                <div><b>Price Sensitivity:</b> {psychology.get('price_sensitivity')}</div>
                <div><b>Trust Threshold:</b> {psychology.get('trust_threshold')}</div>
                <div><b>Patience Level:</b> {psychology.get('patience_level')}</div>
                <hr style="border-color:rgba(0, 245, 212, 0.2); margin:0.7rem 0;">
                <div style="font-size:0.76rem; color:#7dd3fc;">ACTIVE COGNITIVE BIAS</div>
                <div style="margin-top:0.25rem;"><span class="pill-tag pill-purple">{psychology.get('cognitive_bias')}</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# -----------------------------------------------------------------------------
# TAB 2: STATEFUL INTERVIEW & USER MEMORY INSPECTOR
# -----------------------------------------------------------------------------
with tab2:
    col_chat, col_mem = st.columns([1.65, 1])

    with col_chat:
        st.subheader("Module 5 • Multi-Turn Product Interview")

        def ask_persona_turn(q_text):
            llm_reply = generate_gemini_interview_reply(
                q_text,
                user,
                psychology,
                memory,
                scenario,
                enabled=use_gemini,
                provider=llm_provider,
                ollama_model=ollama_model,
            )
            if llm_reply:
                return llm_reply
            base_reply = generate_answer(q_text, user, psychology=psychology, memory=memory)
            return enrich_natural_reply(base_reply, q_text, user, psychology, scenario)

        q_cols = st.columns(2)
        for idx, sq in enumerate(SCRIPTED_QUESTIONS):
            if q_cols[idx % 2].button(f"Q{idx + 1}: {sq[:46]}...", key=f"sq_{idx}", width="stretch"):
                with st.spinner(f"{user.get('full_name')} is thinking..."):
                    final_reply = ask_persona_turn(sq)
                memory.set_memory(sq, final_reply)
                st.session_state.chat_history.append({"question": sq, "answer": final_reply})
                st.rerun()

        if st.button("Auto-Run Full 4-Turn Checkout Script", type="primary"):
            with st.spinner(f"Running 4-turn interview with {user.get('full_name')}..."):
                for sq in SCRIPTED_QUESTIONS:
                    final_reply = ask_persona_turn(sq)
                    memory.set_memory(sq, final_reply)
                    st.session_state.chat_history.append({"question": sq, "answer": final_reply})
            st.rerun()

        custom_q = st.chat_input(f"Ask {user.get('full_name')} anything about pricing, speed, or trust...")
        if custom_q:
            with st.spinner(f"{user.get('full_name')} is replying..."):
                final_reply = ask_persona_turn(custom_q)
            memory.set_memory(custom_q, final_reply)
            st.session_state.chat_history.append({"question": custom_q, "answer": final_reply})
            st.rerun()

        if not st.session_state.chat_history:
            st.info(
                f"Click any scripted question above or type a custom question below to interview **{user.get('full_name')}**."
            )
        else:
            for idx, turn in enumerate(st.session_state.chat_history, start=1):
                with st.chat_message("user"):
                    st.markdown(f"**Turn {idx} • Questioner:** {turn['question']}")
                with st.chat_message("assistant"):
                    st.markdown(f"**{user.get('full_name')} ({syn_id}):** {turn['answer']}")

    with col_mem:
        st.subheader("Module 3 • UserMemory Inspector")
        session_info = memory.summarize_session()
        st.write(f"**Stored Turns:** `{session_info['total_turns']}`")
        st.write("**Detected Themes:**", ", ".join(f"`{t}`" for t in session_info["detected_themes"]))

        if st.button("Clear Memory & Transcript", width="stretch"):
            memory.clear_memory()
            st.session_state.chat_history = []
            st.rerun()

        for q_item, a_item in memory.get_memory():
            with st.expander(f"Q: {q_item}", expanded=True):
                st.write(a_item)

    st.divider()
    st.subheader("Multi-Persona Focus Group Debate (3 Contrasting Segments)")
    st.caption("Spawns a low-budget Student, an impatient Software Engineer, and an ROI-driven Business Owner to debate your active A/B settings.")
    d_col1, d_col2 = st.columns([3, 1])
    debate_topic = d_col1.text_input(
        "Focus Group Debate Prompt",
        value="Should we charge a convenience fee for express checkout or offer free slower delivery?",
    )
    with d_col2:
        st.write("")
        st.write("")
        if st.button("Run 3-Persona Debate", width="stretch", type="primary"):
            with st.spinner("Moderating 3-persona focus group debate..."):
                panel = [
                    build_new_profile(seed=101, overrides={"occupation": "Student", "budget": "low"})[:2],
                    build_new_profile(seed=202, overrides={"occupation": "Software Engineer", "budget": "high"})[:2],
                    build_new_profile(seed=303, overrides={"occupation": "Business Owner", "budget": "medium"})[:2],
                ]
                raw_turns = generate_focus_group_debate(
                    debate_topic,
                    panel,
                    scenario,
                    enabled=use_gemini,
                    provider=llm_provider,
                    ollama_model=ollama_model,
                )
                for idx, turn in enumerate(raw_turns):
                    panel_user = panel[idx % len(panel)][0]
                    turn["avatar_html"] = generate_persona_avatar_svg(panel_user, size=42)
                st.session_state.debate_transcript = raw_turns
            st.rerun()

    if st.session_state.debate_transcript:
        d_cols = st.columns(3)
        for idx, d_turn in enumerate(st.session_state.debate_transcript):
            with d_cols[idx % 3]:
                av_html = d_turn.get("avatar_html", "")
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; align-items:center; gap:0.65rem; margin-bottom:0.5rem;">
                            {av_html}
                            <div style="font-size:0.78rem; color:#00f5d4; font-weight:700;">{d_turn['speaker']}</div>
                        </div>
                        <div style="font-size:0.86rem; color:#e6fffb; line-height:1.45;">{d_turn['message']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


# -----------------------------------------------------------------------------
# TAB 3: FEATURE VALIDATION & COHORT BENCHMARK (MODULE 6)
# -----------------------------------------------------------------------------
with tab3:
    baseline_scenario = {"fee": 0.0, "trial": 30, "cashback": 5, "speed": "fast"}
    baseline_features = apply_ab_scenario_to_features(
        st.session_state.base_feature_details, user, psychology, baseline_scenario
    )
    _, baseline_conv = build_scenario_aware_journey(
        st.session_state.base_journey_lines, user, psychology, baseline_scenario
    )
    baseline_syn = compute_synthesis(user, psychology, baseline_features, baseline_conv, baseline_scenario)

    fit_delta = verdict_data["composite_fit"] - baseline_syn["composite_fit"]
    conv_delta = conv_prob - baseline_conv
    pass_delta = round(verdict_data["pass_rate_pct"] - baseline_syn["pass_rate_pct"], 1)

    st.markdown("#### Side-by-Side Scenario Comparator (Baseline vs. Active A/B)")
    cmp1, cmp2, cmp3 = st.columns(3)
    cmp1.metric(
        "Composite Fit vs. Baseline",
        f"{verdict_data['composite_fit']}%",
        f"{fit_delta:+d}% vs. $0 Fee Fast Baseline",
    )
    cmp2.metric(
        "Checkout Conversion vs. Baseline",
        f"{conv_prob}%",
        f"{conv_delta:+d}% conversion delta",
    )
    cmp3.metric(
        "Feature Pass Rate vs. Baseline",
        f"{verdict_data['pass_rate_pct']}%",
        f"{pass_delta:+.1f}% pass rate delta",
    )

    comp_chart_df = pd.DataFrame(
        {
            "Metric": ["Composite Fit (%)", "Checkout Conversion (%)", "Feature Pass Rate (%)"],
            "Free Fast Baseline": [
                baseline_syn["composite_fit"],
                baseline_conv,
                baseline_syn["pass_rate_pct"],
            ],
            "Active A/B Scenario": [
                verdict_data["composite_fit"],
                conv_prob,
                verdict_data["pass_rate_pct"],
            ],
        }
    ).set_index("Metric")
    st.bar_chart(comp_chart_df, color=["#00bbf9", "#00f5d4"], height=230)
    st.divider()

    col_single, col_cohort = st.columns(2)

    with col_single:
        st.subheader("Single-User Feature Validation")
        st.caption(
            f"Reflects {user.get('full_name')}'s traits + live A/B settings (Fee: ${scenario['fee']:.2f}, Trial: {scenario['trial']}d, Cashback: {scenario['cashback']}%, Speed: {scenario['speed']})."
        )
        if st.button("Re-roll Feature Outcomes"):
            st.session_state.base_feature_details = evaluate_feature_details(persona=user, psychology=psychology)
            st.rerun()

        feat_df = pd.DataFrame(feature_details)
        st.bar_chart(
            feat_df.assign(Probability_Pct=feat_df["probability"] * 100).set_index("feature")["Probability_Pct"],
            color="#00f5d4",
            height=220,
        )
        st.dataframe(
            feat_df,
            width="stretch",
            hide_index=True,
            column_config={
                "feature": "Product Feature",
                "probability": st.column_config.ProgressColumn(
                    "Pass Probability", min_value=0.0, max_value=1.0, format="%.2f"
                ),
                "outcome": "Outcome",
            },
        )

    with col_cohort:
        st.subheader(f"Audience Cohort Ranking (N={st.session_state.cohort_count})")
        if st.session_state.cohort_ranking:
            rank_df = pd.DataFrame(
                [
                    {"Feature": feat, "Pass Rate (%)": pct}
                    for feat, pct in st.session_state.cohort_ranking.items()
                ]
            )
            st.bar_chart(rank_df.set_index("Feature"), color="#00f5d4")
            st.dataframe(rank_df, width="stretch", hide_index=True)
        else:
            st.info("Click **Run Cohort Benchmark** in the sidebar to rank features across a multi-user synthetic cohort.")


# -----------------------------------------------------------------------------
# TAB 4: CUSTOMER JOURNEY & MULTI-AGENT ORCHESTRATOR (MODULES 7 & 8)
# -----------------------------------------------------------------------------
with tab4:
    if st.button("Run Live End-to-End Multi-Agent Simulation", type="primary"):
        with st.status("Executing 5-Agent Collaborative Pipeline...", expanded=True) as status:
            st.write("1. `persona_agent`: Sampling occupation, life tension & weighted psychology...")
            time.sleep(0.2)
            u, psych, mem = build_new_profile(seed=seed_val)

            st.write(f"2. `interview_agent`: Running 4-turn stateful interview with {u['full_name']}...")
            history = []
            for sq in SCRIPTED_QUESTIONS:
                llm_ans = generate_gemini_interview_reply(
                    sq,
                    u,
                    psych,
                    mem,
                    scenario,
                    enabled=use_gemini,
                    provider=llm_provider,
                    ollama_model=ollama_model,
                )
                if llm_ans:
                    final_ans = llm_ans
                else:
                    base_ans = generate_answer(sq, u, psychology=psych, memory=mem)
                    final_ans = enrich_natural_reply(base_ans, sq, u, psych, scenario)
                mem.set_memory(sq, final_ans)
                history.append({"question": sq, "answer": final_ans})

            st.write("3. `product_testing_agent`: Scoring 7 product features under live A/B parameters...")
            base_f = evaluate_feature_details(persona=u, psychology=psych)
            adj_f = apply_ab_scenario_to_features(base_f, u, psych, scenario)

            st.write("4. `journey_agent`: Tracing discovery-to-checkout funnel & drop-off triggers...")
            base_j = simulate_journey(u, psychology=psych)
            _, c_prob = build_scenario_aware_journey(base_j, u, psych, scenario)

            st.write("5. `synthesis_agent`: Generating executive verdict & product recommendations...")
            syn = compute_synthesis(u, psych, adj_f, c_prob, scenario)
            llm_recs = generate_gemini_synthesis_notes(
                u,
                psych,
                syn,
                scenario,
                enabled=use_gemini,
                provider=llm_provider,
                ollama_model=ollama_model,
            )

            st.session_state.user = u
            st.session_state.psychology = psych
            st.session_state.memory = mem
            st.session_state.chat_history = history
            st.session_state.base_feature_details = base_f
            st.session_state.base_journey_lines = base_j
            st.session_state.llm_recommendations = llm_recs
            st.session_state.agent_trace = [
                {"agent": "persona_agent", "status": "DONE", "detail": u["full_name"]},
                {"agent": "interview_agent", "status": "AI" if use_gemini else "DONE", "detail": "4 turns logged"},
                {"agent": "product_testing_agent", "status": "DONE", "detail": f"{syn['pass_rate_pct']}% fit"},
                {"agent": "journey_agent", "status": "DONE", "detail": f"{c_prob}% conv"},
                {"agent": "synthesis_agent", "status": "AI" if llm_recs else "DONE", "detail": syn["verdict"]},
            ]

            append_experiment_log(
                1,
                f"Live multi-agent run for {u['full_name']} ({u['name']}, {u['occupation']}). Verdict: {syn['verdict']}, Conversion: {c_prob}%.",
                metrics={"composite_fit": syn["composite_fit"], "conversion_prob": c_prob, "scenario": scenario},
            )
            status.update(label=f"Pipeline Complete -> {syn['verdict']}", state="complete", expanded=False)
        st.rerun()

    col_j, col_s = st.columns([1.45, 1])

    with col_j:
        st.subheader("Module 7 • Dynamic Conversion Funnel")
        st.caption(f"Estimated Checkout Conversion Probability: **{conv_prob}%**")
        for step in journey_steps:
            css_class = "step-card"
            badge_html = "<span style='font-size:0.72rem; color:#7dd3fc; font-family:monospace;'>SMOOTH</span>"
            if step["status"] == "friction":
                css_class += " step-friction"
                badge_html = f"<span class='pill-tag' style='border-color:#f43f5e; color:#fda4af;'>{step['tag']}</span>"
            elif step["status"] == "boost":
                css_class += " step-boost"
                badge_html = f"<span class='pill-tag pill-mint'>{step['tag']}</span>"

            st.markdown(
                f"""
                <div class="{css_class}">
                    <div><b>Step {step['num']}:</b> {step['text']}</div>
                    <div>{badge_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_s:
        st.subheader("Module 8 • Multi-Agent Synthesis")
        for agent_name in [
            "1. persona_agent",
            "2. interview_agent",
            "3. product_testing_agent",
            "4. journey_simulation_agent",
            "5. synthesis_agent",
        ]:
            st.markdown(
                f"<div class='agent-pill'><span>{agent_name}</span><span style='color:#00f5d4; font-weight:700;'>READY</span></div>",
                unsafe_allow_html=True,
            )

        st.markdown("---")
        st.info(f"**Target Segment:** {verdict_data['segment']}")
        if verdict_data["tone"] == "emerald":
            st.success(f"**Executive Verdict:** {verdict_data['verdict']} ({verdict_data['composite_fit']}% Fit)")
        elif verdict_data["tone"] == "amber":
            st.warning(f"**Executive Verdict:** {verdict_data['verdict']} ({verdict_data['composite_fit']}% Fit)")
        else:
            st.error(f"**Executive Verdict:** {verdict_data['verdict']} ({verdict_data['composite_fit']}% Fit)")

        active_recs = st.session_state.llm_recommendations or verdict_data["recommendations"]
        top_feat = max(feature_details, key=lambda x: x["probability"])
        weak_feat = min(feature_details, key=lambda x: x["probability"])
        recs_html = "".join(f"<li style='margin-bottom:0.35rem;'>{r}</li>" for r in active_recs)

        st.markdown(
            f"""
            <div class="glass-card" style="border-color: rgba(0, 245, 212, 0.55);">
                <div style="font-size:0.75rem; font-family:'JetBrains Mono', monospace; color:#00f5d4; letter-spacing:0.05em;">
                    EXECUTIVE RECOMMENDATION SUMMARY
                </div>
                <div style="font-size:0.86rem; color:#ccfbf1; margin:0.45rem 0 0.65rem 0;">
                    <b>Top Driver:</b> {top_feat['feature']} ({int(top_feat['probability']*100)}%) &nbsp;|&nbsp;
                    <b>Primary Blocker:</b> {weak_feat['feature']} ({int(weak_feat['probability']*100)}%)
                </div>
                <ul style="margin:0; padding-left:1.2rem; font-size:0.86rem; color:#ffffff;">
                    {recs_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("---")
        pdf_bytes = build_executive_pdf_bytes(
            user, psychology, feature_details, verdict_data, active_recs, scenario
        )
        if pdf_bytes:
            st.download_button(
                "Download Executive PDF Report",
                data=pdf_bytes,
                file_name=f"PersonaPulse_{user['name']}_Report.pdf",
                mime="application/pdf",
                width="stretch",
                type="primary",
            )
        else:
            st.caption("Install `reportlab` (`pip install reportlab`) to enable one-click PDF export.")


# -----------------------------------------------------------------------------
# TAB 5: FEEDBACK ANALYTICS & EXPERIMENT AUDIT TRAIL (MODULE 9)
# -----------------------------------------------------------------------------
with tab5:
    col_fb, col_json = st.columns([1.3, 1])

    with col_fb:
        st.subheader("Module 9 • Feedback Sentiment & Feature Scorecard")
        enriched_df, summary_df = run_feedback_analysis(st.session_state.feedback_records)
        st.bar_chart(summary_df.set_index("feature")["avg_rating"], color="#00bbf9", height=210)
        st.dataframe(summary_df, width="stretch", hide_index=True)

        with st.form("add_feedback_form", clear_on_submit=True):
            st.markdown("**Log New User Feedback Entry**")
            f1, f2, f3 = st.columns([1.2, 1.5, 1])
            fb_user = f1.text_input("User ID", value=f"User{len(st.session_state.feedback_records) + 1}")
            fb_feat = f2.selectbox("Feature", FEATURES + ["Free delivery"])
            fb_rate = f3.selectbox("Rating", [5, 4, 3, 2, 1], index=1)
            fb_comment = st.text_input("Feedback Comment", placeholder="e.g. Great rewards, though checkout could be faster.")
            if st.form_submit_button("Submit Feedback", type="primary"):
                if fb_user and fb_comment:
                    st.session_state.feedback_records.append(
                        {"user": fb_user, "feature": fb_feat, "rating": int(fb_rate), "feedback": fb_comment}
                    )
                    st.rerun()

        st.markdown("**All Feedback Records**")
        st.dataframe(enriched_df, width="stretch", hide_index=True)

    with col_json:
        st.subheader("Experiment Audit Trail (`experiment_results.json`)")
        exp_records = load_experiment_log()
        if not exp_records:
            exp_records = append_experiment_log(
                1000,
                "Initial baseline experiment: Free delivery and fast loading times achieved a 75% pass rate.",
            )
        json_str = json.dumps(exp_records, indent=4)
        st.download_button(
            "Download experiment_results.json",
            data=json_str,
            file_name="experiment_results.json",
            mime="application/json",
            width="stretch",
        )
        st.code(json_str, language="json")