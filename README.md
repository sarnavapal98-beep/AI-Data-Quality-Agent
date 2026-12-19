<div align="center">

# 🧹 AI Data-Quality Agent

### Find the errors hiding in your data, understand them in plain English, and fix them safely.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![pytest](https://img.shields.io/badge/tests-17%20passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Progress-orange?style=for-the-badge)

[Problem](#-the-problem) •
[How it works](#-how-it-works) •
[Features](#-features) •
[Real-data lessons](#-lessons-from-testing-on-real-data) •
[Run locally](#-run-locally) •
[Roadmap](#-roadmap) •
[Benchmark](#-benchmark)

</div>

---

## 🎯 The Problem

Analysts and data scientists spend a large share of their time finding and cleaning bad data. Worse, many errors go **unnoticed**, so dashboards and models quietly give wrong answers.

| What goes wrong | The silent damage |
|---|---|
| A duplicated order | Revenue is overcounted |
| `Delhi`, `delhi `, `DELHI` | One city is counted as three |
| An age of `-4` | Averages and models are skewed |
| A future order date | Time-based reports break |
| A price of `15000` among values in the hundreds | Totals and charts get distorted |

This project catches these problems automatically, explains each one in plain English, and lets a human **approve every fix** before anything changes.

## ⚙️ How it works

```mermaid
flowchart LR
    A[📁 Upload CSV] --> B[🔍 Profiler]
    B --> C[📏 Rule-based detectors]
    C --> D[📋 Issue list]
    D --> E[🤖 LLM explains the issue and picks a fix]
    E --> F[🧰 Library of predefined, tested fixes]
    F --> G{👤 User approves?}
    G -- Yes --> H[✅ Validate, then apply to a copy]
    G -- No --> I[⏭️ Skipped]
    H --> J[📊 Before / After report and cleaned CSV]
```

> **Key design decisions**
> - **Rules find** the problems (reliable and testable). The LLM **explains** them.
> - The LLM never writes code that gets executed. It only **chooses from a library of predefined, tested fixes**, and a human approves each one.
> - Fixes are validated and applied to a **copy** of the data, never the original.

## ✨ Features

| Feature | Status |
|---|:---:|
| Upload CSV, preview, dataset summary | ✅ Done |
| Column profiler (types, missing %, unique values, stats) | ✅ Done |
| Six rule-based detectors: duplicates, missing values, inconsistent categories, negative values, outliers, future dates | ✅ Done |
| Issue cards in the web app, with affected rows and explanatory notes | ✅ Done |
| 17 automated tests (pytest) | ✅ Done |
| Tuned on real data to reduce false alarms (Titanic) | ✅ Done |
| Incorrect data-type detector (e.g. text inside a number column) | 🔜 Planned |
| Invalid category values (outside an allowed list) | 🔜 Planned |
| Modular rule registry (add a rule with one function) | 🔜 Planned |
| LLM explanations of each issue | 🔜 Planned |
| Library of predefined, validated fixes | 🔜 Planned |
| Approve / reject each fix, with a history of approved changes | 🔜 Planned |
| Before / after data-quality comparison and downloadable cleaned CSV | 🔜 Planned |
| Benchmark: precision, recall, fix success rate, rules vs LLM-assisted | 🔜 Planned |

## 🔬 Lessons from testing on real data

The sample file has errors I planted myself, so passing on it proves little. I also ran the detectors on the real **Titanic passenger dataset** (891 rows, 15 columns), and the first version produced many false alarms:

| Finding on real data | What I changed |
|---|---|
| `parch` and `sibsp` (family counts) were flagged as outliers because the "normal range" collapsed to `[0, 0]` | Skip columns that hold only a few repeated whole numbers |
| Elderly passengers and expensive tickets were flagged as outliers | Use a wider threshold (3 × IQR instead of 1.5 × IQR) so only extreme values count |
| 107 "duplicate rows" were reported, but the data has no ID column, so identical rows can be different people | Add a warning note when no ID column exists |
| `deck` is 77% empty, which is not a mistake but a column that was rarely recorded | Add a note suggesting to drop the column, not fill it |

Result: the Titanic report went from **9 issue cards to 6**, and the remaining ones carry a note explaining the uncertainty. In Week 4 this will become a measured false-positive rate.

## 🧪 Sample data

`data/sample_messy.csv` is a small sales file with deliberately planted errors, used as a known answer key for the detectors.

<details>
<summary><b>Click to see the planted errors</b></summary>

<br>

| Error | Where |
|---|---|
| Duplicate row | Order `1007` appears twice |
| Inconsistent spellings | `Delhi`, `delhi `, `DELHI` |
| Impossible value | Age of `-4` (order `1004`) |
| Outlier | Price of `15000` (order `1005`) |
| Future date | Order `1008` dated `2027-09-30` |
| Missing values | One age (order `1006`), one price (order `1009`) |

</details>

`data/titanic.csv` is the public Titanic passenger dataset (from the [seaborn-data](https://github.com/mwaskom/seaborn-data) repository), used to check behaviour on real, unplanted data.

## 🚀 Run locally

```bash
git clone https://github.com/sarnavapal98-beep/AI-Data-Quality-Agent.git
cd AI-Data-Quality-Agent
pip install -r requirements.txt
streamlit run app.py
```

Then upload `data/sample_messy.csv` or `data/titanic.csv` in the browser.

**Run the tests**

```bash
pip install pytest
pytest
```

## 📁 Project structure

```
AI-Data-Quality-Agent/
├── app.py                    # Streamlit web app
├── conftest.py               # Lets pytest import from src/
├── src/
│   ├── profiler.py           # Column profile and dataset summary
│   └── detectors.py          # Six rule-based detectors + run_all_detectors()
├── data/
│   ├── sample_messy.csv      # Sample file with planted errors
│   └── titanic.csv           # Real dataset used for testing
├── tests/
│   ├── test_profiler.py
│   └── test_detectors.py
├── day1.ipynb                # Notebook: data exploration and detector prototypes
├── requirements.txt
└── README.md
```

## 🗺️ Roadmap

- [x] **Week 1:** upload page, profiler, six detectors, issue cards, tests, tuning on real data
- [ ] **Week 1 (remaining):** incorrect data-type detector, invalid category values, rule registry
- [ ] **Week 2:** LLM explanations, library of predefined and validated fixes
- [ ] **Week 3:** approve/reject flow, change history, cleaned CSV download, before/after comparison, deployment
- [ ] **Week 4:** benchmark on 5 public datasets, error analysis, demo GIF

## 📊 Benchmark

*Coming in Week 4.* The plan is to take 5 public datasets, inject known errors, and compare a rules-only baseline against an LLM-assisted approach. The LLM-assisted version will also review column summaries to flag subtle problems that rules miss.

| Error type | Rules-only recall | LLM-assisted recall | LLM-assisted precision |
|---|:---:|:---:|:---:|
| Duplicates | TBD | TBD | TBD |
| Category typos | TBD | TBD | TBD |
| Outliers | TBD | TBD | TBD |
| Missing values | TBD | TBD | TBD |

Also to be measured: **fix success rate** (of the fixes applied, how many removed the injected error) and the **false-positive rate** on clean data.

## 🔒 Privacy

Only column summaries and small samples will be sent to the LLM, **never the full dataset**.

## 👤 Author

**Sarnava Pal**
B.Tech CSE (Data Science)

[![GitHub](https://img.shields.io/badge/GitHub-sarnavapal98--beep-181717?style=flat-square&logo=github)](https://github.com/sarnavapal98-beep)

---

<div align="center">

⭐ If you find this project useful, consider giving it a star.

</div>
