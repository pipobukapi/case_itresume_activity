import subprocess
import sys

import pytest

def run_cli(*args):
    # Use the same Python interpreter as the test runner.
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "case_itresume_activity",
            *map(str, args),
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

@pytest.mark.parametrize("argument", ["--path", "-p"])
def test_cli_success(sample_csv, argument):
    result = run_cli(argument, sample_csv)

    # Verify that the command completes successfully.
    assert result.returncode == 0

    assert "ItResume Activity Analysis" in result.stdout
    assert "Average solving time: 600.00" in result.stdout
    assert "Average daily activity: 1.25" in result.stdout
    assert "Average problems per session: 2.33" in result.stdout
    assert "Peak activity hour: 12:00 - 13:00" in result.stdout

def test_cli_help():
    result = run_cli("--help")

    # Verify that the command completes successfully.
    assert result.returncode == 0
    assert "--path" in result.stdout

def test_cli_missing_argument():
    result = run_cli()

    assert result.returncode == 2
    assert "required" in result.stderr

def test_cli_missing_file(tmp_path):
    result = run_cli(
        "--path",
        tmp_path / "nonexistent.csv",
    )

    assert result.returncode == 1
    assert "Error:" in result.stderr
