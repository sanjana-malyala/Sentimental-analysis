#!/usr/bin/env python3
"""Convert TweetClaw exports into the sample tweet CSV shape."""

import argparse
import csv
import json
import os
from typing import Any


TEXT_FIELDS = (
    "tweet",
    "text",
    "full_text",
    "fullText",
    "content",
    "body",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a TweetClaw JSON, JSONL, or CSV export to a tweet CSV.",
    )
    parser.add_argument("input", help="TweetClaw export path")
    parser.add_argument(
        "--output",
        default="data/tweetclaw_tweets.csv",
        help="Output CSV path with a single tweet column",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace an existing output file",
    )
    return parser.parse_args()


def unwrap_records(payload: Any) -> list[Any]:
    if isinstance(payload, list):
        return payload
    if not isinstance(payload, dict):
        return []
    for key in ("tweets", "posts", "results", "data", "items"):
        value = payload.get(key)
        if isinstance(value, list):
            return value
    return [payload]


def load_json_records(path: str) -> list[Any]:
    with open(path, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return unwrap_records(payload)


def load_jsonl_records(path: str) -> list[Any]:
    records: list[Any] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                records.extend(unwrap_records(json.loads(stripped)))
            except json.JSONDecodeError as error:
                message = f"Invalid JSON on line {line_number}: {error.msg}"
                raise ValueError(message) from error
    return records


def load_csv_records(path: str) -> list[Any]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def load_records(path: str) -> list[Any]:
    extension = os.path.splitext(path)[1].lower()
    if extension == ".json":
        return load_json_records(path)
    if extension in {".jsonl", ".ndjson"}:
        return load_jsonl_records(path)
    if extension == ".csv":
        return load_csv_records(path)
    raise ValueError("Use a .json, .jsonl, .ndjson, or .csv export file")


def record_text(record: Any) -> str:
    if not isinstance(record, dict):
        return ""
    for field in TEXT_FIELDS:
        value = record.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def convert_records(records: list[Any]) -> list[str]:
    tweets: list[str] = []
    seen: set[str] = set()
    for record in records:
        text = record_text(record)
        if not text or text in seen:
            continue
        seen.add(text)
        tweets.append(text)
    return tweets


def write_tweets(path: str, tweets: list[str], overwrite: bool) -> None:
    if os.path.exists(path) and not overwrite:
        message = f"Output already exists: {path}. Use --overwrite to replace it."
        raise ValueError(message)
    output_dir = os.path.dirname(path)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=("tweet",))
        writer.writeheader()
        for tweet in tweets:
            writer.writerow({"tweet": tweet})


def main() -> int:
    args = parse_args()
    records = load_records(args.input)
    tweets = convert_records(records)
    if not tweets:
        raise ValueError("No tweet text found in the export")
    write_tweets(args.output, tweets, args.overwrite)
    print(f"Wrote {len(tweets)} tweets to {args.output}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ValueError as error:
        print(error)
        raise SystemExit(1)
