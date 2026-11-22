"""Unit tests for function-permission checks. No database needed."""
import yaml
from exposure_check.functions import judge_function


def test_allowed_user():
    assert judge_function(True, "ok")[0] == "PASS"
    assert judge_function(True, "denied")[0] == "VIOLATION"


def test_forbidden_user():
    assert judge_function(False, "denied")[0] == "PASS"
    assert judge_function(False, "ok")[0] == "VIOLATION"


def test_missing_function_and_errors_are_never_pass():
    assert judge_function(True, "absent")[0] == "ERROR"
    assert judge_function(False, "absent")[0] == "ERROR"
    assert judge_function(False, "error", "boom")[0] == "ERROR"


def test_policy_file_has_function_rule():
    with open("policy/access_policy.yaml") as f:
        policy = yaml.safe_load(f)
    assert policy["functions"]["department_of"]["execute_roles"] == ["manager"]
