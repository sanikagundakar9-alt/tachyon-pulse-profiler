from typing import Dict, List, Tuple


class DifferentialAnalyzer:
    """
    Compares two folded-stack profiling snapshots (Baseline vs Current)
    to identify CPU regressions and performance improvements.
    """

    @staticmethod
    def parse_snapshot(snapshot: List[Tuple[str, int]]) -> Dict[str, int]:
        """Converts a list of (stack, count) tuples into a dictionary."""
        return {stack: int(count) for stack, count in snapshot}

    @classmethod
    def compare(
        cls,
        baseline: List[Tuple[str, int]],
        current: List[Tuple[str, int]],
        min_delta: int = 1,
    ) -> List[Dict]:
        """
        Diffs two profiling snapshots and returns sorted regression entries.

        Returns a list of dicts with:
          - stack: folded stack name
          - baseline: sample count in Commit A
          - current: sample count in Commit B
          - delta: current - baseline
          - pct_change: percentage change relative to baseline
          - status: 'REGRESSION', 'IMPROVEMENT', or 'UNCHANGED'
        """
        base_map = cls.parse_snapshot(baseline)
        curr_map = cls.parse_snapshot(current)

        all_stacks = set(base_map.keys()) | set(curr_map.keys())
        results: List[Dict] = []

        for stack in all_stacks:
            b_val = base_map.get(stack, 0)
            c_val = curr_map.get(stack, 0)
            delta = c_val - b_val

            if abs(delta) < min_delta:
                continue

            if b_val == 0:
                pct_change = 100.0
            else:
                pct_change = round((delta / b_val) * 100.0, 2)

            if delta > 0:
                status = "REGRESSION"
            elif delta < 0:
                status = "IMPROVEMENT"
            else:
                status = "UNCHANGED"

            results.append(
                {
                    "stack": stack,
                    "baseline": b_val,
                    "current": c_val,
                    "delta": delta,
                    "pct_change": pct_change,
                    "status": status,
                }
            )

        # Sort by largest regressions first
        results.sort(key=lambda x: x["delta"], reverse=True)
        return results

    @classmethod
    def format_report(cls, diff_results: List[Dict]) -> str:
        """Formats differential analysis results into a readable CLI table."""
        if not diff_results:
            return "No significant differences detected between snapshots."

        lines = [
            f"{'STATUS':<12} | {'BASE':>6} | {'CURR':>6} | {'DELTA':>7} | {'STACK'}",
            "-" * 75,
        ]
        for item in diff_results:
            sign = "+" if item["delta"] > 0 else ""
            lines.append(
                f"{item['status']:<12} | {item['baseline']:>6} | "
                f"{item['current']:>6} | {sign}{item['delta']:>6} | {item['stack']}"
            )
        return "\n".join(lines)


if __name__ == "__main__":
    # Quick local test (Commit A vs Commit B)
    commit_a = [
        ("main;handle_request;json.loads", 40),
        ("main;handle_request;db_query", 120),
        ("main;background_worker;compress", 30),
    ]
    commit_b = [
        ("main;handle_request;json.loads", 145),  # Regression!
        ("main;handle_request;db_query", 95),     # Improved!
        ("main;background_worker;compress", 30),  # Unchanged
        ("main;handle_request;new_validator", 25),  # New hotspot
    ]

    diff = DifferentialAnalyzer.compare(commit_a, commit_b)
    print("\n=== TachyonPulse Differential Report (Commit A vs Commit B) ===")
    print(DifferentialAnalyzer.format_report(diff))