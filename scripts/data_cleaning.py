import os
import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from dotenv import load_dotenv

# Load environment variables (for consistency)
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
load_dotenv(dotenv_path)

# Make sure stopwords are available
nltk.download("stopwords")

# Paths
RAW_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'supply_chain_news.csv')
CLEAN_DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'supply_chain_news_clean.csv')

# Load data
df = pd.read_csv(RAW_DATA_PATH)

# Remove duplicates and NaNs
df.drop_duplicates(subset=["title", "description"], inplace=True)
df.dropna(subset=["title", "description"], inplace=True)

# Prepare stopwords
stop_words = set(stopwords.words("english"))

def clean_text(text):
    text = text.lower()
    text = re.sub(r"http\S+", "", text)  # Remove URLs
    text = re.sub(r"[^a-z\s]", "", text)  # Keep only letters and spaces
    tokens = text.split()
    tokens = [word for word in tokens if word not in stop_words]
    return " ".join(tokens)

# Apply cleaning
df["clean_title"] = df["title"].apply(clean_text)
df["clean_description"] = df["description"].apply(clean_text)

# Save cleaned data
df.to_csv(CLEAN_DATA_PATH, index=False)
print(f"✅ Cleaned data saved to {CLEAN_DATA_PATH}")
