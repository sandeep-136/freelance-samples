"""Run the LeakLens checks on the UCI Student Performance data (Portuguese).

    python audit.py student-por.csv

Writes leaklens-input.csv (the file the web tool takes) and numbers.json.
leak.py is copied unchanged from github.com/sandeep-136/leaklens (app/leak.py).
"""

import json
import sys

import numpy as np
import pandas as pd

import leak

# Two columns with no signal (AUC 0.502 and 0.502 on the full data) are left out
# because the web tool reads at most 30 features.
DROPPED = ["Pstatus", "famrel"]
TARGET = "G3"
PASS_MARK = 10


def build(df):
    df = df.drop(columns=DROPPED)
    features = [c for c in df.columns if c != TARGET]
    cols = []
    for c in features:
        v = df[c]
        cols.append(pd.factorize(v)[0] if v.dtype == object else np.asarray(v, float))
    X = np.column_stack(cols)
    y = (df[TARGET] >= PASS_MARK).astype(int).values
    return features, X, y


def main(path):
    df = pd.read_csv(path, sep=";")
    features, X, y = build(df)
    rng = np.random.default_rng(1)
    split = np.zeros(len(y), bool)
    split[rng.permutation(len(y))[: len(y) * 3 // 10]] = True
    Xtr, ytr, Xte, yte = X[~split], y[~split], X[split], y[split]

    report = leak.check(features, Xtr, ytr, Xte, yte)
    flagged = {f["feature"] for f in report["findings"] if f["kind"] == "target_leak"}
    both_grades = flagged | {"G1"}
    accuracy = leak.honest_vs_leaky(Xtr, ytr, Xte, yte, features, flagged)
    accuracy_both = leak.honest_vs_leaky(Xtr, ytr, Xte, yte, features, both_grades)
    knn_all, knn_clean, copied = leak.knn1_accuracy(Xtr, ytr, Xte, yte)

    numbers = {
        "rows": int(len(y)),
        "features": len(features),
        "train_rows": int(len(Xtr)),
        "test_rows": int(len(Xte)),
        "label_rate_train": float(ytr.mean()),
        "label_rate_test": float(yte.mean()),
        "duplicate_share": report["duplicate_share"],
        "feature_auc": sorted(report["feature_auc"], key=lambda d: -d["auc"]),
        "findings": report["findings"],
        "drift_flagged": [d for d in report["drift"] if d["ks"] >= 0.2],
        "accuracy_all": accuracy["all_features"],
        "accuracy_without_flagged": accuracy["without_flagged"],
        "accuracy_without_both_grades": accuracy_both["without_flagged"],
        "knn_all": knn_all,
        "knn_without_copies": knn_clean,
        "copied_rows": copied,
        "dropped_columns": DROPPED,
    }
    print(json.dumps({k: v for k, v in numbers.items() if k not in ("feature_auc", "findings", "drift_flagged")}, indent=1))
    print("top:", [(d["feature"], round(d["auc"], 3)) for d in numbers["feature_auc"][:5]])
    print("findings:", [(f["kind"], f.get("feature")) for f in numbers["findings"]])

    out = pd.DataFrame(X, columns=features)
    out.insert(0, "label", y)
    out.insert(1, "split", np.where(split, "test", "train"))
    out.to_csv("leaklens-input.csv", index=False, float_format="%.3f")
    with open("numbers.json", "w") as fh:
        json.dump(numbers, fh, indent=1)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "student-por.csv")
