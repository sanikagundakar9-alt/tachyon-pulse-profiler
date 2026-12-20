import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Any

from profiler.diff_engine import DifferentialAnalyzer


def load_snapshot(file_path: str) -> List[Dict[str, Any]]:
    """Loads a JSON snapshot file containing folded stack samples."""
    path = Path(file_path)
    if not path.exists():
        print(f"Error: Snapshot file not found -> {file_path}", file=sys.stderr)
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, dict) and "top_stacks" in data:
        return data["top_stacks"]
    if isinstance(data, list):
        return data
    raise ValueError("Unsupported snapshot format. Expected a JSON list or dict with 'top_stacks'.")


def cmd_diff(args: argparse.Namespace) -> None:
    baseline = load_snapshot(args.baseline)
    current = load_snapshot(args.current)

    diff_results = DifferentialAnalyzer.compare(
        baseline,
        current,
        min_delta=args.min_delta,
    )

    if args.format == "json":
        print(json.dumps(diff_results, indent=2))
    else:
        print("\n=== TachyonPulse Differential Report ===")
        print(f"Baseline: {args.baseline}")
        print(f"Current : {args.current}\n")
        print(DifferentialAnalyzer.format_report(diff_results))

    # Exit with non-zero code if regressions exceed threshold (great for CI/CD!)
    if args.fail_on_regression:
        regressions = [r for r in diff_results if r["status"] == "REGRESSION"]
        if regressions:
            print(
                f"\n[CI ALERT] Detected {len(regressions)} performance regression(s)!",
                file=sys.stderr,
            )
            sys.exit(2)


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="tachyonpulse",
        description="TachyonPulse CLI — Zero-Overhead Profiler & Regression Analyzer",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    diff_parser = subparsers.add_parser(
        "diff",
        help="Compare two JSON profiling snapshots to detect regressions",
    )
    diff_parser.add_argument("baseline", help="Path to baseline snapshot (Commit A)")
    diff_parser.add_argument("current", help="Path to current snapshot (Commit B)")
    diff_parser.add_argument(
        "--min-delta",
        type=int,
        default=1,
        help="Minimum sample delta to report (default: 1)",
    )
    diff_parser.add_argument(
        "--format",
        choices=["table", "json"],
        default="table",
        help="Output format (default: table)",
    )
    diff_parser.add_argument(
        "--fail-on-regression",
        action="store_true",
        help="Exit with code 2 if any regression is found (useful for CI/CD pipelines)",
    )
    diff_parser.set_defaults(func=cmd_diff)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()