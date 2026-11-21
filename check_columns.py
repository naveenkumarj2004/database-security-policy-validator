import re
import yaml
import psycopg

DB = dict(host="localhost", dbname="exposure_lab")
TEST_PASSWORD = "TestPass123"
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


def check(kind, user, table, column):
    """Compare what happened with what the YAML says should happen."""
    status, values = try_column(user, table, column)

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


def main():
    with open("policy/access_policy.yaml") as f:
        policy = yaml.safe_load(f)

    counts = {"PASS": 0, "VIOLATION": 0, "ERROR": 0}

    for user, info in policy["users"].items():
        for table, rule in policy["roles"][info["role"]].items():
            for kind in ("allowed", "denied", "masked"):
                for column in rule.get(f"{kind}_columns", []):
                    result, detail = check(kind, user, table, column)
                    counts[result] += 1
                    print(f"{result:9} {user:10} {table:17} {kind:8} {column:15} {detail}")

    print()
    print(f"Total: {sum(counts.values())}  "
          f"PASS: {counts['PASS']}  VIOLATION: {counts['VIOLATION']}  ERROR: {counts['ERROR']}")


if __name__ == "__main__":
    main()
