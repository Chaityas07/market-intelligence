import os
import json
import pyarrow as pa
import pyarrow.parquet as pq
import  pandas as pd
from utils.constant import RAW_DIR, PROCESSED_DIR

def write_tweet(hashtag: str, tweet: dict, run_date: str):
    hashtag_clean = hashtag.lstrip("#")

    out_dir = os.path.join("data/raw", hashtag_clean)
    os.makedirs(out_dir, exist_ok=True)

    out_path = os.path.join(
        out_dir,
        f"{hashtag_clean}_{run_date}.jsonl"
    )

    with open(out_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(tweet, ensure_ascii=False) + "\n")



def write_tweet1(hashtag: str, tweet: dict):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, f"{hashtag.lstrip('#')}.jsonl")

    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(tweet, ensure_ascii=False) + "\n")


def convert_jsonl_to_parquet():



    for hashtag in os.listdir(RAW_DIR):
        raw_dir = os.path.join(RAW_DIR, hashtag)
        if not os.path.isdir(raw_dir):
            continue

        for file in os.listdir(raw_dir):
            if not file.endswith(".jsonl"):
                continue

            date_part = file.replace(f"{hashtag}_", "").replace(".jsonl", "")
            parquet_dir = os.path.join(PROCESSED_DIR, hashtag)
            os.makedirs(parquet_dir, exist_ok=True)

            parquet_path = os.path.join(
                parquet_dir,
                f"{hashtag}_{date_part}.parquet"
            )


            if os.path.exists(parquet_path):
                continue

            jsonl_path = os.path.join(raw_dir, file)

            rows = []
            with open(jsonl_path, "r", encoding="utf-8") as f:
                for line in f:
                    rows.append(json.loads(line))

            if not rows:
                continue

            df = pd.DataFrame(rows)
            table = pa.Table.from_pandas(df, preserve_index=False)
            pq.write_table(table, parquet_path, compression="snappy")

            print(f"[INFO] Created {parquet_path}")

