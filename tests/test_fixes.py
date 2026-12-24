import pandas as pd
import pytest

from src.detectors import run_all_detectors
from src.fixes import (
    FIXES,
    apply_fix,
    convert_to_numeric,
    drop_column,
    drop_rows,
    fill_missing,
    remove_duplicates,
    replace_values,
    set_to_missing,
    standardize_categories,
)


def test_remove_duplicates_keeps_first_copy():
    df = pd.DataFrame({"a": [1, 2, 2], "b": ["x", "y", "y"]})
    out, msg = remove_duplicates(df)
    assert len(out) == 2
    assert out.index.tolist() == [0, 1]
    assert len(df) == 3  # original untouched


def test_standardize_categories_uses_most_common_spelling():
    df = pd.DataFrame({"city": ["Delhi", "Delhi", "delhi ", "DELHI", "Pune", None]})
    out, msg = standardize_categories(df, "city")
    assert "2 value(s)" in msg  # only 'delhi ' and 'DELHI' changed; the empty cell is not counted
    assert out["city"].iloc[:5].tolist() == ["Delhi", "Delhi", "Delhi", "Delhi", "Pune"]
    assert pd.isna(out["city"].iloc[5])
    assert df["city"].iloc[2] == "delhi "  # original untouched


def test_fill_missing_uses_median_for_numbers():
    df = pd.DataFrame({"age": [10.0, None, 30.0, 50.0]})
    out, _ = fill_missing(df, "age")
    assert out["age"].tolist() == [10.0, 30.0, 30.0, 50.0]
    assert df["age"].isna().sum() == 1  # original untouched


def test_fill_missing_uses_most_common_for_text():
    df = pd.DataFrame({"city": ["Delhi", "Delhi", None, "Pune"]})
    out, _ = fill_missing(df, "city")
    assert out["city"].tolist() == ["Delhi", "Delhi", "Delhi", "Pune"]


def test_fill_missing_refuses_empty_column():
    df = pd.DataFrame({"x": [None, None]})
    with pytest.raises(ValueError):
        fill_missing(df, "x")


def test_drop_column():
    df = pd.DataFrame({"a": [1], "b": [2]})
    out, _ = drop_column(df, "b")
    assert out.columns.tolist() == ["a"]


def test_set_to_missing_blanks_only_chosen_rows():
    df = pd.DataFrame({"age": [30, -4, 25]})  # whole-number column
    out, _ = set_to_missing(df, "age", rows=[1])
    assert out["age"].isna().tolist() == [False, True, False]
    assert df["age"].tolist() == [30, -4, 25]  # original untouched


def test_convert_to_numeric_turns_bad_values_into_missing():
    df = pd.DataFrame({"marks": ["78", "abc", " 92 "]})
    out, msg = convert_to_numeric(df, "marks")
    assert out["marks"].iloc[0] == 78
    assert pd.isna(out["marks"].iloc[1])
    assert out["marks"].iloc[2] == 92
    assert "1 non-numeric" in msg


def test_replace_values_changes_only_chosen_rows():
    df = pd.DataFrame({"city": ["Mumbai", "Mumbay", "Delhi"]})
    out, _ = replace_values(df, "city", rows=[1], new_value="Mumbai")
    assert out["city"].tolist() == ["Mumbai", "Mumbai", "Delhi"]


def test_drop_rows_ignores_rows_that_no_longer_exist():
    df = pd.DataFrame({"a": [1, 2, 3]})
    out, _ = drop_rows(df, rows=[0, 99])
    assert out.index.tolist() == [1, 2]


def test_apply_fix_rejects_unknown_fix():
    df = pd.DataFrame({"a": [1]})
    with pytest.raises(ValueError):
        apply_fix(df, "run_any_code")


def test_apply_fix_rejects_unknown_column():
    df = pd.DataFrame({"a": [1]})
    with pytest.raises(ValueError):
        apply_fix(df, "drop_column", column="nope")


def test_every_listed_fix_exists():
    assert len(FIXES) == 8
    assert all(callable(f) for f in FIXES.values())


def test_fixes_reduce_issues_on_sample_file():
    df = pd.read_csv("data/sample_messy.csv")
    before = {i["type"] for i in run_all_detectors(df)}
    assert {"duplicate_rows", "inconsistent_category"} <= before

    df, _ = apply_fix(df, "remove_duplicates")
    df, _ = apply_fix(df, "standardize_categories", column="city")

    after = {i["type"] for i in run_all_detectors(df)}
    assert "duplicate_rows" not in after
    assert "inconsistent_category" not in after