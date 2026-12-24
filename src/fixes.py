"""Library of predefined, tested fixes.

Rules every fix follows:
- It never changes the DataFrame it receives. It works on a copy.
- It returns (new_df, message), where message says what was done.
- It only removes or changes data in a way that is easy to explain.

Later, the LLM will only be allowed to CHOOSE from FIXES. It never writes code.
"""

import pandas as pd


def remove_duplicates(df):
    """Drop repeated rows and keep the first copy of each."""
    out = df.drop_duplicates(keep="first").copy()
    removed = len(df) - len(out)
    return out, f"Removed {removed} duplicate row(s)"


def standardize_categories(df, column):
    """Make spellings that differ only by case or spaces use one spelling.

    The spelling used is the most common one in the column.
    """
    out = df.copy()
    original = out[column]
    stripped = original.str.strip()
    key = stripped.str.lower()
    canonical = stripped.groupby(key).agg(lambda x: x.value_counts().index[0])
    new_values = key.map(canonical).where(original.notna(), original)
    changed = int(((new_values != original) & original.notna()).sum())
    out[column] = new_values
    return out, f"Standardized {changed} value(s) in '{column}'"


def fill_missing(df, column, method="auto"):
    """Fill empty cells with the median (numbers) or the most common value (text)."""
    out = df.copy()
    col = out[column]
    n_missing = int(col.isna().sum())
    if n_missing == 0:
        return out, f"No missing values in '{column}'"
    if col.notna().sum() == 0:
        raise ValueError(f"'{column}' is completely empty, so there is nothing to fill from")

    is_number = pd.api.types.is_numeric_dtype(col)
    if method == "auto":
        method = "median" if is_number else "mode"
    if method in ("median", "mean") and not is_number:
        raise ValueError(f"Cannot use '{method}' on the text column '{column}'")

    if method == "median":
        value = col.median()
    elif method == "mean":
        value = col.mean()
    elif method == "mode":
        value = col.mode().iloc[0]
    else:
        raise ValueError(f"Unknown method '{method}'. Use auto, median, mean or mode")

    out[column] = col.fillna(value)
    return out, f"Filled {n_missing} missing value(s) in '{column}' with the {method} ({value})"


def drop_column(df, column):
    """Remove a whole column."""
    return df.drop(columns=[column]), f"Dropped the column '{column}'"


def set_to_missing(df, column, rows):
    """Blank out specific cells (for example impossible values) without deleting the row."""
    out = df.copy()
    bad = out.index.isin(rows)
    out[column] = out[column].mask(bad)
    return out, f"Set {int(bad.sum())} value(s) in '{column}' to missing"


def convert_to_numeric(df, column):
    """Turn a text column into numbers. Values that are not numbers become missing."""
    out = df.copy()
    before = int(out[column].isna().sum())
    out[column] = pd.to_numeric(out[column].astype(str).str.strip(), errors="coerce")
    lost = int(out[column].isna().sum()) - before
    return out, f"Converted '{column}' to numbers; {lost} non-numeric value(s) became missing"


def replace_values(df, column, rows, new_value):
    """Replace the value in specific rows (for example a typo) with a given value."""
    out = df.copy()
    bad = out.index.isin(rows)
    out[column] = out[column].mask(bad, new_value)
    return out, f"Replaced {int(bad.sum())} value(s) in '{column}' with '{new_value}'"


def drop_rows(df, rows):
    """Remove specific rows, given by their row labels."""
    present = [r for r in rows if r in df.index]
    out = df.drop(index=present)
    return out, f"Dropped {len(present)} row(s)"


# The only fixes that can ever be applied.
FIXES = {
    "remove_duplicates": remove_duplicates,
    "standardize_categories": standardize_categories,
    "fill_missing": fill_missing,
    "drop_column": drop_column,
    "set_to_missing": set_to_missing,
    "convert_to_numeric": convert_to_numeric,
    "replace_values": replace_values,
    "drop_rows": drop_rows,
}


def suggest_fixes(issue, df):
    """Return the fixes that make sense for one detected issue, best first.

    Each suggestion is a dict: {"fix": a name in FIXES, "params": {...}, "label": text}.
    """
    kind = issue["type"]
    column = issue.get("column")
    rows = issue["rows"]
    suggestions = []

    def add(fix, label, **params):
        suggestions.append({"fix": fix, "params": params, "label": label})

    if kind == "duplicate_rows":
        add("remove_duplicates", "Remove duplicate rows (keep the first copy)")

    elif kind == "missing_values":
        mostly_empty = len(df) > 0 and len(rows) / len(df) > 0.5
        fill = ("fill_missing",
                f"Fill the missing values in '{column}' (median for numbers, most common value for text)")
        drop = ("drop_column", f"Drop the column '{column}'")
        for fix, label in ([drop, fill] if mostly_empty else [fill, drop]):
            add(fix, label, column=column)

    elif kind == "inconsistent_category":
        add("standardize_categories",
            f"Make all spellings in '{column}' use the most common one", column=column)

    elif kind == "category_typo":
        correct = issue.get("details", {}).get("correct")
        if correct is not None:
            add("replace_values", f"Replace the typo with '{correct}'",
                column=column, rows=rows, new_value=correct)

    elif kind == "mixed_types":
        add("convert_to_numeric",
            f"Convert '{column}' to numbers (values that are not numbers become missing)",
            column=column)

    elif kind in ("negative_values", "outliers", "future_dates"):
        add("set_to_missing", f"Set the wrong value(s) in '{column}' to missing",
            column=column, rows=rows)
        add("drop_rows", "Delete the affected row(s)", rows=rows)

    return suggestions

def apply_fix(df, name, **params):
    """Apply one fix from FIXES after checking it is safe to do so."""
    if name not in FIXES:
        raise ValueError(f"Unknown fix '{name}'. Allowed fixes: {sorted(FIXES)}")

    column = params.get("column")
    if column is not None and column not in df.columns:
        raise ValueError(f"Column '{column}' does not exist")

    new_df, message = FIXES[name](df, **params)

    if len(new_df) > len(df):
        raise RuntimeError("A fix must never add rows")
    return new_df, message