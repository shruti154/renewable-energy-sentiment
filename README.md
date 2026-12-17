# Renewable Energy Investment Signal Dashboard

## Overview

Can media sentiment serve as a lightweight real-time proxy for investment 
climate in the renewable energy sector?

This project applies NLP sentiment analysis and a composite investment 
signal model to 392 news articles collected across five subtopics — solar, 
wind, policy, investment, and green hydrogen — over a 28-day window ending 
March 2026.

---

## Key Findings

**Investment news leads on signal strength — but momentum is softening.**
The investment subtopic scored highest on the composite model (65.7/100) 
with 77% of articles classified as positive. The trend chart tells a more 
cautious story — sentiment declined consistently week-on-week across the 
observation period. Early coverage dominated by funding announcements and 
project milestones appears to be giving way to more scrutinising analysis. 
A longer observation window would help distinguish genuine cooling from 
short-term noise.

**Wind energy: low volume, high conviction.**
Despite having the fewest articles of any subtopic (65), wind scored 
second highest on the investment signal (59.8) with 74% positive coverage. 
The pattern suggests wind coverage tends to be event-driven — project 
completions, capacity records, contract awards — rather than the broader 
mixed commentary that surrounds more mainstream topics. When wind appears 
in the news, it tends to be for a concrete reason.

**Solar: the volume paradox.**
At 92 articles, solar generated the most coverage and the weakest 
sentiment score (0.186, signal 55.1). This is consistent with what happens 
to any maturing sector — more coverage means more critical analysis. Cost 
debates, grid integration challenges, and policy friction sit alongside 
positive announcements. High media volume in a mature sector should not 
be read as high confidence.

**Policy sentiment: volatile but recovering.**
Policy articles started the observation window with the lowest sentiment 
readings of any subtopic but showed a clear upward trajectory in the final 
two weeks. Regulatory news is inherently binary — approvals and rejections, 
subsidies confirmed or cut — which explains the high variance. The recovery 
trend is worth monitoring but too short to interpret conclusively at this 
stage.

**Green hydrogen: sustained optimism — but is it earned?**
Hydrogen maintained consistently positive sentiment across all four weeks 
(68% positive, avg signal 58.2) with low week-on-week variance. For a 
technology still in early commercial deployment, this sustained positivity 
raises a reasonable question — whether coverage is tracking real commercial 
progress or reflecting a narrative that has not yet been tested by the 
realities of scaling.

---

## Methodology

### Data Collection
- Source: NewsAPI — English language articles, 28-day window
- Five targeted queries across investment-relevant subtopics
- 473 raw articles collected, 392 retained after deduplication on title

### Sentiment Scoring
- Model: VADER (Valence Aware Dictionary and sEntiment Reasoner)
- Chosen for its design around short-form news text and strong performance 
  on financial and media content without requiring model training
- Input: article title + description combined per article
- Output: compound score (−1 to +1), labelled positive (≥0.05), 
  negative (≤−0.05), or neutral

### Composite Investment Signal (0–100)
```
Signal = (VADER compound × subtopic weight) + keyword boost
Normalised to 0–100
```

Subtopic weights reflect investment relevance:

| Subtopic | Weight | Rationale |
|----------|--------|-----------|
| Investment/funding | 1.00 | Most direct financial signal |
| Policy/regulation | 0.85 | Shapes investment climate |
| Green hydrogen | 0.80 | High-growth emerging sector |
| Solar / Wind | 0.70 | Mature, mainstream coverage |

Keyword adjustments boost articles containing financial momentum language 
(funding, milestone, approved, billion) and penalise risk signals 
(cancelled, delay, crisis, uncertainty).

These weights are researcher-defined based on domain reasoning. In a 
production model they would be validated empirically against actual 
investment flow data — this prototype establishes the framework and 
invites that next step.

---

## Charts

### Composite Investment Signal Score by Subtopic
![Investment Signal](chart_investment_signal.png)

### Sentiment Distribution by Subtopic
![Sentiment Distribution](chart_sentiment_distribution.png)

### Average Sentiment Score by Subtopic
![Average Sentiment](chart_avg_sentiment.png)

### Sentiment Trend Over Time
![Sentiment Trend](chart_sentiment_trend.png)

### Article Volume Over Time
![Article Volume](chart_article_volume.png)

---

## Limitations

- NewsAPI free tier returns maximum 100 results per query — larger 
  datasets would produce more stable weekly aggregates
- VADER was not trained on renewable energy domain text — sector-specific 
  terminology may not always be scored accurately
- 28-day window is too short to distinguish genuine trend shifts from noise
- Subtopic weights are hypothesis-driven, not backtested against 
  investment flow data

---

## How to Run
```bash
# Install dependencies
pip install -r requirements.txt

# Set NewsAPI key
export NEWS_API_KEY=your_key_here

# Run pipeline in order
python3 fetch_news.py
python3 analyse_sentiment.py
python3 visualise.py
```

---

## Project Structure

| File | Description |
|------|-------------|
| `fetch_news.py` | Collects articles from NewsAPI across 5 subtopics |
| `analyse_sentiment.py` | VADER scoring + composite investment signal |
| `visualise.py` | Generates 5 analytical charts |
| `renewable_news_raw.csv` | Raw collected articles |
| `renewable_news_scored.csv` | Articles with sentiment and signal scores |
| `renewable_weekly_aggregated.csv` | Weekly aggregates by subtopic |

---

## Tools and Libraries
- Python — pandas, numpy, matplotlib, seaborn
- vaderSentiment
- NewsAPI
- VS Code

---

## Skills Demonstrated
- API integration and automated data collection
- NLP sentiment analysis (VADER)
- Composite scoring model design with domain-reasoned weights
- Time-series aggregation and trend analysis
- Translating a research framework into a working analytical prototype

---

*Companion project to [Guardian Content Performance Dashboard]
(https://github.com/ShrutiM19/guardian-content-dashboard)*
