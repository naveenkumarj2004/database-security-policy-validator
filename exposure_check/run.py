"""Entry point: run all checks and print one combined report.

Usage (from the project folder):  python -m exposure_check
Optional: set EXPOSURE_ADMIN_PASSWORD to skip the password prompt.
"""
import getpass
import os
import time
import yaml

from .config import POLICY_PATH
from .rows import load_truth, run_row_checks
from .columns import run_column_checks
from .functions import run_function_checks


def load_policy(path=POLICY_PATH):
    with open(path) as f:
        return yaml.safe_load(f)


def run_all(policy, admin_password):
    """Run every check. Returns a list of result dicts."""
    truth = load_truth(admin_password)
    return (list(run_row_checks(policy, truth))
            + list(run_column_checks(policy))
            + list(run_function_checks(policy)))


def summarize(results):
    counts = {"PASS": 0, "VIOLATION": 0, "ERROR": 0}
    for r in results:
        counts[r["result"]] += 1
    return counts


def print_report(results, seconds):
    for r in results:
        print(f"{r['result']:9} {r['check']:8} {r['user']:10} "
              f"{r['table']:17} {r['target']:15} {r['detail']}")
    c = summarize(results)
    print()
    print(f"Total: {len(results)}  PASS: {c['PASS']}  "
          f"VIOLATION: {c['VIOLATION']}  ERROR: {c['ERROR']}  "
          f"({seconds:.2f}s)")


def main():
    policy = load_policy()
    admin_password = (os.environ.get("EXPOSURE_ADMIN_PASSWORD")
                      or getpass.getpass("lab_admin password: "))
    start = time.perf_counter()
    results = run_all(policy, admin_password)
    print_report(results, time.perf_counter() - start)
    # Exit code: 0 clean, 1 violations found, 2 errors (useful for scripts)
    c = summarize(results)
    return 2 if c["ERROR"] else 1 if c["VIOLATION"] else 0
