"""Profiler: builds a per-column summary of a DataFrame.

Day 1 scope: types, missing values, unique counts, and basic stats.
Later days will add detectors that build on this profile.
"""

import pandas as pd


def profile_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Return one row per column with its key quality statistics."""
    rows = []
    n_rows = len(df)

    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())
        non_null = series.dropna()

        row = {
            "column": col,
            "dtype": str(series.dtype),
            "missing": missing,
            "missing_%": round(100 * missing / n_rows, 2) if n_rows else 0.0,
            "unique": int(series.nunique(dropna=True)),
            "example": non_null.iloc[0] if len(non_null) else None,
        }

        if pd.api.types.is_numeric_dtype(series):
            row["min"] = non_null.min() if len(non_null) else None
            row["max"] = non_null.max() if len(non_null) else None
            row["mean"] = round(non_null.mean(), 2) if len(non_null) else None
        else:
            row["min"] = row["max"] = row["mean"] = None

        rows.append(row)

    return pd.DataFrame(rows)


def dataset_summary(df: pd.DataFrame) -> dict:
    """Headline numbers shown at the top of the app."""
    return {
        "rows": len(df),
        "columns": df.shape[1],
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
    }
