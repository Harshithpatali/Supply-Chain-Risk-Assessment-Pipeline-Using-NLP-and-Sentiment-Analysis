import pandas as pd
from textblob import TextBlob
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "supply_chain_news_clean.csv")
OUTPUT_PATH = os.path.join(BASE_DIR, "..", "data", "supply_chain_news_analyzed.csv")

def analyze_sentiment(text):
    """Return Positive, Negative, or Neutral based on polarity."""
    if not isinstance(text, str) or not text.strip():
        return "Neutral"
    polarity = TextBlob(text).sentiment.polarity
    if polarity > 0.05:
        return "Positive"
    elif polarity < -0.05:
        return "Negative"
    else:
        return "Neutral"

def summarize_text(text, max_words=30):
    """Basic extractive summarization: return first few sentences."""
    if not isinstance(text, str) or not text.strip():
        return ""
    sentences = text.split(". ")
    summary = ". ".join(sentences[:2])  # first 2 sentences
    words = summary.split()
    if len(words) > max_words:
        summary = " ".join(words[:max_words]) + "..."
    return summary

def main():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(f"❌ Input file not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # Ensure publishedAt is datetime
    if "publishedAt" in df.columns:
        df["publishedAt"] = pd.to_datetime(df["publishedAt"], errors="coerce")

    # Sentiment Analysis
    df["sentiment"] = df["description"].apply(analyze_sentiment)

    # Summarization
    df["summary"] = df["content"].apply(summarize_text)

    # Save analyzed file
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"✅ Analysis complete. Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
