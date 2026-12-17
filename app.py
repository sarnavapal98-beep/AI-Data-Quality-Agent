"""AI Data-Quality Agent - Day 1: upload a CSV, preview it, and see its profile."""

import pandas as pd
import streamlit as st

from src.profiler import dataset_summary, profile_dataframe

MAX_MB = 20

st.set_page_config(page_title="Data-Quality Agent", page_icon="🧹", layout="wide")
st.title("🧹 AI Data-Quality Agent")
st.caption("Upload a CSV and see what is inside. Issue detection comes next.")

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
st.dataframe(df.head(20), use_container_width=True)

st.subheader("Column profile")
st.dataframe(profile_dataframe(df).astype(str), use_container_width=True)
