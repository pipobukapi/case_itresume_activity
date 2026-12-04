import pandas as pd
import pytest

@pytest.fixture
def sample_events() -> pd.DataFrame:
    # Include repeated problems, multiple users and a gap between sessions.
    return pd.DataFrame({
        "user_id": [1, 1, 1, 1, 1, 2, 2, 2],
        "problem_id": [10, 10, 20, 10, 30, 40, 50, 60],
        "created_at": pd.to_datetime([
            "2023-04-30 12:00:00",
            "2023-04-30 12:10:00",
            "2023-04-30 12:20:00",
            "2023-04-30 14:00:00",
            "2023-04-30 14:10:00",
            "2023-04-30 12:00:00",
            "2023-04-30 12:10:00",
            "2023-04-30 12:20:00",
        ]),
        "is_correct": [
            None, 1, 0, None, 1, None, 0, 1
        ],
        "type": [
            "run", "submit", "submit", "run",
            "submit", "run", "submit", "submit"
        ],
    })

@pytest.fixture
def sample_csv(tmp_path, sample_events):
    # Use an isolated temporary CSV for file-based tests.
    path = tmp_path / "codesubmit.csv"

    sample_events.to_csv(
        path,
        sep=";",
        index=False,
    )

    return path
