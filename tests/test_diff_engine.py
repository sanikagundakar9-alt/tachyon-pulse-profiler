import pytest
from profiler.diff_engine import DifferentialAnalyzer


def test_parse_snapshot_tuples():
    data = [("main;fn_a", 10), ("main;fn_b", 25)]
    parsed = DifferentialAnalyzer.parse_snapshot(data)
    assert parsed == {"main;fn_a": 10, "main;fn_b": 25}


def test_parse_snapshot_dicts():
    data = [
        {"stack": "main;fn_a", "samples": 15},
        {"stack": "main;fn_b", "count": 30},
        {"name": "main;fn_c", "value": 5},
    ]
    parsed = DifferentialAnalyzer.parse_snapshot(data)
    assert parsed == {"main;fn_a": 15, "main;fn_b": 30, "main;fn_c": 5}


def test_compare_regression_and_improvement():
    baseline = [
        ("main;json.loads", 40),
        ("main;db_query", 120),
        ("main;unchanged", 30),
    ]
    current = [
        ("main;json.loads", 140),
        ("main;db_query", 80),
        ("main;unchanged", 30),
        ("main;new_fn", 20),
    ]

    results = DifferentialAnalyzer.compare(baseline, current)

    # Sorted by largest delta first
    assert len(results) == 3
    assert results[0]["stack"] == "main;json.loads"
    assert results[0]["status"] == "REGRESSION"
    assert results[0]["delta"] == 100
    assert results[0]["pct_change"] == 250.0

    assert results[1]["stack"] == "main;new_fn"
    assert results[1]["status"] == "REGRESSION"
    assert results[1]["delta"] == 20
    assert results[1]["pct_change"] == 100.0

    assert results[2]["stack"] == "main;db_query"
    assert results[2]["status"] == "IMPROVEMENT"
    assert results[2]["delta"] == -40


def test_compare_min_delta_filter():
    baseline = [("main;a", 10), ("main;b", 10)]
    current = [("main;a", 12), ("main;b", 25)]

    results = DifferentialAnalyzer.compare(baseline, current, min_delta=5)
    assert len(results) == 1
    assert results[0]["stack"] == "main;b"


def test_format_report_empty():
    assert "No significant differences" in DifferentialAnalyzer.format_report([])