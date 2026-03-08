import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import numpy as np

SCORED_FILE = "renewable_news_scored.csv"
WEEKLY_FILE = "renewable_weekly_aggregated.csv"

PALETTE = {
    "solar":      "#F4A300",
    "wind":       "#4A90D9",
    "policy":     "#7B68EE",
    "investment": "#2ECC71",
    "hydrogen":   "#1ABC9C",
}

sns.set_theme(style="whitegrid", font_scale=1.1)


def chart_sentiment_distribution(df):
    counts = (
        df.groupby(["subtopic", "sentiment_label"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=["positive", "neutral", "negative"])
    )
    pct = counts.div(counts.sum(axis=1), axis=0) * 100

    fig, ax = plt.subplots(figsize=(10, 5))
    pct.plot(
        kind="bar", stacked=True, ax=ax,
        color=["#2ECC71", "#BDC3C7", "#E74C3C"],
        edgecolor="white", linewidth=0.5
    )
    ax.set_title("Sentiment Distribution by Energy Subtopic",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("")
    ax.set_ylabel("Percentage of Articles (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter())
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.legend(title="Sentiment", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig("chart_sentiment_distribution.png", dpi=150)
    plt.close()
    print("  Saved chart_sentiment_distribution.png")


def chart_avg_sentiment(df):
    avg = df.groupby("subtopic")["sentiment_compound"].mean().sort_values(ascending=True)
    colors = [PALETTE.get(s, "#999") for s in avg.index]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(avg.index, avg.values, color=colors, edgecolor="white")
    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Average Sentiment Score by Energy Subtopic",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("VADER Compound Score (-1 = most negative, +1 = most positive)")
    ax.set_xlim(-0.5, 0.5)

    for bar, val in zip(bars, avg.values):
        ax.text(
            val + 0.01 if val >= 0 else val - 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            ha="left" if val >= 0 else "right",
            fontsize=9
        )

    plt.tight_layout()
    plt.savefig("chart_avg_sentiment.png", dpi=150)
    plt.close()
    print("  Saved chart_avg_sentiment.png")


def chart_investment_signal(df):
    avg = df.groupby("subtopic")["investment_signal"].mean().sort_values(ascending=False)
    colors = [PALETTE.get(s, "#999") for s in avg.index]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(avg.index, avg.values, color=colors, edgecolor="white", width=0.5)
    ax.axhline(50, color="grey", linewidth=0.8, linestyle="--", label="Neutral baseline (50)")
    ax.set_title("Composite Investment Signal Score by Subtopic",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_ylabel("Investment Signal Score (0-100)")
    ax.set_ylim(0, 100)
    ax.legend()

    for bar, val in zip(bars, avg.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + 1,
            f"{val:.1f}",
            ha="center", va="bottom",
            fontsize=10, fontweight="bold"
        )

    plt.tight_layout()
    plt.savefig("chart_investment_signal.png", dpi=150)
    plt.close()
    print("  Saved chart_investment_signal.png")


def chart_sentiment_trend(weekly):
    fig, ax = plt.subplots(figsize=(12, 5))

    for subtopic, group in weekly.groupby("subtopic"):
        group = group.sort_values("week")
        ax.plot(
            group["week"], group["avg_sentiment"],
            marker="o", linewidth=2, markersize=5,
            color=PALETTE.get(subtopic, "#999"), label=subtopic
        )

    ax.axhline(0, color="black", linewidth=0.6, linestyle="--")
    ax.set_title("Sentiment Trend Over Time by Subtopic",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Week")
    ax.set_ylabel("Avg VADER Compound Score")
    ax.tick_params(axis="x", rotation=30)
    ax.legend(title="Subtopic", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig("chart_sentiment_trend.png", dpi=150)
    plt.close()
    print("  Saved chart_sentiment_trend.png")


def chart_article_volume(weekly):
    pivot = weekly.pivot(
        index="week", columns="subtopic", values="article_count"
    ).fillna(0)
    colors = [PALETTE.get(c, "#999") for c in pivot.columns]

    fig, ax = plt.subplots(figsize=(12, 5))
    pivot.plot(kind="bar", stacked=True, ax=ax,
               color=colors, edgecolor="white", linewidth=0.3)
    ax.set_title("Article Volume by Subtopic Over Time",
                 fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Week")
    ax.set_ylabel("Number of Articles")
    ax.tick_params(axis="x", rotation=30)
    ax.legend(title="Subtopic", bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.savefig("chart_article_volume.png", dpi=150)
    plt.close()
    print("  Saved chart_article_volume.png")


def main():
    print("Loading data...")
    df     = pd.read_csv(SCORED_FILE)
    weekly = pd.read_csv(WEEKLY_FILE)
    print(f"  {len(df)} articles | {len(weekly)} weekly rows\n")

    print("Generating charts...")
    chart_sentiment_distribution(df)
    chart_avg_sentiment(df)
    chart_investment_signal(df)
    chart_sentiment_trend(weekly)
    chart_article_volume(weekly)

    print("\nAll 5 charts saved.")


if __name__ == "__main__":
    main()