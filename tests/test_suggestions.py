import pandas as pd
import pytest

from src.detectors import detect_category_typos, run_all_detectors
from src.fixes import FIXES, apply_fix, suggest_fixes


def names(suggestions):
    return [s["fix"] for s in suggestions]


def test_duplicates_suggest_remove_duplicates():
    df = pd.DataFrame({"a": [1, 1]})
    issue = {"type": "duplicate_rows", "column": None, "rows": [0, 1], "message": ""}
    assert names(suggest_fixes(issue, df)) == ["remove_duplicates"]


def test_missing_values_suggest_fill_first():
    df = pd.DataFrame({"age": [1.0, None, 3.0, 4.0]})
    issue = {"type": "missing_values", "column": "age", "rows": [1], "message": ""}
    assert names(suggest_fixes(issue, df)) == ["fill_missing", "drop_column"]


def test_mostly_empty_column_suggests_drop_first():
    df = pd.DataFrame({"deck": [None, None, None, "A"]})
    issue = {"type": "missing_values", "column": "deck", "rows": [0, 1, 2], "message": ""}
    assert names(suggest_fixes(issue, df)) == ["drop_column", "fill_missing"]


def test_typo_suggestion_replaces_with_the_common_spelling():
    df = pd.DataFrame({"city": ["Mumbai"] * 4 + ["Mumbay"] + ["Delhi"] * 4})
    issue = detect_category_typos(df)[0]
    suggestion = suggest_fixes(issue, df)[0]
    assert suggestion["fix"] == "replace_values"
    assert suggestion["params"]["new_value"] == "Mumbai"
    assert suggestion["params"]["rows"] == [4]


def test_unknown_issue_type_gets_no_suggestions():
    df = pd.DataFrame({"a": [1]})
    issue = {"type": "something_new", "column": "a", "rows": [0], "message": ""}
    assert suggest_fixes(issue, df) == []


@pytest.mark.parametrize(
    "path",
    ["data/sample_messy.csv", "data/sample_types.csv", "data/sample_typos.csv", "data/titanic.csv"],
)
def test_every_suggested_fix_is_allowed_and_can_be_applied(path):
    df = pd.read_csv(path)
    for issue in run_all_detectors(df):
        for suggestion in suggest_fixes(issue, df):
            assert suggestion["fix"] in FIXES
            new_df, message = apply_fix(df, suggestion["fix"], **suggestion["params"])
            assert len(new_df) <= len(df)
            assert isinstance(message, str)