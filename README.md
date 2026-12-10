# Freelance samples

Two sample deliverables, written the way I would hand them to a client: a data
cleaning report and a dataset leakage audit. Both are my own work on public
data, done to show the method rather than to claim client work.

## 1. Data cleaning report — `data-cleaning/`

**What it shows:** taking a messy file, fixing it in a way that can be checked,
and writing down what changed. 17,880 job ads in, 15,749 rows out, 2,131
duplicate postings removed, one text column split into numbers, every empty
cell counted per column instead of quietly filled in.

| File | What it is |
| --- | --- |
| `report.pdf` | Two-page report: what was wrong, what I did to each problem, two charts, and what to fix at the source |
| `sample-cleaned.csv` | The first 200 rows of the cleaned file, with the four computed columns |
| `clean.py` | The script that produced it, so next month's file runs through the same steps |
| `cleaning-log.json` | The change log the script prints: counts for every step |
| `charts/` | The two charts used in the report |
| `charts.py` | The script that drew them |

Built on the [fake job postings dataset](https://github.com/sandeep-136/fake-job-detector)
(EMSCAD, University of the Aegean), which I also used to train a fraud classifier.

## 2. Dataset leakage audit — `leak-audit/`

**What it shows:** checking a dataset before training on it. The audit found a
column that gives the answer away (G2, the second-period grade, AUC 0.961 on its
own), and measured what the leak is worth: accuracy falls from 89.7% to 84.5%
once both period-grade columns are removed.

| File | What it is |
| --- | --- |
| `report.pdf` | One-page audit: dataset and row counts, what was flagged, accuracy before and after, what to fix first |
| `screenshot.png` | The same file in the live tool |
| `audit.py` | The script that ran the checks and wrote `numbers.json` |
| `leak.py` | The checks, copied from the LeakLens repo |
| `leaklens-input.csv` | The exact file the tool was given, so the result can be reproduced |

The tool is [LeakLens](https://github.com/sandeep-136/leaklens), live at
[leaklens-uizt.onrender.com](https://leaklens-uizt.onrender.com) (free hosting, the
first load after idle can take up to a minute). Data: UCI Machine Learning
Repository, Student Performance (dataset 320).

## Reproducing

```
pip install pandas numpy matplotlib
python data-cleaning/clean.py fake_job_postings.csv --out cleaned.csv
python leak-audit/audit.py student-por.csv
```

Both scripts print the numbers that appear in the reports, so a report cannot
drift away from the file it describes.

A project by Sandeep Sagar
