"""Rule-based detectors.

Every detector takes a DataFrame and returns a list of issues.
An issue is a dict: {"type", "column", "rows", "message"}.
"""

import warnings

import warnings
from difflib import SequenceMatcher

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


def detect_category_typos(df, min_similarity=0.8, max_categories=50, min_length=5):
    """Find rare values that look like a typo of a much more common value.

    Example: 'Mumbay' (1 row) in a column where 'Mumbai' appears 40 times.
    Spelling differences that are only upper/lower case or extra spaces are
    handled by detect_inconsistent_categories, so they are ignored here.
    """
    issues = []
    for col in df.columns:
        if not pd.api.types.is_string_dtype(df[col]):
            continue
        values = df[col].dropna()
        if values.empty:
            continue

        cleaned = values.str.strip().str.lower()
        counts = cleaned.value_counts()

        # Only columns that behave like categories: few distinct values, repeated often.
        if len(counts) > max_categories or len(counts) > 0.5 * len(values):
            continue

        for rare, rare_n in counts.items():
            if len(rare) < min_length or any(ch.isdigit() for ch in rare):
                continue
            for common, common_n in counts.items():  # most common first
                if common == rare or common_n < 3 * rare_n:
                    continue
                if any(ch.isdigit() for ch in common):
                    continue
                if SequenceMatcher(None, rare, common).ratio() >= min_similarity:
                    mask = cleaned == rare
                    rare_text = values[mask].iloc[0]
                    common_text = values[cleaned == common].iloc[0]
                    issues.append({
                        "type": "category_typo",
                        "column": col,
                        "rows": values.index[mask].tolist(),
                        "message": (
                            f"'{col}': '{rare_text}' ({rare_n} row(s)) looks like a typo of "
                            f"'{common_text}' ({common_n} rows)"
                        ),
                        "note": "Similar spelling is only a hint. Check that these are really the same thing.",
                        "details": {"correct": common_text},
                    })
                    break
    return issues


def detect_mixed_types(df, min_numeric_share=0.8):
    """Find text columns that are mostly numbers, with a few values that are not.

    Example: a 'marks' column holding "78", "85", "abc", "92".
    Pandas reads such a column as text, so the numeric checks (negative
    values, outliers) silently skip it. This detector points it out.
    """
    issues = []
    for col in df.columns:
        if not pd.api.types.is_string_dtype(df[col]):
            continue
        values = df[col].dropna()
        if values.empty:
            continue

        as_numbers = pd.to_numeric(values.astype(str).str.strip(), errors="coerce")
        share = as_numbers.notna().mean()

        if min_numeric_share <= share < 1.0:
            bad = values[as_numbers.isna()]
            examples = bad.unique().tolist()[:5]
            issues.append({
                "type": "mixed_types",
                "column": col,
                "rows": bad.index.tolist(),
                "message": (
                    f"'{col}' looks numeric, but {len(bad)} value(s) are not numbers: {examples}"
                ),
                "note": (
                    "Because of these values the column is stored as text, "
                    "so numeric checks (negative values, outliers) skip it."
                ),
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



DETECTORS = [
    detect_duplicates,
    detect_missing,
    detect_inconsistent_categories,
    detect_category_typos,
    detect_mixed_types,
    detect_negative_values,
    detect_outliers,
    detect_future_dates,
]

def run_all_detectors(df):
    """Run every detector in DETECTORS and return one combined list of issues."""
    df = parse_date_columns(df)
    issues = []
    for detector in DETECTORS:
        issues.extend(detector(df))
    return issues