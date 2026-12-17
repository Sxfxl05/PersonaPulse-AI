from io import BytesIO
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# =============================================================================
# 1. STRUCTURED PERSONA & FEEDBACK DATA
# =============================================================================
PERSONAS = [
    {
        "name": "John Doe",
        "age": 30,
        "occupation": "Software Engineer",
        "budget": "low",
    },
    {
        "name": "Jane Smith",
        "age": 25,
        "occupation": "Data Scientist",
        "budget": "medium",
    },
]

FEEDBACK_RECORDS = [
    {"user": "John Doe", "feature": "User Interface", "rating": 4, "comment": "The interface is intuitive and easy to use."},
    {"user": "John Doe", "feature": "Performance", "rating": 5, "comment": "The application runs smoothly without any lag."},
    {"user": "John Doe", "feature": "Features", "rating": 3, "comment": "Some features are missing that I would like to see."},
    {"user": "Jane Smith", "feature": "Usability", "rating": 4, "comment": "The application is easy to use and provides a good user experience."},
    {"user": "Jane Smith", "feature": "Support", "rating": 2, "comment": "The support team is not responsive and takes too long to resolve issues."},
    {"user": "Jane Smith", "feature": "Security", "rating": 5, "comment": "The application has strong security measures in place to protect user data."},
]


# =============================================================================
# 2. PANDAS AGGREGATION & HIGH-DPI CHART GENERATION
# =============================================================================
def analyze_feedback(records: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregates feature ratings and flags low-scoring pain points."""
    df = pd.DataFrame(records)
    summary = (
        df.groupby("feature", as_index=False)
        .agg(avg_rating=("rating", "mean"), response_count=("comment", "count"))
        .sort_values(by="avg_rating", ascending=False)
    )
    summary["avg_rating"] = summary["avg_rating"].round(2)
    summary["status"] = summary["avg_rating"].apply(
        lambda r: "Strong" if r >= 4.0 else ("Moderate" if r >= 3.0 else "Needs Attention")
    )
    return df, summary


def build_rating_chart(summary: pd.DataFrame, chart_path: str = "feature_rating_analysis.png") -> BytesIO:
    """Renders a clean bar chart saved to disk and returned as an in-memory buffer."""
    fig, ax = plt.subplots(figsize=(7.5, 4.0), dpi=180)
    bar_colors = [
        "#0d9488" if r >= 4.0 else ("#f59e0b" if r >= 3.0 else "#e11d48")
        for r in summary["avg_rating"]
    ]

    bars = ax.bar(summary["feature"], summary["avg_rating"], color=bar_colors, width=0.55)
    ax.set_title("Feature Rating Analysis — Average Score by Feature", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Average Rating (1–5)", fontsize=10)
    ax.set_ylim(0, 5.5)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.xticks(rotation=20, ha="right", fontsize=9)

    for bar, val in zip(bars, summary["avg_rating"]):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 0.12,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=9,
            fontweight="bold",
        )

    plt.tight_layout()
    plt.savefig(chart_path)

    img_buffer = BytesIO()
    plt.savefig(img_buffer, format="png")
    plt.close(fig)
    img_buffer.seek(0)
    return img_buffer


# =============================================================================
# 3. REPORTLAB EXECUTIVE PDF GENERATOR
# =============================================================================
def generate_pdf_report(
    personas: list[dict],
    df: pd.DataFrame,
    summary: pd.DataFrame,
    chart_buffer: BytesIO,
    output_pdf: str = "feature_rating_report.pdf",
) -> Path:
    """Builds a formatted executive PDF report with summary table, chart, and persona profiles."""
    doc = SimpleDocTemplate(
        output_pdf,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
    )
    styles = getSampleStyleSheet()
    section_style = ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#0f766e"),
        spaceBefore=12,
        spaceAfter=6,
    )

    content = []

    # Title & Executive Overview
    content.append(Paragraph("PersonaPulse AI — Feature Rating & Persona Report", styles["Title"]))
    overall_avg = df["rating"].mean()
    content.append(
        Paragraph(
            f"<b>Total Responses:</b> {len(df)} &nbsp;|&nbsp; "
            f"<b>Features Evaluated:</b> {len(summary)} &nbsp;|&nbsp; "
            f"<b>Overall Mean Rating:</b> {overall_avg:.2f} / 5.00",
            styles["Normal"],
        )
    )
    content.append(Spacer(1, 14))

    # Feature Summary Table
    content.append(Paragraph("1. Feature Scorecard Summary", section_style))
    table_data = [["Feature", "Avg Rating", "Responses", "Status"]]
    for _, row in summary.iterrows():
        table_data.append([row["feature"], f"{row['avg_rating']:.2f}", str(row["response_count"]), row["status"]])

    score_table = Table(table_data, colWidths=[180, 90, 90, 140])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f766e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (1, 0), (2, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdfa")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    content.append(score_table)
    content.append(Spacer(1, 16))

    # Embedded Rating Chart
    content.append(Paragraph("2. Visual Rating Breakdown", section_style))
    content.append(Image(chart_buffer, width=480, height=255))
    content.append(Spacer(1, 14))

    # Persona Interview Profiles
    content.append(Paragraph("3. Synthetic Participant Profiles", section_style))
    for person in personas:
        content.append(
            Paragraph(
                f"<b>{person['name']}</b> — Age: {person['age']} | "
                f"Occupation: {person['occupation']} | Budget: {person['budget'].upper()}",
                styles["Normal"],
            )
        )
        content.append(Spacer(1, 6))

    doc.build(content)
    return Path(output_pdf)


if __name__ == "__main__":
    feedback_df, summary_df = analyze_feedback(FEEDBACK_RECORDS)
    print(summary_df.to_string(index=False))
    chart_buf = build_rating_chart(summary_df)
    pdf_path = generate_pdf_report(PERSONAS, feedback_df, summary_df, chart_buf)
    print(f"\nGenerated chart & PDF successfully: {pdf_path.resolve()}")