"""Unit tests for the comparison logic. No database needed."""
import pytest
from exposure_check.rows import expected_ids, compare_rows
from exposure_check.columns import judge

TRUTH = [(1, 1, 1), (2, 2, 1), (3, 3, 1), (4, 4, 2)]  # (key, owner, dept)


def test_expected_all_none_own_department():
    user = {"employee_id": 1, "department_id": 1}
    assert expected_ids("all", user, TRUTH) == {1, 2, 3, 4}
    assert expected_ids("none", user, TRUTH) == set()
    assert expected_ids("own", user, TRUTH) == {1}
    assert expected_ids("own_department", user, TRUTH) == {1, 2, 3}


def test_unknown_rule_raises():
    with pytest.raises(ValueError):
        expected_ids("bogus", {}, TRUTH)


def test_compare_rows_pass_extra_missing_error():
    assert compare_rows({1}, "ok", {1})[0] == "PASS"
    result, detail = compare_rows({1}, "ok", {1, 2})
    assert result == "VIOLATION" and "extra=[2]" in detail
    result, detail = compare_rows({1, 2}, "ok", {1})
    assert result == "VIOLATION" and "missing=[2]" in detail
    assert compare_rows(set(), "denied", set())[0] == "PASS"
    assert compare_rows({1}, "error", "boom")[0] == "ERROR"


def test_denied_column():
    assert judge("denied", "denied", [])[0] == "PASS"
    assert judge("denied", "absent", [])[0] == "PASS"
    assert judge("denied", "ok", [85000])[0] == "VIOLATION"


def test_allowed_column():
    assert judge("allowed", "ok", [1])[0] == "PASS"
    assert judge("allowed", "denied", [])[0] == "VIOLATION"
    assert judge("allowed", "absent", [])[0] == "ERROR"


def test_masked_column():
    assert judge("masked", "ok", ["a****@example.com"])[0] == "PASS"
    assert judge("masked", "ok", ["alice@example.com"])[0] == "VIOLATION"
    assert judge("masked", "denied", [])[0] == "VIOLATION"


def test_error_is_never_pass():
    for kind in ("allowed", "denied", "masked"):
        assert judge(kind, "error", "boom")[0] == "ERROR"
