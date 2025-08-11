import os
from dotenv import load_dotenv

# Always load .env from project root
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)

news_api_key = os.getenv("17bdb839d56b42c6aa980a81dd01a3ff")

print("🔍 Checking .env loading...")
if news_api_key:
    print(f"✅ NEWS_API_KEY loaded successfully: {news_api_key[:6]}...{news_api_key[-4:]}")
else:
    print("❌ NEWS_API_KEY not found. Check .env location and format.")
