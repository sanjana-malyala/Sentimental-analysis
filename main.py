import argparse
import os
import re
import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob
import nltk
from nltk.corpus import stopwords

# Download stopwords
nltk.download('stopwords')

stop_words = set(stopwords.words('english'))


def parse_args():
    parser = argparse.ArgumentParser(
        description="Analyze tweet sentiment from a CSV file.",
    )
    parser.add_argument(
        "--input",
        default="data/sample_tweets.csv",
        help="Input CSV path with a tweet column",
    )
    parser.add_argument(
        "--output",
        default="outputs/tweets_sentiment.csv",
        help="Output CSV path for sentiment results",
    )
    return parser.parse_args()

# Function to clean text
def clean_tweet(text):

    text = text.lower()

    text = re.sub(r"http\S+", "", text)

    text = re.sub(r"@\w+", "", text)

    text = re.sub(r"#", "", text)

    text = re.sub(r"[^a-zA-Z\s]", "", text)

    words = text.split()

    words = [word for word in words if word not in stop_words]

    return " ".join(words)


# Function to get sentiment polarity
def get_polarity(text):

    return TextBlob(text).sentiment.polarity


# Function to classify sentiment
def classify_sentiment(score):

    if score > 0:
        return "Positive"

    elif score < 0:
        return "Negative"

    else:
        return "Neutral"


args = parse_args()

# Load tweets
df = pd.read_csv(args.input)

results = []

# Analyze tweets
for tweet in df["tweet"]:

    cleaned_text = clean_tweet(tweet)

    polarity = get_polarity(cleaned_text)

    sentiment = classify_sentiment(polarity)

    results.append({
        "tweet": tweet,
        "cleaned_tweet": cleaned_text,
        "polarity": polarity,
        "sentiment": sentiment
    })


# Create dataframe
result_df = pd.DataFrame(results)

# Save output CSV
output_dir = os.path.dirname(args.output)
if output_dir:
    os.makedirs(output_dir, exist_ok=True)

result_df.to_csv(
    args.output,
    index=False
)

# Print results
print(result_df)

# Plot graph
sentiment_counts = result_df["sentiment"].value_counts()

sentiment_counts.plot(kind="bar")

plt.title("Twitter Sentiment Analysis")

plt.xlabel("Sentiment")

plt.ylabel("Count")

plt.show()
