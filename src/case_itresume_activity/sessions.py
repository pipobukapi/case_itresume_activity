import pandas as pd

SESSION_TIMEOUT = 3600

def assign_sessions(
    events: pd.DataFrame,
    timeout: int = SESSION_TIMEOUT,
) -> pd.DataFrame:
    if timeout <= 0:
        raise ValueError("Session timeout must be positive")

    events = events.copy()

    events = events.sort_values(
        by=["user_id", "created_at"],
        kind="stable",
    ).reset_index(drop=True)

    time_diff = (
        events.groupby("user_id")["created_at"]
        .diff()
        .dt.total_seconds()
    )

    new_session = (
        time_diff.isna()
        | time_diff.gt(timeout)
    )

    events["session_id"] = (
        new_session.groupby(events["user_id"])
        .cumsum()
        .astype("int64")
    )

    return events
