import pandas as pd
import numpy as np
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

INPUT_FILE  = "renewable_news_raw.csv"
OUTPUT_FILE = "renewable_news_scored.csv"

def score_articles(df):
    analyser = SentimentIntensityAnalyzer()

    df["text"] = (
        df["title"].fillna("") + ". " + df["description"].fillna("")
    ).str.strip()

    scores = df["text"].apply(lambda t: analyser.polarity_scores(t))

    df["sentiment_pos"]      = scores.apply(lambda s: s["pos"])
    df["sentiment_neg"]      = scores.apply(lambda s: s["neg"])
    df["sentiment_neu"]      = scores.apply(lambda s: s["neu"])
    df["sentiment_compound"] = scores.apply(lambda s: s["compound"])

    df["sentiment_label"] = df["sentiment_compound"].apply(
        lambda c: "positive" if c >= 0.05 else ("negative" if c <= -0.05 else "neutral")
    )

    return df

SUBTOPIC_WEIGHTS = {
    "investment": 1.0,
    "policy":     0.85,
    "hydrogen":   0.80,
    "solar":      0.70,
    "wind":       0.70,
}

POSITIVE_KEYWORDS = [
    "funding", "investment", "grant", "growth", "record", "breakthrough",
    "expansion", "deploy", "milestone", "contract", "billion", "approved",
]

NEGATIVE_KEYWORDS = [
    "delay", "cut", "risk", "crisis", "opposition", "rejected", "stalled",
    "subsidy cut", "uncertainty", "loss", "failure", "cancelled",
]


def keyword_boost(text):
    text_lower = text.lower()
    boost  = sum(0.05 for kw in POSITIVE_KEYWORDS if kw in text_lower)
    boost -= sum(0.05 for kw in NEGATIVE_KEYWORDS if kw in text_lower)
    return np.clip(boost, -0.3, 0.3)


def investment_signal(row):
    weight     = SUBTOPIC_WEIGHTS.get(row["subtopic"], 0.70)
    raw        = (row["sentiment_compound"] * weight) + row["keyword_boost"]
    normalised = (raw + 1.3) / 2.6 * 100
    return round(np.clip(normalised, 0, 100), 1)


def score_investment_signal(df):
    df["keyword_boost"]      = df["text"].apply(keyword_boost)
    df["investment_signal"]  = df.apply(investment_signal, axis=1)
    return df

def aggregate_weekly(df):
    agg = (
        df.groupby(["subtopic", "week"])
        .agg(
            article_count         = ("title", "count"),
            avg_sentiment         = ("sentiment_compound", "mean"),
            avg_investment_signal = ("investment_signal", "mean"),
            pct_positive          = ("sentiment_label", lambda x: (x == "positive").mean() * 100),
            pct_negative          = ("sentiment_label", lambda x: (x == "negative").mean() * 100),
        )
        .reset_index()
        .round(2)
    )
    return agg


def main():
    print("Loading articles...")
    df = pd.read_csv(INPUT_FILE)
    print(f"  {len(df)} articles loaded")

    print("Scoring sentiment...")
    df = score_articles(df)

    print("Scoring investment signal...")
    df = score_investment_signal(df)

    df.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved scored articles to {OUTPUT_FILE}")

    weekly = aggregate_weekly(df)
    weekly.to_csv("renewable_weekly_aggregated.csv", index=False)
    print(f"Saved weekly aggregation to renewable_weekly_aggregated.csv")

    print("\n── Summary by Subtopic ──────────────────────")
    summary = (
        df.groupby("subtopic")
        .agg(
            articles      = ("title", "count"),
            avg_sentiment = ("sentiment_compound", "mean"),
            avg_signal    = ("investment_signal", "mean"),
            pct_positive  = ("sentiment_label", lambda x: f"{(x=='positive').mean()*100:.0f}%"),
        )
        .round(3)
    )
    print(summary.to_string())


if __name__ == "__main__":
    main()