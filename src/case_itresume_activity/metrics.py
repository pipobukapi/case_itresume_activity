import pandas as pd

from .sessions import assign_sessions

def mean_solving_time(events: pd.DataFrame) -> float:
    # Track each user-problem pair independently.
    group_columns = ["user_id", "problem_id"]

    # Use the earliest event as the beginning of work on a problem.
    first_activity = (
        events.groupby(group_columns)["created_at"]
        .min()
        .rename("started_at")
    )

    # Only successful submissions can mark a problem as solved.
    successful_events = events[
        events["type"].eq("submit")
        & events["is_correct"].eq(1)
    ]

    # Ignore subsequent successful submissions for the same pair.
    first_success = (
        successful_events.groupby(group_columns)["created_at"]
        .min()
        .rename("solved_at")
    )

    # The inner join excludes problems without a successful submission.
    solving_times = pd.concat(
        [first_activity, first_success],
        axis=1,
        join="inner",
    )

    # Preserve fractional seconds when calculating elapsed time.
    solving_times["duration"] = (
        solving_times["solved_at"]
        - solving_times["started_at"]
    ).dt.total_seconds()

    # Exclude pairs with no positive elapsed time.
    solving_times = solving_times[
        solving_times["duration"] > 0
    ]

    if solving_times.empty:
        raise ValueError("No valid problem solving durations")

    # Give every problem equal weight regardless of its popularity.
    problem_means = (
        solving_times.groupby("problem_id")["duration"]
        .mean()
    )

    return round(float(problem_means.mean()), 2)

def mean_daily_activity(events: pd.DataFrame) -> float:
    if events.empty:
        raise ValueError("No events available")

    # Avoid adding a date column to the caller's DataFrame.
    events = events.copy()

    events["date"] = events["created_at"].dt.normalize()

    # Measure the full daily span, including breaks between events.
    daily_bounds = (
        events.groupby(["user_id", "date"])["created_at"]
        .agg(["min", "max"])
    )

    daily_duration = (
        daily_bounds["max"]
        - daily_bounds["min"]
    ).dt.total_seconds()

    # Average across observed user-days and convert seconds to hours.
    mean_hours = daily_duration.mean() / 3600

    return round(float(mean_hours), 2)

def mean_problems_per_session(events: pd.DataFrame) -> float:
    if events.empty:
        raise ValueError("No events available")

    # Reuse the common session segmentation logic.
    sessions = assign_sessions(events)

    # Session IDs are unique only within a user; count each problem once.
    problems_per_session = (
        sessions.groupby(["user_id", "session_id"])["problem_id"]
        .nunique()
    )

    return round(float(problems_per_session.mean()), 2)

def peak_hour(events: pd.DataFrame) -> int:
    if events.empty:
        raise ValueError("No events available")

    # Extract the hour of day without modifying the input.
    hours = events["created_at"].dt.hour

    # Count distinct users rather than the number of events.
    users_per_hour = (
        events.groupby(hours)["user_id"]
        .nunique()
        .sort_index()
    )

    # Sorted hours make ties resolve to the earliest hour.
    return int(users_per_hour.idxmax())
