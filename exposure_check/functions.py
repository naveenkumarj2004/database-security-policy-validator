"""Function checks: which users may run (EXECUTE) a helper function?

Assumes each function takes one TEXT argument (a username), like department_of(TEXT).
"""
import psycopg
from psycopg import sql
from .config import DB, TEST_PASSWORD


def try_function(user, function):
    """Log in as the user and try to call the function once."""
    try:
        with psycopg.connect(**DB, user=user, password=TEST_PASSWORD) as conn:
            conn.execute(sql.SQL("SELECT {}(%s)").format(sql.Identifier(function)), (user,))
        return "ok", ""
    except psycopg.errors.InsufficientPrivilege:
        return "denied", ""
    except psycopg.errors.UndefinedFunction:
        return "absent", ""
    except psycopg.Error as e:
        return "error", str(e).strip()


def judge_function(should_run, status, detail=""):
    """Compare what happened with what the YAML says should happen."""
    if status == "error":
        return "ERROR", detail
    if status == "absent":
        return "ERROR", "function not found (check YAML)"
    if should_run:
        if status == "ok":
            return "PASS", "can run"
        return "VIOLATION", f"should be able to run but was {status}"
    if status == "denied":
        return "PASS", "blocked (denied)"
    return "VIOLATION", "CAN RUN but should not"


def run_function_checks(policy):
    """Yield one result dict per (function, user) in the policy."""
    for function, rule in policy.get("functions", {}).items():
        allowed_roles = rule.get("execute_roles", [])
        for user, info in policy["users"].items():
            should_run = info["role"] in allowed_roles
            status, detail = try_function(user, function)
            result, text = judge_function(should_run, status, detail)
            yield {
                "check": "function", "user": user, "table": function,
                "target": "execute", "result": result, "detail": text,
            }
