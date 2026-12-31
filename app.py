"""AI Data-Quality Agent - Day 1: upload a CSV, preview it, and see its profile."""

import pandas as pd
import streamlit as st

from src.detectors import run_all_detectors
from src.explain import explain_with_template
from src.fixes import apply_fix, suggest_fixes
from src.profiler import dataset_summary, profile_dataframe

MAX_MB = 20

st.set_page_config(page_title="Data-Quality Agent", page_icon="🧹", layout="wide")
st.title("🧹 AI Data-Quality Agent")
st.caption("Upload a CSV to see its profile and the data-quality issues found in it.")
uploaded = st.file_uploader("Upload a CSV file", type=["csv"])

if uploaded is None:
    st.info("Upload a CSV to begin. You can try `data/sample_messy.csv` from this repo.")
    st.stop()

if uploaded.size > MAX_MB * 1024 * 1024:
    st.error(f"File is larger than {MAX_MB} MB. Please upload a smaller file.")
    st.stop()

try:
    df = pd.read_csv(uploaded)
except Exception as exc:
    st.error(f"Could not read this file as a CSV: {exc}")
    st.stop()

if df.empty:
    st.warning("The file has no rows.")
    st.stop()

summary = dataset_summary(df)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{summary['rows']:,}")
c2.metric("Columns", summary["columns"])
c3.metric("Duplicate rows", summary["duplicate_rows"])
c4.metric("Missing cells", f"{summary['missing_cells']:,}")

st.subheader("Preview")
st.dataframe(df.head(20), width="stretch")

st.subheader("Column profile")
st.dataframe(profile_dataframe(df).astype(str), width="stretch")


st.subheader("Detected issues")
issues = run_all_detectors(df)

if not issues:
    st.success("No issues found by the rule-based detectors.")
else:
    st.warning(f"{len(issues)} issue(s) found")
    for issue in issues:
        title = f"{issue['type']} - {issue['message']}"
        with st.expander(title):
            if issue.get("note"):
                st.info(issue["note"])
            rows = issue["rows"]
            st.write(f"Affected rows: {len(rows)} (row numbers start at 0)")
            st.dataframe(df.loc[rows[:20]], width="stretch")
            if len(rows) > 20:
                st.caption(f"Showing the first 20 of {len(rows)} affected rows.")

            suggestions = suggest_fixes(issue, df)
            advice = explain_with_template(issue, suggestions)
            st.markdown("**What this means**")
            st.write(advice["explanation"])
            st.markdown("**Suggested fixes** (a dry run on a copy; nothing is changed yet)")
            if not suggestions:
                st.write("No automatic fix is available for this issue.")
            for suggestion in suggestions:
                try:
                    _, result = apply_fix(df, suggestion["fix"], **suggestion["params"])
                except Exception as exc:
                    result = f"Not possible: {exc}"
                star = " (recommended)" if suggestion["fix"] == advice["recommended_fix"] else ""
                st.write(f"- {suggestion['label']}{star}  \n  Result: {result}")