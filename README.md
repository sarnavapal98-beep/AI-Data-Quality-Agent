<div align="center">

# 🧹 AI Data-Quality Agent

### Find the errors hiding in your data, understand them in plain English, and fix them safely.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![Status](https://img.shields.io/badge/Status-In%20Progress-orange?style=for-the-badge)

[Problem](#-the-problem) •
[How it works](#-how-it-works) •
[Features](#-features) •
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
    D --> E[🤖 LLM explains and suggests fixes]
    E --> F{👤 User approves?}
    F -- Yes --> G[✅ Fix applied to a copy]
    F -- No --> H[⏭️ Skipped]
    G --> I[📊 Before / After report]
```

> **Key design decision:** rules **find** the problems (reliable and testable), and the LLM **explains** them and proposes fixes. Nothing changes without approval, and fixes always run on a copy of the data.

## ✨ Features

| Feature | Status |
|---|:---:|
| Upload CSV, preview, dataset summary | ✅ Done |
| Column profiler (types, missing %, unique values, stats) | ✅ Done |
| Duplicate row detector | 🧪 Prototyped in notebook |
| Missing value detector | 🧪 Prototyped in notebook |
| Inconsistent category detector (`Delhi` / `delhi `) | 🧪 Prototyped in notebook |
| Negative value detector | 🧪 Prototyped in notebook |
| Outlier detector (IQR rule) | 🔜 Planned |
| Future date detector | 🔜 Planned |
| LLM explanations and fix suggestions (tool calling) | 🔜 Planned |
| Approve / reject fixes, before/after report | 🔜 Planned |
| Benchmark: precision and recall on injected errors | 🔜 Planned |

## 🧪 Sample data

`data/sample_messy.csv` is a small sales file with deliberately planted errors, used to check that every detector works.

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

## 🚀 Run locally

```bash
git clone https://github.com/sarnavapal98-beep/AI-Data-Quality-Agent.git
cd AI-Data-Quality-Agent
pip install -r requirements.txt
streamlit run app.py
```

Then upload `data/sample_messy.csv` in the browser.

**Run the tests**

```bash
pip install pytest
pytest
```

## 📁 Project structure

```
AI-Data-Quality-Agent/
├── app.py                  # Streamlit web app
├── src/
│   └── profiler.py         # Column profile and dataset summary
├── data/
│   └── sample_messy.csv    # Sample file with planted errors
├── tests/
│   └── test_profiler.py    # Unit tests
├── day1.ipynb              # Notebook: data exploration and detector prototypes
├── requirements.txt
└── README.md
```

## 🗺️ Roadmap

- [x] **Week 1:** upload page, profiler, first detectors
- [ ] **Week 1:** remaining detectors, moved into `src/detectors.py` with tests
- [ ] **Week 2:** LLM explanations, tool calling, safe fix proposals
- [ ] **Week 3:** approval flow in the UI, error handling, deployment
- [ ] **Week 4:** benchmark on 5 public datasets, error analysis, demo GIF

## 📊 Benchmark

*Coming in Week 4.* The plan is to take 5 public datasets, inject known errors, and compare the agent against a rules-only baseline.

| Error type | Rules-only recall | Agent recall | Agent precision |
|---|:---:|:---:|:---:|
| Duplicates | TBD | TBD | TBD |
| Category typos | TBD | TBD | TBD |
| Outliers | TBD | TBD | TBD |
| Missing values | TBD | TBD | TBD |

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
