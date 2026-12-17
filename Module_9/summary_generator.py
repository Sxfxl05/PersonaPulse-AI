import pandas as pd

DEFAULT_FEEDBACK = [
    {
        "user": "User1",
        "feedback": "I love the new interface, it's very intuitive and user-friendly.",
        "feature": "Free delivery",
        "rating": 5,
    },
    {
        "user": "User2",
        "feedback": "The app is too slow and crashes frequently.",
        "feature": "Fast loading times",
        "rating": 2,
    },
    {
        "user": "User3",
        "feedback": "I appreciate the cashback rewards, but the process is confusing.",
        "feature": "Cashback rewards",
        "rating": 3,
    },
    {
        "user": "User4",
        "feedback": "The search functionality is robust and helps me find products quickly.",
        "feature": "Robust search functionality",
        "rating": 4,
    },
    {
        "user": "User5",
        "feedback": "The navigation is intuitive, but I wish there were more customization options.",
        "feature": "Intuitive navigation",
        "rating": 4,
    },
]

NEGATIVE_CUES = ("slow", "crash", "crashes", "confusing", "broken", "bug", "terrible", "frustrating")
MIXED_CUES = ("but", "wish", "however", "though", "could be better")


def _classify_sentiment(text, rating):
    lower = (text or "").lower()
    if rating <= 2 or any(w in lower for w in NEGATIVE_CUES) and rating < 4:
        if any(w in lower for w in MIXED_CUES) and rating >= 3:
            return "Mixed / Friction"
        return "Negative"
    if any(w in lower for w in MIXED_CUES) or rating == 3:
        return "Mixed / Friction"
    return "Positive"


def analyze_feedback(records=DEFAULT_FEEDBACK):
    """Builds an enriched DataFrame and feature-level summary table."""
    if not records:
        empty_df = pd.DataFrame(columns=["user", "feedback", "feature", "rating", "sentiment"])
        return empty_df, pd.DataFrame()

    df = pd.DataFrame(records).copy()
    df["sentiment"] = [
        _classify_sentiment(row["feedback"], row["rating"]) for _, row in df.iterrows()
    ]

    summary = (
        df.groupby("feature", as_index=False)
        .agg(
            avg_rating=("rating", "mean"),
            responses=("rating", "count"),
            dominant_sentiment=("sentiment", lambda s: s.mode().iloc[0]),
            sample_comment=("feedback", "first"),
        )
        .sort_values(by="avg_rating", ascending=True)
        .reset_index(drop=True)
    )
    summary["avg_rating"] = summary["avg_rating"].round(2)
    return df, summary


if __name__ == "__main__":
    enriched_df, feature_summary = analyze_feedback()
    print("--- Enriched Feedback ---")
    print(enriched_df[["user", "feature", "rating", "sentiment"]])
    print("\n--- Feature Summary (Lowest Rating First) ---")
    print(feature_summary.to_string(index=False))