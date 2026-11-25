# Intent-Aware PostgreSQL Data Exposure Validation

Course project for CIT 51600 Database Security (Purdue University, Fall 2026).

## What it does

This is a Python tool that finds data exposure in a PostgreSQL database.

1. It logs in to the database as different test users.
2. It checks what each user can really read (rows, columns, masked values, and who can run a helper function).
3. It compares that with a separate YAML file that says what each user *should* be able to read.
4. Every difference is reported as a **VIOLATION**.

The YAML file is written on its own, not copied from the database. So a wrong database rule cannot hide itself.

Scope: **read access only**. This is a proof of concept, not a production scanner.

## Test-only accounts and passwords

**Everything here is for testing only.**

- All data is **synthetic** (made up). No real people, no real data.
- The test users (`emp_alice`, `mgr_carol`, `hr_frank`, `aud_grace`, ...) all use the password `TestPass123`. This password is public on purpose and protects nothing.
- The `lab_admin` password is **not** in this repository. The tool asks for it when you run it.
- Do not use these accounts or passwords on a real database.

## What is in the folder

| Folder / file | What it is |
|---|---|
| `sql/` | 3 scripts that build the test database, data, roles and security rules |
| `policy/access_policy.yaml` | The intended access rules |
| `exposure_check/` | The Python tool |
| `tests/` | 11 unit tests (no database needed) |
| `scenarios/` | 12 scenarios: 2 controls and 10 deliberate mistakes, with the expected results |
| `scripts/` | `run_scenarios.sh` runs the scenarios, `score.py` scores them |
| `results/` | Real output from the full scenario run |

## How to run it

You need Ubuntu, PostgreSQL 16, Python 3.12 and Git.

```bash
# 1. Set up Python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Build the test database (this DROPS and recreates the database exposure_lab)
sudo -u postgres psql < sql/01_reset_roles_and_db.sql
psql -h localhost -U lab_admin -d exposure_lab -f sql/02_schema_data.sql
psql -h localhost -U lab_admin -d exposure_lab -f sql/03_security.sql

# 3. Run the checks
python -m exposure_check
```

Note: `01_reset_roles_and_db.sql` expects the role `lab_admin` to exist already.
Create it once by hand with your own password (a normal user, not a superuser).
Use that password when the tool asks.

The tool prints PASS, VIOLATION or ERROR for each check.
Exit code: 0 = clean, 1 = violations found, 2 = errors.

Run the unit tests: `python -m pytest -q`

## Results

I injected 10 mistakes (one per scenario) into a fresh database and ran the tool.
There were 12 scenarios x 78 checks = 936 check results. I wrote the expected failures by hand before running anything.

| View | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---|---|---|---|---|---|---|
| All mistakes (936) | 24 | 0 | 0 | 912 | 1.00 | 1.00 | 0.00 |
| Leaks only (931) | 19 | 0 | 0 | 912 | 1.00 | 1.00 | 0.00 |

Each run of 78 checks took about 0.25 seconds. These are real numbers from `results/20261122_162858/`.

A perfect score here only shows the tool works on these 12 simple cases. It does not prove it catches everything.

## Limitations

- It only checks what is written in the YAML. A new table, column or function that is not in the YAML is never tested.
- It only logs in as the 7 test users.
- Read access only. Write access (UPDATE, INSERT, DELETE) is not tested.
- RLS timing side-channels are out of scope.
