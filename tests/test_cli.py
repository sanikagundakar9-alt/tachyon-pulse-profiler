import json
import subprocess
import sys


def run_cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "profiler.cli", *args],
        capture_output=True,
        text=True,
    )


def test_cli_diff_table_output():
    result = run_cli("diff", "samples/commit_a.json", "samples/commit_b.json")
    assert result.returncode == 0
    assert result.stdout.strip() != ""


def test_cli_diff_json_output():
    result = run_cli(
        "diff",
        "samples/commit_a.json",
        "samples/commit_b.json",
        "--format",
        "json",
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert isinstance(data, (dict, list))


def test_cli_diff_fail_on_regression():
    result = run_cli(
        "diff",
        "samples/commit_a.json",
        "samples/commit_b.json",
        "--fail-on-regression",
    )
    # Exit code 2 indicates a regression was detected; 0 means no regression
    assert result.returncode in (0, 2)