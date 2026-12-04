import pandas as pd

# Maximum allowed gap between events in the same session, in seconds.
SESSION_TIMEOUT = 3600

def assign_sessions(
    events: pd.DataFrame,
    timeout: int = SESSION_TIMEOUT,
) -> pd.DataFrame:
    if timeout <= 0:
        raise ValueError("Session timeout must be positive")

    # Do not mutate the caller's DataFrame.
    events = events.copy()

    # Sort before calculating gaps to support unordered input.
    events = events.sort_values(
        by=["user_id", "created_at"],
        kind="stable",
    ).reset_index(drop=True)

    # Calculate elapsed time between consecutive events of each user.
    time_diff = (
        events.groupby("user_id")["created_at"]
        .diff()
        .dt.total_seconds()
    )

    # Start a session at the first event or after a gap above the timeout.
    new_session = (
        time_diff.isna()
        | time_diff.gt(timeout)
    )

    # Number sessions independently for each user, starting at one.
    events["session_id"] = (
        new_session.groupby(events["user_id"])
        .cumsum()
        .astype("int64")
    )

    return events
