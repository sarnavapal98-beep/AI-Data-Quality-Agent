import pandas as pd
import pytest

from src.detectors import run_all_detectors
from src.explain import EXPLANATIONS, explain_with_template, validate_recommendation
from src.fixes import suggest_fixes


def test_template_picks_the_first_suggestion():
    df = pd.DataFrame({"a": [1, 1]})
    issue = {"type": "duplicate_rows", "column": None, "rows": [0, 1], "message": ""}
    suggestions = suggest_fixes(issue, df)
    result = explain_with_template(issue, suggestions)
    assert result["recommended_fix"] == "remove_duplicates"
    assert "more than once" in result["explanation"]


def test_column_name_is_filled_in():
    df = pd.DataFrame({"age": [1.0, None]})
    issue = {"type": "missing_values", "column": "age", "rows": [1], "message": ""}
    result = explain_with_template(issue, suggest_fixes(issue, df))
    assert "'age'" in result["explanation"]


def test_no_suggestions_gives_no_recommendation():
    issue = {"type": "something_new", "column": "a", "rows": [0], "message": ""}
    result = explain_with_template(issue, [])
    assert result["recommended_fix"] is None


def test_validate_rejects_a_fix_that_was_not_suggested():
    suggestions = [{"fix": "drop_rows", "params": {}, "label": ""}]
    bad = {"explanation": "x", "recommended_fix": "delete_everything", "reason": "y"}
    assert validate_recommendation(bad, suggestions)["recommended_fix"] is None


def test_validate_keeps_a_fix_that_was_suggested():
    suggestions = [{"fix": "drop_rows", "params": {}, "label": ""}]
    good = {"explanation": "x", "recommended_fix": "drop_rows", "reason": "y"}
    assert validate_recommendation(good, suggestions) == good


@pytest.mark.parametrize(
    "path",
    ["data/sample_messy.csv", "data/sample_types.csv", "data/sample_typos.csv", "data/titanic.csv"],
)
def test_every_detected_issue_type_has_an_explanation(path):
    df = pd.read_csv(path)
    for issue in run_all_detectors(df):
        assert issue["type"] in EXPLANATIONS
        result = explain_with_template(issue, suggest_fixes(issue, df))
        assert result["explanation"]