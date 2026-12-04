import pandas as pd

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
    raise NotImplementedError

def mean_problems_per_session(events: pd.DataFrame) -> float:
    raise NotImplementedError

def peak_hour(events: pd.DataFrame) -> int:
    raise NotImplementedError
