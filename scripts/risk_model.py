import pandas as pd
import os
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_PATH = os.path.join(BASE_DIR, "..", "data", "supply_chain_news_analyzed.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "..", "data", "supply_chain_risk_assessment.csv")

RISK_KEYWORDS = [
    "shortage", "delay", "strike", "cyberattack", "disruption",
    "shutdown", "recall", "protest", "war", "conflict",
    "accident", "fire", "flood", "storm", "bankruptcy"
]

def calculate_risk(row):
    score = 0

    # Sentiment-based risk
    if row.get("sentiment") == "Negative":
        score += 40
    elif row.get("sentiment") == "Neutral":
        score += 10

    # Keyword-based risk
    text_to_check = f"{row.get('title', '')} {row.get('description', '')} {row.get('summary', '')}".lower()
    for keyword in RISK_KEYWORDS:
        if keyword in text_to_check:
            score += 15

    # Recency bonus (last 7 days → higher risk weight)
    pub_date = row.get("publishedAt")
    if pd.notnull(pub_date):
        if pub_date.tzinfo is None:
            pub_date = pub_date.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        days_diff = (now - pub_date).days
        if days_diff <= 7:
            score += 20
        elif days_diff <= 30:
            score += 10

    return min(score, 100)

def main():
    if not os.path.exists(INPUT_PATH):
        raise FileNotFoundError(f"❌ Input file not found: {INPUT_PATH}")

    df = pd.read_csv(INPUT_PATH)

    # Ensure datetime parsing with UTC
    if "publishedAt" in df.columns:
        df["publishedAt"] = pd.to_datetime(df["publishedAt"], errors="coerce", utc=True)

    # Clean title for merging
    df["title"] = df["title"].astype(str).str.strip().str.lower()

    # Calculate risk score
    df["risk_score"] = df.apply(calculate_risk, axis=1)

    # Categorize risk
    df["risk_level"] = pd.cut(
        df["risk_score"],
        bins=[-1, 30, 60, 100],
        labels=["Low", "Medium", "High"]
    )

    # Save only necessary columns for dashboard merging
    risk_df = df[["title", "risk_score", "risk_level"]].copy()
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    risk_df.to_csv(OUTPUT_PATH, index=False)

    print(f"✅ Risk assessment complete. Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
