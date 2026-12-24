import pandas as pd

from src.detectors import (
    DETECTORS,
    detect_category_typos,
    detect_duplicates,
    detect_future_dates,
    detect_inconsistent_categories,
    detect_missing,
    detect_mixed_types,
    detect_negative_values,
    detect_outliers,
    parse_date_columns,
    run_all_detectors,
)


# ---------- duplicates ----------
def test_duplicates_found():
    df = pd.DataFrame({"order_id": [1, 2, 2], "x": [10, 20, 20]})
    issues = detect_duplicates(df)
    assert len(issues) == 1
    assert issues[0]["rows"] == [1, 2]


def test_no_duplicates():
    df = pd.DataFrame({"a": [1, 2, 3]})
    assert detect_duplicates(df) == []


def test_duplicate_note_only_when_no_id_column():
    with_id = pd.DataFrame({"order_id": [1, 1], "x": [5, 5]})
    without_id = pd.DataFrame({"city": ["A", "A"], "x": [5, 5]})
    assert "note" not in detect_duplicates(with_id)[0]
    assert "note" in detect_duplicates(without_id)[0]


# ---------- missing values ----------
def test_missing_values_reported_per_column():
    df = pd.DataFrame({"a": [1, None, 3], "b": ["x", "y", "z"]})
    issues = detect_missing(df)
    assert len(issues) == 1
    assert issues[0]["column"] == "a"
    assert issues[0]["rows"] == [1]


def test_missing_note_when_column_mostly_empty():
    df = pd.DataFrame({"a": [None, None, None, 1]})
    assert "note" in detect_missing(df)[0]


# ---------- inconsistent categories ----------
def test_category_spellings_found():
    df = pd.DataFrame({"city": ["Delhi", "delhi ", "DELHI", "Pune"]})
    issues = detect_inconsistent_categories(df)
    assert len(issues) == 1
    assert issues[0]["rows"] == [0, 1, 2]


def test_clean_categories_have_no_issue():
    df = pd.DataFrame({"city": ["Delhi", "Pune", "Delhi"]})
    assert detect_inconsistent_categories(df) == []


# ---------- category typos ----------
def test_category_typo_found():
    df = pd.DataFrame({"city": ["Mumbai"] * 4 + ["Mumbay"] + ["Delhi"] * 4})
    issues = detect_category_typos(df)
    assert len(issues) == 1
    assert issues[0]["rows"] == [4]


def test_different_categories_are_not_typos():
    df = pd.DataFrame({"sex": ["male"] * 6 + ["female"] * 5})
    assert detect_category_typos(df) == []


def test_case_and_space_variants_are_not_reported_as_typos():
    df = pd.DataFrame({"city": ["Delhi"] * 4 + ["delhi "] + ["Pune"] * 4})
    assert detect_category_typos(df) == []


def test_numbers_stored_as_text_are_not_typos():
    df = pd.DataFrame({"code": ["1000"] * 6 + ["100"] + ["10000"] * 5})
    assert detect_category_typos(df) == []


# ---------- detector list ----------
def test_each_detector_is_listed_once():
    assert len(DETECTORS) == len(set(DETECTORS))


# ---------- mixed types ----------
def test_text_inside_number_column_found():
    df = pd.DataFrame({"marks": ["78", "85", "abc", "92", "67", "88", "seventy", "74", "81", "90"]})
    issues = detect_mixed_types(df)
    assert len(issues) == 1
    assert issues[0]["column"] == "marks"
    assert issues[0]["rows"] == [2, 6]


def test_text_and_date_columns_are_not_flagged_as_mixed():
    df = pd.DataFrame({
        "city": ["Delhi", "Pune", "Delhi", "Goa"],
        "when": ["2024-01-05", "2024-02-10", "2024-03-01", "2024-04-09"],
    })
    assert detect_mixed_types(df) == []


def test_real_number_column_is_not_flagged():
    df = pd.DataFrame({"price": [10.5, 20.0, 30.25]})
    assert detect_mixed_types(df) == []
    

# ---------- negative values ----------
def test_negative_values_found():
    df = pd.DataFrame({"age": [30, -4, 25], "name": ["a", "b", "c"]})
    issues = detect_negative_values(df)
    assert len(issues) == 1
    assert issues[0]["column"] == "age"
    assert issues[0]["rows"] == [1]


# ---------- outliers ----------
def test_outlier_found():
    df = pd.DataFrame({"price": [100, 110, 105, 95, 102, 98, 107, 99, 103, 15000]})
    issues = detect_outliers(df)
    assert len(issues) == 1
    assert issues[0]["rows"] == [9]


def test_outlier_check_skips_count_columns():
    # a "number of children" column: a few small whole numbers, repeated a lot
    df = pd.DataFrame({"kids": [0, 0, 1, 0, 2, 0, 0, 1, 0, 0] * 20 + [9]})
    assert detect_outliers(df) == []


# ---------- dates ----------
def test_future_date_found():
    df = pd.DataFrame({"d": pd.to_datetime(["2020-01-01", "2100-01-01"])})
    issues = detect_future_dates(df)
    assert len(issues) == 1
    assert issues[0]["rows"] == [1]


def test_parse_date_columns_converts_text_dates_only():
    df = pd.DataFrame({"d": ["2024-01-05", "2024-02-10"], "city": ["Delhi", "Pune"]})
    out = parse_date_columns(df)
    assert pd.api.types.is_datetime64_any_dtype(out["d"])
    assert not pd.api.types.is_datetime64_any_dtype(out["city"])
    assert not pd.api.types.is_datetime64_any_dtype(df["d"])  # original unchanged


# ---------- whole pipeline on the sample file ----------
def test_run_all_on_sample_file():
    df = pd.read_csv("data/sample_messy.csv")
    issues = run_all_detectors(df)
    assert len(issues) == 8
    assert {i["type"] for i in issues} == {
        "duplicate_rows",
        "missing_values",
        "inconsistent_category",
        "negative_values",
        "outliers",
        "future_dates",
    }