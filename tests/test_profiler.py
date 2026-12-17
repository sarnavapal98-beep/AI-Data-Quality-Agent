import pandas as pd

from src.profiler import dataset_summary, profile_dataframe


def make_df():
    return pd.DataFrame(
        {
            "id": [1, 2, 2, 3],
            "city": ["Delhi", "Kolkata", "Kolkata", None],
            "price": [10.0, 20.0, 20.0, 30.0],
        }
    )


def test_summary_counts():
    s = dataset_summary(make_df())
    assert s["rows"] == 4
    assert s["columns"] == 3
    assert s["duplicate_rows"] == 1
    assert s["missing_cells"] == 1


def test_profile_has_one_row_per_column():
    p = profile_dataframe(make_df())
    assert list(p["column"]) == ["id", "city", "price"]


def test_profile_missing_percentage():
    p = profile_dataframe(make_df()).set_index("column")
    assert p.loc["city", "missing"] == 1
    assert p.loc["city", "missing_%"] == 25.0


def test_numeric_stats_only_for_numeric_columns():
    p = profile_dataframe(make_df()).set_index("column")
    assert p.loc["price", "max"] == 30.0
    assert pd.isna(p.loc["city", "max"])
