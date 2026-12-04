import pandas as pd

from .sessions import assign_sessions

def mean_solving_time(events: pd.DataFrame) -> float:
    group_columns = ["user_id", "problem_id"]

    first_activity = (
        events.groupby(group_columns)["created_at"]
        .min()
        .rename("started_at")
    )

    successful_events = events[
        events["type"].eq("submit")
        & events["is_correct"].eq(1)
    ]

    first_success = (
        successful_events.groupby(group_columns)["created_at"]
        .min()
        .rename("solved_at")
    )

    solving_times = pd.concat(
        [first_activity, first_success],
        axis=1,
        join="inner",
    )

    solving_times["duration"] = (
        solving_times["solved_at"]
        - solving_times["started_at"]
    ).dt.total_seconds()

    solving_times = solving_times[
        solving_times["duration"] > 0
    ]

    if solving_times.empty:
        raise ValueError("No valid problem solving durations")

    problem_means = (
        solving_times.groupby("problem_id")["duration"]
        .mean()
    )

    return round(float(problem_means.mean()), 2)

def mean_daily_activity(events: pd.DataFrame) -> float:
    if events.empty:
        raise ValueError("No events available")

    events = events.copy()

    events["date"] = events["created_at"].dt.normalize()

    daily_bounds = (
        events.groupby(["user_id", "date"])["created_at"]
        .agg(["min", "max"])
    )

    daily_duration = (
        daily_bounds["max"]
        - daily_bounds["min"]
    ).dt.total_seconds()

    mean_hours = daily_duration.mean() / 3600

    return round(float(mean_hours), 2)

def mean_problems_per_session(events: pd.DataFrame) -> float:
    if events.empty:
        raise ValueError("No events available")

    sessions = assign_sessions(events)

    problems_per_session = (
        sessions.groupby(["user_id", "session_id"])["problem_id"]
        .nunique()
    )

    return round(float(problems_per_session.mean()), 2)

def peak_hour(events: pd.DataFrame) -> int:
    if events.empty:
        raise ValueError("No events available")

    hours = events["created_at"].dt.hour

    users_per_hour = (
        events.groupby(hours)["user_id"]
        .nunique()
        .sort_index()
    )

    return int(users_per_hour.idxmax())
