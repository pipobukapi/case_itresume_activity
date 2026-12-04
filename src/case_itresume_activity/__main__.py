import argparse
import sys
from pathlib import Path

from .data import load_events
from .metrics import (
    mean_solving_time,
    mean_daily_activity,
    mean_problems_per_session,
    peak_hour,
)

def parse_args() -> argparse.Namespace:
    # Define the required input path and its short alias.
    parser = argparse.ArgumentParser(
        prog="case_itresume_activity",
        description="Analyze ItResume user activity.",
    )

    parser.add_argument(
        "-p",
        "--path",
        type=Path,
        required=True,
        help="Path to the CSV file containing user events.",
    )

    return parser.parse_args()

def main() -> int:
    args = parse_args()

    # Load the dataset and calculate all metrics before printing results.
    try:
        events = load_events(args.path)

        solving_time = mean_solving_time(events)
        daily_activity = mean_daily_activity(events)
        problems_per_session = mean_problems_per_session(events)
        popular_hour = peak_hour(events)

    # Report expected input errors without a traceback.
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    # Wrap the end of the final hourly interval to midnight.
    next_hour = (popular_hour + 1) % 24

    print("ItResume Activity Analysis")
    print("-" * 50)

    # Display basic dataset statistics before the analytical metrics.
    print(f"Source: {args.path}")
    print(f"Events: {len(events)}")
    print(f"Users: {events['user_id'].nunique()}")
    print(f"Problems: {events['problem_id'].nunique()}")

    print("-" * 50)

    print(
        f"Average solving time: "
        f"{solving_time:.2f} seconds"
    )

    print(
        f"Average daily activity: "
        f"{daily_activity:.2f} hours"
    )

    print(
        f"Average problems per session: "
        f"{problems_per_session:.2f}"
    )

    print(
        f"Peak activity hour: "
        f"{popular_hour:02d}:00 - {next_hour:02d}:00"
    )

    # A zero exit status signals successful completion.
    return 0

if __name__ == "__main__":
    sys.exit(main())
