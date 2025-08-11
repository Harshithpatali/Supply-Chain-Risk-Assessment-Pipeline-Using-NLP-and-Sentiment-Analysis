import streamlit as st
import pandas as pd
import os

DATA_PATH = os.path.join("data", "supply_chain_news_analyzed.csv")
RISK_PATH = os.path.join("data", "supply_chain_risk_assessment.csv")

@st.cache_data
def load_data():
    if not os.path.exists(DATA_PATH):
        st.error(f"Data file not found at {DATA_PATH}. Please run the analysis scripts first.")
        return pd.DataFrame()

    df = pd.read_csv(DATA_PATH)

    # Clean titles for merge
    df["title"] = df["title"].astype(str).str.strip().str.lower()

    # Merge risk data if available
    if os.path.exists(RISK_PATH):
        risk_df = pd.read_csv(RISK_PATH)
        risk_df["title"] = risk_df["title"].astype(str).str.strip().str.lower()
        df = df.merge(risk_df, on="title", how="left")

    # Ensure datetime column
    if "publishedAt" in df.columns:
        df["publishedAt"] = pd.to_datetime(df["publishedAt"], errors="coerce")
        df["publishedAt"] = df["publishedAt"].dt.tz_localize(None)

    # Fill missing columns
    if "sentiment" not in df.columns:
        df["sentiment"] = "Unknown"
    if "summary" not in df.columns:
        df["summary"] = ""
    if "risk_score" not in df.columns:
        df["risk_score"] = 0.0
    else:
        df["risk_score"] = df["risk_score"].fillna(0.0)

    if "risk_level" not in df.columns:
        df["risk_level"] = "Unknown"
    else:
        df["risk_level"] = df["risk_level"].fillna("Unknown")

    return df

df = load_data()

if df.empty:
    st.stop()

st.sidebar.header("Filters")
start_date = st.sidebar.date_input(
    "Start date", value=df["publishedAt"].min().date() if "publishedAt" in df else None)
end_date = st.sidebar.date_input(
    "End date", value=df["publishedAt"].max().date() if "publishedAt" in df else None)
sentiment_filter = st.sidebar.multiselect(
    "Select sentiment", options=df["sentiment"].unique(), default=df["sentiment"].unique())
risk_filter = st.sidebar.multiselect(
    "Select risk level", options=df["risk_level"].unique(), default=df["risk_level"].unique())

if "publishedAt" in df.columns:
    df = df[(df["publishedAt"].dt.date >= start_date) & (df["publishedAt"].dt.date <= end_date)]

df = df[df["sentiment"].isin(sentiment_filter)]
df = df[df["risk_level"].isin(risk_filter)]

st.title("📊 Supply Chain Risk Dashboard")
st.write(f"Total articles: {len(df)}")

# Average risk score metric
avg_risk = df["risk_score"].mean()
st.metric(label="Average Risk Score", value=f"{avg_risk:.2f}")

st.subheader("Sentiment Distribution")
st.bar_chart(df["sentiment"].value_counts())

st.subheader("Risk Level Distribution")
st.bar_chart(df["risk_level"].value_counts())

st.subheader("Filtered Articles")
st.dataframe(df[["publishedAt", "title", "sentiment", "risk_score", "risk_level", "summary"]])
