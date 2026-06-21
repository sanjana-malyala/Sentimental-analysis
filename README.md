# Sentimental Analysis

This project analyzes tweet text from a CSV file and writes sentiment results to
`outputs/tweets_sentiment.csv`.

## Setup

```bash
pip install -r requirements.txt
```

## Analyze Sample Tweets

```bash
python main.py
```

The default script reads `data/sample_tweets.csv`, which must include a `tweet`
column.

## Convert TweetClaw Exports

Use the optional converter when you have a reviewed TweetClaw export in JSON,
JSONL, NDJSON, or CSV format and want to run this project's existing sentiment
pipeline on those tweets:

```bash
python tweetclaw_to_sample_csv.py tweetclaw-export.json \
  --output data/tweetclaw_tweets.csv
```

Then analyze the generated file without replacing the checked-in sample:

```bash
python main.py \
  --input data/tweetclaw_tweets.csv \
  --output outputs/tweetclaw_sentiment.csv
```

The converter refuses to overwrite existing files unless you pass `--overwrite`.
