from pathlib import Path

import pandas as pd
import pytest

from case_itresume_activity.data import load_events
from case_itresume_activity.metrics import (
    mean_solving_time,
    mean_daily_activity,
    mean_problems_per_session,
    peak_hour,
)

def test_mean_solving_time(sample_events):
    assert mean_solving_time(sample_events) == 600.0

def test_mean_solving_time_without_success(sample_events):
    events = sample_events[
        sample_events["is_correct"] != 1
    ]

    with pytest.raises(ValueError):
        mean_solving_time(events)

# Verify equal weighting of problems with different numbers of solvers.
def test_mean_solving_time_weighted_by_problem():
    events = pd.DataFrame({
        "user_id": [1, 1, 2, 2, 1, 1],
        "problem_id": [10, 10, 10, 10, 20, 20],
        "type": [
            "run", "submit",
            "run", "submit",
            "run", "submit",
        ],
        "is_correct": [
            None, 1, None, 1, None, 1
        ],
        "created_at": pd.to_datetime([
            "2023-04-30 12:00:00",
            "2023-04-30 12:01:40",
            "2023-04-30 12:00:00",
            "2023-04-30 12:05:00",
            "2023-04-30 13:00:00",
            "2023-04-30 13:16:40",
        ]),
    })

    assert mean_solving_time(events) == 600.0

def test_mean_daily_activity(sample_events):
    assert mean_daily_activity(sample_events) == 1.25

# Daily activity includes gaps between the first and last event.
def test_daily_activity_includes_breaks():
    events = pd.DataFrame({
        "user_id": [1, 1, 1, 1, 2, 2, 2],
        "created_at": pd.to_datetime([
            "2023-04-30 12:00:00",
            "2023-04-30 12:30:00",
            "2023-04-30 15:00:00",
            "2023-04-30 15:30:00",
            "2023-04-30 12:00:00",
            "2023-04-30 13:00:00",
            "2023-04-30 14:00:00",
        ]),
    })

    assert mean_daily_activity(events) == 2.75

def test_daily_activity_multiple_days():
    events = pd.DataFrame({
        "user_id": [1, 1, 1, 1],
        "created_at": pd.to_datetime([
            "2023-04-30 12:00:00",
            "2023-04-30 14:00:00",
            "2023-05-01 10:00:00",
            "2023-05-01 11:00:00",
        ]),
    })

    assert mean_daily_activity(events) == 1.5

def test_mean_problems_per_session(sample_events):
    assert mean_problems_per_session(sample_events) == 2.33

def test_peak_hour(sample_events):
    assert peak_hour(sample_events) == 12

def test_peak_hour_tie():
    events = pd.DataFrame({
        "user_id": [1, 2, 1, 2],
        "created_at": pd.to_datetime([
            "2023-04-30 16:00:00",
            "2023-04-30 16:10:00",
            "2023-04-30 17:00:00",
            "2023-04-30 17:10:00",
        ]),
    })

    assert peak_hour(events) == 16

@pytest.mark.parametrize(
    "metric",
    [
        mean_solving_time,
        mean_daily_activity,
        mean_problems_per_session,
        peak_hour,
    ],
)
def test_empty_events(sample_events, metric):
    with pytest.raises(ValueError):
        metric(sample_events.iloc[:0])

@pytest.mark.parametrize(
    "metric, expected",
    [
        (mean_solving_time, 611.86),
        (mean_daily_activity, 1.70),
        (mean_problems_per_session, 3.14),
        (peak_hour, 16),
    ],
)
# Check the expected results only when the original CSV is available.
def test_reference_dataset(metric, expected):
    path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "codesubmit.csv"
    )

    if not path.is_file():
        pytest.skip("Reference dataset is not available")

    events = load_events(path)

    assert metric(events) == expected
