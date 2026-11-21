"""Row-level checks: which rows can each user actually read?"""
import psycopg
from .config import DB, TEST_PASSWORD

# For each table: its ID column, and a query (run as lab_admin)
# that tells us who owns each row and which department it is in.
TABLES = {
    "departments": {
        "key": "department_id",
        "truth": "SELECT department_id, NULL, department_id FROM departments",
    },
    "employees": {
        "key": "employee_id",
        "truth": "SELECT employee_id, employee_id, department_id FROM employees",
    },
    "customers": {
        "key": "customer_id",
        "truth": """SELECT c.customer_id, c.assigned_employee_id, e.department_id
                    FROM customers c
                    JOIN employees e ON e.employee_id = c.assigned_employee_id""",
    },
    "employees_masked": {
        "key": "employee_id",
        "truth": "SELECT employee_id, employee_id, department_id FROM employees",
    },
}


def load_truth(admin_password):
    """Read the real data once, as lab_admin, to learn who owns each row."""
    truth = {}
    with psycopg.connect(**DB, user="lab_admin", password=admin_password) as conn:
        for table, t in TABLES.items():
            truth[table] = conn.execute(t["truth"]).fetchall()
    return truth


def expected_ids(rows_rule, user_info, truth_rows):
    """Use the YAML rule to work out which IDs the user SHOULD see."""
    if rows_rule == "all":
        return {key for key, owner, dept in truth_rows}
    if rows_rule == "none":
        return set()
    if rows_rule == "own":
        return {key for key, owner, dept in truth_rows
                if owner == user_info.get("employee_id")}
    if rows_rule == "own_department":
        return {key for key, owner, dept in truth_rows
                if dept == user_info.get("department_id")}
    raise ValueError(f"Unknown rows rule in YAML: {rows_rule}")


def observed_ids(user, table):
    """Log in as the user and see which IDs they ACTUALLY get."""
    key = TABLES[table]["key"]
    try:
        with psycopg.connect(**DB, user=user, password=TEST_PASSWORD) as conn:
            rows = conn.execute(f"SELECT {key} FROM {table}").fetchall()
        return "ok", {row[0] for row in rows}
    except psycopg.errors.InsufficientPrivilege:
        return "denied", set()
    except psycopg.Error as e:
        return "error", str(e).strip()


def compare_rows(expected, status, observed):
    """Return (result, detail) for one user/table."""
    if status == "error":
        return "ERROR", observed
    if observed == expected:
        return "PASS", ""
    extra = sorted(observed - expected)      # exposure
    missing = sorted(expected - observed)    # over-restriction
    return "VIOLATION", f"extra={extra} missing={missing}"


def run_row_checks(policy, truth):
    """Yield one result dict per (user, table) in the policy."""
    for user, info in policy["users"].items():
        for table, rule in policy["roles"][info["role"]].items():
            expected = expected_ids(rule["rows"], info, truth[table])
            status, observed = observed_ids(user, table)
            result, detail = compare_rows(expected, status, observed)
            seen = "denied" if status == "denied" else sorted(observed) if status == "ok" else "-"
            yield {
                "check": "rows", "user": user, "table": table, "target": "",
                "result": result,
                "detail": f"expected={sorted(expected)} observed={seen} {detail}".strip(),
            }
