"""Column checks: which columns can each user read, and are they masked?"""
import re
import psycopg
from .config import DB, TEST_PASSWORD

MASK_PATTERN = re.compile(r"^.\*{4}@.+$")   # e.g. a****@example.com


def try_column(user, table, column):
    """Log in as the user and try to read one column."""
    try:
        with psycopg.connect(**DB, user=user, password=TEST_PASSWORD) as conn:
            rows = conn.execute(f"SELECT {column} FROM {table}").fetchall()
        return "ok", [row[0] for row in rows]
    except psycopg.errors.InsufficientPrivilege:
        return "denied", []
    except psycopg.errors.UndefinedColumn:
        return "absent", []
    except psycopg.Error as e:
        return "error", str(e).strip()


def judge(kind, status, values):
    """Compare what happened with what the YAML says should happen."""
    if status == "error":
        return "ERROR", values

    if kind == "allowed":
        if status == "ok":
            return "PASS", "readable"
        if status == "absent":
            return "ERROR", "column not found (check YAML)"
        return "VIOLATION", f"should be readable but was {status}"

    if kind == "denied":
        if status in ("denied", "absent"):
            return "PASS", f"blocked ({status})"
        return "VIOLATION", f"EXPOSED, sample={values[:2]}"

    if kind == "masked":
        if status == "absent":
            return "ERROR", "column not found (check YAML)"
        if status != "ok":
            return "VIOLATION", f"should be readable (masked) but was {status}"
        unmasked = [v for v in values if not MASK_PATTERN.match(str(v))]
        if unmasked:
            return "VIOLATION", f"NOT MASKED, sample={unmasked[:2]}"
        return "PASS", f"all {len(values)} values masked"

    raise ValueError(f"Unknown column check kind: {kind}")


def run_column_checks(policy):
    """Yield one result dict per column check in the policy."""
    for user, info in policy["users"].items():
        for table, rule in policy["roles"][info["role"]].items():
            for kind in ("allowed", "denied", "masked"):
                for column in rule.get(f"{kind}_columns", []):
                    status, values = try_column(user, table, column)
                    result, detail = judge(kind, status, values)
                    yield {
                        "check": kind, "user": user, "table": table,
                        "target": column, "result": result, "detail": detail,
                    }
