import pandas as pd
import pytest

from case_itresume_activity.data import (
    load_events,
    validate_events,
)

def test_load_events(sample_csv):
    events = load_events(sample_csv)

    assert len(events) == 8
    assert len(events.columns) == 5

    assert pd.api.types.is_datetime64_any_dtype(
        events["created_at"]
    )

def test_load_events_preserves_missing_results(sample_csv):
    events = load_events(sample_csv)

    assert events["is_correct"].isna().sum() == 3

def test_load_events_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_events(tmp_path / "nonexistent.csv")

def test_load_events_empty_file(tmp_path, sample_events):
    path = tmp_path / "empty.csv"

    # Create a header-only CSV to test empty input.
    sample_events.iloc[:0].to_csv(
        path, sep=";", index=False
    )

    with pytest.raises(ValueError):
        load_events(path)

def test_load_events_sorting(tmp_path, sample_events):
    path = tmp_path / "unsorted.csv"

    # Reverse the input order to exercise chronological sorting.
    sample_events.iloc[::-1].to_csv(
        path, sep=";", index=False
    )

    events = load_events(path)

    expected = events.sort_values(
        ["user_id", "created_at"],
        kind="stable",
    ).reset_index(drop=True)

    pd.testing.assert_frame_equal(events, expected)

def test_missing_required_column(sample_events):
    events = sample_events.drop(columns=["problem_id"])

    with pytest.raises(ValueError):
        validate_events(events)

def test_missing_user_id(sample_events):
    sample_events.loc[0, "user_id"] = None

    with pytest.raises(ValueError):
        validate_events(sample_events)

def test_invalid_event_type(sample_events):
    sample_events.loc[0, "type"] = "unknown"

    with pytest.raises(ValueError):
        validate_events(sample_events)

def test_invalid_run_result(sample_events):
    sample_events.loc[0, "is_correct"] = 1

    with pytest.raises(ValueError):
        validate_events(sample_events)

@pytest.mark.parametrize("value", [-1, 2, None])
def test_invalid_submit_result(sample_events, value):
    sample_events.loc[1, "is_correct"] = value

    with pytest.raises(ValueError):
        validate_events(sample_events)

def test_invalid_datetime(tmp_path, sample_events):
    path = tmp_path / "invalid.csv"

    sample_events["created_at"] = (
        sample_events["created_at"].astype(str)
    )

    sample_events.loc[0, "created_at"] = "invalid"

    sample_events.to_csv(path, sep=";", index=False)

    with pytest.raises(ValueError):
        load_events(path)
