"""Rule-based detectors.

Every detector takes a DataFrame and returns a list of issues.
An issue is a dict: {"type", "column", "rows", "message"}.
"""

import warnings

import pandas as pd


def parse_date_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Return a copy where text columns that look like dates become real dates."""
    df = df.copy()
    for col in df.columns:
        if not pd.api.types.is_string_dtype(df[col]):
            continue
        non_null = df[col].dropna()
        if non_null.empty:
            continue
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            parsed = pd.to_datetime(non_null, errors="coerce")
        if parsed.notna().mean() >= 0.8:  # most values parse as dates
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def _has_id_column(df):
    """Heuristic: does any column name look like an ID (order_id, ID, PassengerId)?"""
    for col in df.columns:
        name = str(col).lower().replace(" ", "_")
        if name.endswith("id") or "id" in name.split("_"):
            return True
    return False


def detect_duplicates(df):
    issues = []
    dup_mask = df.duplicated(keep=False)
    if dup_mask.any():
        issue = {
            "type": "duplicate_rows",
            "column": None,
            "rows": df.index[dup_mask].tolist(),
            "message": f"{df.duplicated().sum()} duplicate row(s) found",
        }
        if not _has_id_column(df):
            issue["note"] = (
                "No ID column found, so identical rows may be different real records "
                "(for example, two people with the same details). Check before removing them."
            )
        issues.append(issue)
    return issues


def detect_missing(df):
    issues = []
    for col in df.columns:
        mask = df[col].isna()
        if mask.any():
            share = mask.mean()
            issue = {
                "type": "missing_values",
                "column": col,
                "rows": df.index[mask].tolist(),
                "message": f"{mask.sum()} missing value(s) in '{col}' ({share:.1%})",
            }
            if share > 0.5:
                issue["note"] = (
                    f"{share:.0%} of this column is empty. "
                    "Consider dropping the column instead of filling it."
                )
            issues.append(issue)
    return issues


def detect_inconsistent_categories(df):
    issues = []
    for col in df.columns:
        if not pd.api.types.is_string_dtype(df[col]):
            continue
        values = df[col].dropna()
        cleaned = values.str.strip().str.lower()
        for key, group in values.groupby(cleaned):
            spellings = group.unique().tolist()
            if len(spellings) > 1:
                issues.append({
                    "type": "inconsistent_category",
                    "column": col,
                    "rows": group.index.tolist(),
                    "message": f"'{col}' has {len(spellings)} spellings of '{key}': {spellings}",
                })
    return issues


def detect_negative_values(df):
    issues = []
    for col in df.select_dtypes("number").columns:
        mask = df[col] < 0
        if mask.any():
            issues.append({
                "type": "negative_values",
                "column": col,
                "rows": df.index[mask].tolist(),
                "message": f"{mask.sum()} negative value(s) in '{col}'",
            })
    return issues


def detect_outliers(df, iqr_multiplier=3.0):
    """Flag values far outside the normal range (IQR rule).

    iqr_multiplier=3.0 finds only extreme values. The usual 1.5 flags
    too many normal values in skewed columns such as prices or fares.
    """
    issues = []
    for col in df.select_dtypes("number").columns:
        series = df[col].dropna()
        if series.empty:
            continue

        # A column with only a few repeated values is a count or a category
        # (family size, class, 0/1 flags), not a measurement. Skip it.
        n_unique = series.nunique()
        if n_unique <= 10 and n_unique < 0.05 * len(series):
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - iqr_multiplier * iqr
        upper = q3 + iqr_multiplier * iqr

        mask = (df[col] < lower) | (df[col] > upper)
        if mask.any():
            issues.append({
                "type": "outliers",
                "column": col,
                "rows": df.index[mask].tolist(),
                "message": f"{mask.sum()} outlier(s) in '{col}' outside [{lower:.1f}, {upper:.1f}]",
                "note": "An outlier is unusual, not always wrong. Check whether the values are plausible.",
            })
    return issues


def detect_future_dates(df):
    issues = []
    today = pd.Timestamp.today()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            mask = df[col] > today
            if mask.any():
                issues.append({
                    "type": "future_dates",
                    "column": col,
                    "rows": df.index[mask].tolist(),
                    "message": f"{mask.sum()} date(s) in '{col}' are in the future",
                })
    return issues


def run_all_detectors(df):
    """Run every detector and return one combined list of issues."""
    df = parse_date_columns(df)
    return (
        detect_duplicates(df)
        + detect_missing(df)
        + detect_inconsistent_categories(df)
        + detect_negative_values(df)
        + detect_outliers(df)
        + detect_future_dates(df)
    )