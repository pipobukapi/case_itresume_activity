import pandas as pd
import pytest

from case_itresume_activity.sessions import assign_sessions

# Exercise the timeout boundary and invalid timeout values.
@pytest.mark.parametrize(
    "interval, expected",
    [
        (0, [1, 1]),
        (3599, [1, 1]),
        (3600, [1, 1]),
        (3601, [1, 2]),
        (7200, [1, 2]),
    ],
)
def test_session_boundary(interval, expected):
    start = pd.Timestamp("2023-04-30 12:00:00")

    events = pd.DataFrame({
        "user_id": [1, 1],
        "created_at": [
            start,
            start + pd.Timedelta(seconds=interval),
        ],
    })

    result = assign_sessions(events)

    assert result["session_id"].tolist() == expected

def test_independent_user_sessions(sample_events):
    result = assign_sessions(sample_events)

    assert result["session_id"].tolist() == [
        1, 1, 1, 2, 2, 1, 1, 1
    ]

def test_preserves_original_dataframe(sample_events):
    # Keep an independent copy to detect unintended mutation.
    original = sample_events.copy(deep=True)

    assign_sessions(sample_events)

    pd.testing.assert_frame_equal(
        sample_events, original
    )

def test_preserves_event_count(sample_events):
    result = assign_sessions(sample_events)

    assert len(result) == len(sample_events)

# Exercise the timeout boundary and invalid timeout values.
@pytest.mark.parametrize("timeout", [0, -1])
def test_invalid_timeout(sample_events, timeout):
    with pytest.raises(ValueError):
        assign_sessions(sample_events, timeout=timeout)

def test_custom_timeout(sample_events):
    result = assign_sessions(
        sample_events,
        timeout=300,
    )

    assert result["session_id"].tolist() == [
        1, 2, 3, 4, 5, 1, 2, 3
    ]

def test_unsorted_events(sample_events):
    events = sample_events.iloc[::-1]

    result = assign_sessions(events)

    assert result["session_id"].tolist() == [
        1, 1, 1, 2, 2, 1, 1, 1
    ]
