import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os

# ── CONFIG ────────────────────────────────────────────────────────────────────
API_KEY = os.environ.get("NEWS_API_KEY", "YOUR_API_KEY_HERE")
BASE_URL = "https://newsapi.org/v2/everything"

QUERIES = {
    "solar":      "solar energy",
    "wind":       "wind energy",
    "policy":     "renewable energy policy regulation",
    "investment": "renewable energy investment funding",
    "hydrogen":   "green hydrogen energy",
}

DAYS_BACK = 28
PAGE_SIZE = 100
OUTPUT_FILE = "renewable_news_raw.csv"

def fetch_articles(query, label):
    from_date = (datetime.now() - timedelta(days=DAYS_BACK)).strftime("%Y-%m-%d")

    params = {
        "q":        query,
        "from":     from_date,
        "language": "en",
        "sortBy":   "publishedAt",
        "pageSize": PAGE_SIZE,
        "apiKey":   API_KEY,
    }

    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    articles = data.get("articles", [])
    print(f"  [{label}] fetched {len(articles)} articles")

    results = []
    for a in articles:
        results.append({
            "subtopic":     label,
            "title":        a.get("title", ""),
            "description":  a.get("description", ""),
            "source":       a.get("source", {}).get("name", ""),
            "published_at": a.get("publishedAt", ""),
            "url":          a.get("url", ""),
        })
    return results

def main():
    if API_KEY == "YOUR_API_KEY_HERE":
        print("ERROR: Please set your NewsAPI key.")
        print("  Run this in your terminal: export NEWS_API_KEY=your_key_here")
        return

    print(f"\nFetching renewable energy news — last {DAYS_BACK} days\n")
    all_articles = []

    for label, query in QUERIES.items():
        articles = fetch_articles(query, label)
        all_articles.extend(articles)
        time.sleep(1)

    df = pd.DataFrame(all_articles)

    before = len(df)
    df = df.drop_duplicates(subset="title")
    print(f"\nDeduplication: {before} → {len(df)} articles")

    df["published_at"] = pd.to_datetime(df["published_at"], utc=True, errors="coerce")
    df["date"] = df["published_at"].dt.date
    df["week"] = df["published_at"].dt.to_period("W").astype(str)

    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSaved {len(df)} articles to {OUTPUT_FILE}")
    print(f"\nArticles by subtopic:\n{df['subtopic'].value_counts().to_string()}")


if __name__ == "__main__":
    main()