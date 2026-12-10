"""Clean a messy CSV and write a change log.

Written for the fake job postings dataset (EMSCAD): 17,880 job ads, 18 columns.
Every number this script prints is the number in the report.

    python clean.py fake_job_postings.csv --out cleaned.csv --preview 200
"""

import argparse
import json
import re

import pandas as pd

TEXT_COLUMNS = ["title", "company_profile", "description", "requirements", "benefits"]
SALARY_PATTERN = re.compile(r"^(\d+)-(\d+)$")


def normalise(text):
    """Lowercase, strip punctuation: catches rows that differ only in case or spacing."""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", str(text).lower())).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="cleaned.csv")
    ap.add_argument("--preview", type=int, default=200, help="rows written to --out")
    ap.add_argument("--log", default="cleaning-log.json")
    args = ap.parse_args()

    raw = pd.read_csv(args.input, keep_default_na=False, dtype=str)
    log = {"input_rows": len(raw), "input_columns": len(raw.columns)}

    # 1. Blank cells become real missing values, counted per column.
    blank = {c: int((raw[c] == "").sum()) for c in raw.columns}
    log["blank_before"] = {c: n for c, n in blank.items() if n}
    df = raw.replace("", pd.NA)

    # 2. job_id is an enumeration artefact, not a property of the posting.
    df = df.drop(columns=["job_id"], errors="ignore")

    # 3. Exact duplicate postings, compared on the five text fields.
    before = len(df)
    df = df.drop_duplicates(subset=TEXT_COLUMNS, keep="first")
    log["exact_duplicates_removed"] = before - len(df)

    # 4. Same posting again with only case, punctuation or spacing changed.
    joined = df[TEXT_COLUMNS].fillna("").agg(lambda r: " ".join(r), axis=1).map(normalise)
    before = len(df)
    df = df.loc[~joined.duplicated(keep="first")]
    log["near_duplicates_removed"] = before - len(df)
    log["rows_after_dedup"] = len(df)

    # 5. salary_range is text like "50000-70000". Split it into numbers.
    salary = df["salary_range"].fillna("")
    parsed = salary.str.extract(SALARY_PATTERN)
    df["salary_min"] = pd.to_numeric(parsed[0], errors="coerce")
    df["salary_max"] = pd.to_numeric(parsed[1], errors="coerce")
    filled = int(salary.ne("").sum())
    log["salary_range_filled"] = filled
    log["salary_range_parsed"] = int(df["salary_min"].notna().sum())
    log["salary_range_unparsed"] = filled - log["salary_range_parsed"]
    log["salary_range_unparsed_examples"] = sorted(
        set(salary[(salary != "") & df["salary_min"].isna()].tolist())
    )[:8]

    # 6. Flag postings too short to model on instead of deleting them.
    df["description_chars"] = df["description"].fillna("").str.len()
    log["descriptions_under_80_chars"] = int((df["description_chars"] < 80).sum())
    log["shortest_description_chars"] = int(df["description_chars"].min())

    # 7. How many of the eleven descriptive columns are still empty on each row.
    descriptive = [c for c in df.columns if c not in ("fraudulent", "salary_min", "salary_max", "description_chars")]
    df["missing_fields"] = df[descriptive].isna().sum(axis=1)
    log["rows_with_any_missing_field"] = int((df["missing_fields"] > 0).sum())

    # 8. Class balance, so nobody trains on an "accuracy" that ignores it.
    fraud = (df["fraudulent"] == "1").sum()
    log["rows"] = len(df)
    log["fraudulent_rows"] = int(fraud)
    log["fraud_rate_percent"] = round(float(fraud) / len(df) * 100, 2)

    df.head(args.preview).to_csv(args.out, index=False)
    with open(args.log, "w") as fh:
        json.dump(log, fh, indent=1)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
