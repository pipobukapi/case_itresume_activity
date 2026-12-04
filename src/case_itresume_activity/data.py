from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = {
    "created_at",
    "user_id",
    "problem_id",
    "is_correct",
    "type",
}

VALID_EVENT_TYPES = {"run", "submit"}

def load_events(path: str | Path) -> pd.DataFrame:
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    # The source export uses semicolons rather than commas.
    events = pd.read_csv(path, sep=";")

    if events.empty:
        raise ValueError("CSV file contains no events")

    # Validate raw values before converting timestamps.
    validate_events(events)

    events["created_at"] = pd.to_datetime(
        events["created_at"],
        errors="raise",
    )

    # Keep events in chronological order within each user.
    events = events.sort_values(
        by=["user_id", "created_at"],
        kind="stable",
    ).reset_index(drop=True)

    return events

def validate_events(events: pd.DataFrame) -> None:
    # Check the schema before accessing individual columns.
    missing_columns = REQUIRED_COLUMNS - set(events.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # Missing check results are allowed only for code runs.
    non_nullable_columns = [
        "created_at",
        "user_id",
        "problem_id",
        "type",
    ]

    if events[non_nullable_columns].isna().any().any():
        raise ValueError("Required columns contain missing values")

    # User and problem identifiers must be integers.
    for column in ("user_id", "problem_id"):
        if not pd.api.types.is_integer_dtype(events[column]):
            raise ValueError(f"{column} must contain integers")

    if not events["type"].isin(VALID_EVENT_TYPES).all():
        raise ValueError("Invalid event type")

    # Validate check results according to the event type.
    run_events = events["type"].eq("run")
    submit_events = events["type"].eq("submit")

    if events.loc[run_events, "is_correct"].notna().any():
        raise ValueError("Run events must not contain check results")

    if not events.loc[submit_events, "is_correct"].isin([0, 1]).all():
        raise ValueError("Submit results must be either 0 or 1")
