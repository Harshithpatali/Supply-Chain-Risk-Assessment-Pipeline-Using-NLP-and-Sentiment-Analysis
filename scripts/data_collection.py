import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timedelta
import pandas as pd


# Always load .env from the project root (one folder up from /scripts)
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
dotenv_path = os.path.abspath(dotenv_path)  # Make it an absolute path
print(f"📂 Loading .env from: {dotenv_path}")

if os.path.exists(dotenv_path):
    load_dotenv(dotenv_path)
else:
    raise FileNotFoundError(f".env file not found at {dotenv_path}")

# Now try to get the key
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
if not NEWS_API_KEY:
    raise ValueError("NEWS_API_KEY not found. Check your .env file.")

def fetch_news(query="supply chain disruption", days_back=7):
    url = "https://newsapi.org/v2/everything"
    date_from = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

    params = {
        "q": query,
        "from": date_from,
        "sortBy": "publishedAt",
        "apiKey": NEWS_API_KEY,
        "language": "en",
        "pageSize": 50
    }

    response = requests.get(url, params=params)
    data = response.json()

    if data.get("status") != "ok":
        raise Exception(f"Error fetching news: {data}")

    df = pd.DataFrame(data.get("articles", []))
    df["fetched_at"] = datetime.now()
    return df

if __name__ == "__main__":
    news_df = fetch_news()
    os.makedirs("data", exist_ok=True)
    news_df.to_csv("data/supply_chain_news.csv", index=False)
    print(f"✅ Saved {len(news_df)} articles to data/supply_chain_news.csv")
