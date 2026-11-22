# Project handover — CIT 51600 Database Security (for Claude Code CLI)

Last updated: 2026-11-22. Put this file in `~/exposure-lab/` as `CLAUDE.md` so Claude Code reads it automatically.

---

## 1. Who I am and how to work with me

- Naveen Kumar Jeevanantham, M.S. Cybersecurity and Trusted Systems, Purdue University (West Lafayette).
- Course: **CIT 51600 – Database Security**, Fall 2026.
- I am **new to PostgreSQL and Python database code**. Teach me as you go.

**Rules for Claude (important):**
- Explain in **short, simple English** first. One idea at a time. No long paragraphs.
- When I ask a question, answer **only that question**, plainly. Say the key point directly.
- Give **one step at a time** (1–2 commands max), explain what each command does, and say what success looks like.
- **Ask me to paste the output** before moving on. Don't assume a command worked.
- Troubleshoot errors; don't skip them.
- When I ask "in database terms", use real terms (role, table, row, column, policy), not analogies.
- Do **not** run destructive commands (DROP, rebuild) without telling me first.
- Use free/open-source tools only. Synthetic data only. Least privilege always.
- **Never invent results or measurements.** All numbers must come from real runs.
- Keep the project scope. Don't change the idea without a good reason.

---

## 2. The project

**Title:** Intent-Aware PostgreSQL Data Exposure Validation: Automated Security Testing of Database Access Policies

**Research question (from my proposal):** Can automated tests that compare independently defined access requirements with actual PostgreSQL query results detect unauthorized exposure of rows or sensitive fields caused by role permissions, Row-Level Security (RLS), and masking configurations?

**In one line:** a Python tool that logs in as different database users, checks what each one can actually read, and compares it against a separate YAML file that says what each one *should* read. Any mismatch is reported as a violation.

**Scope:** read access only (rows, restricted columns, masking). Write/UPDATE tests are an optional extension, not in the proposal. It's a proof of concept, not a production scanner.

**Proposal references:** Sandhu et al. 1996 (RBAC); Rizvi et al. 2004 (fine-grained access control, SIGMOD); PostgreSQL docs on Row Security Policies and on Roles/Privileges; pgTAP.
**Suggested extra reference:** Martin & Xie, "A Fault Model and Mutation Testing of Access Control Policies", WWW 2007 (supports the evaluation method: inject mistakes, measure detection).
**Related tools (baseline candidates):** pgTAP, rlsautotest, rlsgrid, pgrls, pgsql-test.
**Limitation to mention:** RLS timing side-channels (SIGMOD 2023 paper) are out of scope.

**4-week plan:**
| Week | Work | Status |
|---|---|---|
| 1 | Database, roles, locks, first YAML | ✅ Done |
| 2 | Python engine: connect, read YAML, compare, report | ~60–70% |
| 3 | 8–12 scenarios incl. deliberate misconfigurations; TP/FP/FN/TN, precision, recall, FPR, execution time; optional baseline | ✅ Scenarios run and scored (baseline optional, not done) |
| 4 | Fix issues, report, limitations, demo, GitHub | Not started |

---

## 3. Environment (confirmed)

- Ubuntu 24.04 VM on a Mac (aarch64). Hostname `mymac`, user `naveenj`.
- PostgreSQL **16.15** server, cluster `16 main`, port 5432, online, starts on boot. `psql` 16.15.
- Python 3.12.3, Git 2.43.0.
- Project folder: **`~/exposure-lab/`**
- Python virtual environment: `~/exposure-lab/.venv` → activate with `source .venv/bin/activate` (prompt shows `(.venv)`).
- Installed: psycopg 3.3.9 (+binary), PyYAML 6.0.3, pytest 9.2.0 (pinned in `requirements.txt`).

**Note:** folder is `exposure-lab` (dash); database is `exposure_lab` (underscore).

---

## 4. Database design (confirmed, built from scripts)

**Database:** `exposure_lab`, owner `lab_admin` (non-superuser; created once by hand with a password the user knows).

**Tables + synthetic data:**
- `departments(department_id, department_name)`: 1 Engineering, 2 Sales, 3 Human Resources
- `employees(employee_id, employee_name, email, department_id, salary, db_username)`:
  - 1 Alice Brown / emp_alice / D1 / 85000
  - 2 Bob Smith / emp_bob / D1 / 78000
  - 3 Carol White / mgr_carol / D1 / 110000
  - 4 Dave Green / emp_dave / D2 / 65000
  - 5 Erin Black / mgr_erin / D2 / 95000
  - 6 Frank Gray / hr_frank / D3 / 90000
  - emails are `<firstname>@example.com`
- `customers(customer_id, customer_name, customer_email, assigned_employee_id)`: 101, 102 → Alice; 103 → Bob; 104, 105 → Dave; 106 → Erin

**Roles:**
- Group roles (NOLOGIN): `employee_role`, `manager_role`, `hr_role`, `auditor_role`
- Test users (LOGIN, password `TestPass123`, test-only):
  emp_alice, emp_bob, emp_dave → employee_role; mgr_carol, mgr_erin → manager_role; hr_frank → hr_role; aud_grace → auditor_role

**Security controls (the "locks"):**
1. CONNECT on `exposure_lab` revoked from PUBLIC, granted only to the 4 group roles.
2. GRANTs:
   - departments: SELECT to all 4 roles
   - employees: column-level SELECT (all except `salary`) to employee_role; full SELECT to manager_role, hr_role; auditor none
   - customers: SELECT to employee_role, manager_role
3. RLS on employees: `employee_own_row` (db_username = current_user), `manager_own_department` (department_id = department_of(current_user)), `hr_all_rows` (true)
4. RLS on customers: `employee_own_customers`, `manager_department_customers`
5. Helper `department_of(TEXT)` — SECURITY DEFINER, `SET search_path = public`, owner lab_admin, EXECUTE only to manager_role
6. Masked view `employees_masked` (employee_id, employee_name, department_name, email_masked as `a****@example.com`, no salary), owner lab_admin, SELECT to auditor_role only

**Intended access (summary):**
| Role | departments | employees | customers | employees_masked |
|---|---|---|---|---|
| Employee | all | own row, no salary | own | none |
| Manager | all | own department, with salary | own department | none |
| HR | all | all, with salary | none | none |
| Auditor | all | none | none | all, email masked, no salary |

**Finding worth reporting:** the first manager helper used `current_user` inside a SECURITY DEFINER function, which returns the function owner (lab_admin), so managers saw 0 rows. It failed closed. Fixed by passing `current_user` from the policy as a parameter. A real example of "a rule that looks right but doesn't behave as intended".

---

## 5. Files in `~/exposure-lab/`

| File | Purpose | In Git? |
|---|---|---|
| `sql/01_reset_roles_and_db.sql` | Drop/recreate database, group roles, test users | ✅ |
| `sql/02_schema_data.sql` | Tables + synthetic data | ✅ |
| `sql/03_security.sql` | CONNECT, GRANTs, helper, RLS, masked view | ✅ |
| `policy/access_policy.yaml` | Intended access policy (independent of SQL) | ✅ |
| `exposure_check/config.py` | Shared settings: DB connection, test password, policy path | ✅ |
| `exposure_check/rows.py` | Row-level checks (who can read which rows) | ✅ |
| `exposure_check/columns.py` | Column + masking checks | ✅ |
| `exposure_check/functions.py` | Function checks: who may run (EXECUTE) `department_of` | ✅ |
| `exposure_check/run.py` | Runs all checks, prints one combined report, sets exit code | ✅ |
| `exposure_check/__main__.py` | Makes `python -m exposure_check` work | ✅ |
| `tests/test_logic.py` | 7 pytest unit tests for rows/columns comparison logic (no database needed) | ✅ |
| `tests/test_functions.py` | 4 pytest unit tests for the function checks (no database needed) | ✅ |
| `scenarios/scenarios.md` | Week 3 plan: 12 scenarios, counting rules, hand-written expected failures | ✅ |
| `scenarios/*.sql` | 12 files (c1, c2, m1–m10), one change each. Run for real on 2026-11-22 | ✅ |
| `scripts/run_scenarios.sh` | Runs the scenarios: rebuild DB, apply one file, run the checker, save output to `results/<timestamp>/`. Asks before dropping the DB | ✅ |
| `scripts/score.py` | Scores a results folder against the hand-written expected failures (TP/FP/FN/TN, precision, recall, FPR, time). Usage: `python3 -I scripts/score.py results/<folder>` | ✅ |
| `results/20261122_162858/` | Real output of the full 12-scenario run (`c1.txt` … `m10.txt`, setup logs, `summary.txt`) | ✅ |
| `requirements.txt`, `.gitignore` | Python deps; ignores .venv, __pycache__, .pytest_cache | ✅ |
| `CLAUDE.md` | This handover file | ✅ |

The old `check_rows.py`, `check_columns.py` and `try_*.py` files were removed (the two checkers are still in Git history).

**Git commits so far (branch `master`, not pushed to GitHub):**
`be6ff26` SQL scripts → `a0c7786` YAML → `2bac73a` requirements + gitignore → `7e6119d` row checker → `ca7803c` column checker → `9dfbe3d` exposure_check package + tests → `a555ec8` remove old standalone checkers → CLAUDE.md handover (see `git log`).

**Rebuild the whole database (confirmed working):**
```bash
sudo -u postgres psql < ~/exposure-lab/sql/01_reset_roles_and_db.sql
psql -h localhost -U lab_admin -d exposure_lab -f ~/exposure-lab/sql/02_schema_data.sql
psql -h localhost -U lab_admin -d exposure_lab -f ~/exposure-lab/sql/03_security.sql
```
(No psql sessions may be open into exposure_lab during step 1.)

**YAML structure:** `users:` (role, employee_id, department_id per test user) and `roles:` → per table: `rows: all | own | own_department | none`, plus optional `allowed_columns`, `denied_columns`, `masked_columns`. A separate top-level `functions:` section lists, per function, the roles that may run it (`execute_roles`); other roles must be blocked. Currently: `department_of` → `[manager]`.

---

## 6. Python engine (the `exposure_check` package)

**Run it** (from `~/exposure-lab`, venv active): `python -m exposure_check`
- Asks once for the `lab_admin` password (getpass). Or set `EXPOSURE_ADMIN_PASSWORD` to skip the prompt.
- `lab_admin` is used only to learn who owns each row. Rules come only from the YAML.
- Exit code: 0 = clean, 1 = violations found, 2 = errors.

**What it checks (confirmed on 2026-11-21):**
- **Rows** (`rows.py`): expected IDs = YAML rule + ownership data; observed IDs = log in as each test user and `SELECT <key> FROM <table>`. VIOLATION shows `extra=` (exposure) and `missing=` (over-restriction). 28 checks.
- **Columns** (`columns.py`): `allowed_columns` must be readable; `denied_columns` must be blocked (InsufficientPrivilege) or absent (UndefinedColumn); `masked_columns` must match `^.\*{4}@.+$`. Violations print a sample as evidence. 43 checks.
- **Functions** (`functions.py`): for each user, call `department_of(<own username>)`. Roles in the YAML `execute_roles` must be able to run it; all others must get InsufficientPrivilege. 7 checks.
- Statuses: PASS / VIOLATION / ERROR. Any unexpected psycopg error is ERROR, never PASS.
- Each check is a result dict: `check, user, table, target, result, detail`. This is what Week 3 will count for TP/FP/FN/TN.

**Result on the secure database:**
- Rows + columns only (before function checks existed): `Total: 71  PASS: 71  VIOLATION: 0  ERROR: 0  (0.25s)` (real run, 2026-11-21).
- Function checks alone on the secure database: 7/7 PASS (real run, 2026-11-22).
- Full run with all 78 checks: `Total: 78  PASS: 78  VIOLATION: 0  ERROR: 0  (0.29s)` (real run by me, 2026-11-22).

**Tests:** `python -m pytest -q` → 11 unit tests pass (7 + 4). They test the comparison logic only and never connect to PostgreSQL.

---

## 7. Exactly where we stopped (resume here)

Week 2 is **done**. Week 3 scenario runs and scoring are **done** (2026-11-22). Remaining: optional baseline, then Week 4 (report, demo, GitHub).

1. `cd ~/exposure-lab` → `source .venv/bin/activate`
2. `git log --oneline` → latest commits: scenario runner + results, then score.py + CLAUDE.md update.
3. `python -m exposure_check` → expect 78/78 PASS on a freshly built database (28 rows + 43 columns + 7 functions). The last scenario run ended with a rebuild, so the DB should be in its secure state.

**Week 3 results (real run, `results/20261122_162858/`, scored with `scripts/score.py`):**
- Each scenario = fresh rebuild + one change + `python -m exposure_check`. 12 scenarios x 78 checks = 936 outcomes. No ERROR results. Each run took 0.24–0.25 s (mean 0.247 s).
- Violations per scenario: C1 0, C2 0, M1 3, M2 3, M3 5, M4 1, M5 1, M6 3, M7 1, M8 4, M9 0, M10 3. Every one matched the hand-written prediction in `scenarios/scenarios.md` exactly (same check IDs, none missed, none extra).

| View | TP | FP | FN | TN | Precision | Recall | FPR |
|---|---|---|---|---|---|---|---|
| All mistakes (936 outcomes) | 24 | 0 | 0 | 912 | 1.00 | 1.00 | 0.00 |
| Leaks only (931 outcomes) | 19 | 0 | 0 | 912 | 1.00 | 1.00 | 0.00 |

- "Leaks only" excludes the 5 over-restriction checks (M7: 1, M8: 4) from the matrix. Only those 5 checks are excluded, not whole scenarios. (M3 also has `mgr_carol` / `mgr_erin` customers checks that are real leaks, so they stay counted.)
- M9 (latent grant to auditor) gave 0 violations, as predicted: no RLS policy for the auditor, so default-deny still returns 0 rows.
- Caution for the report: the predictions were written by me (with knowledge of the tool) and the scenarios are single, simple changes. A perfect score shows the tool works on these 12 cases. It does not prove it catches everything.

**Next**
- Known limitation to report: the tool only checks what is written in the YAML (e.g. a new table granted to everyone is invisible). Also out of scope: RLS timing side-channels, write access.
- Optional baseline: pgTAP or rlsautotest on overlapping checks.
- Week 4: write the report (use the table above; numbers come only from real runs), limitations, demo, README, GitHub.

**Small to-dos:**
- Add a README before the repo goes public.

**Postponed by me:**
- GitHub upload: username `naveenkumarj2004`. Plan: install `gh`, log in, create a **private** repo first, switch to public after grading (check course policy). Add a README before going public.

---

## 8. Things I asked to be given later

1. **"Give me that"**: how this project differs from existing tools. Most tools read the database's own policies to decide what to test, so a wrong policy becomes a wrong test. This project writes the intended rules separately (YAML), compares them with observed behavior, covers GRANT + RLS + masking together, and measures accuracy by injecting mistakes.
2. **Columns vs rows example:** GRANT hides the salary *column* (Alice can't see anyone's salary); RLS hides other people's *rows* (Alice can't see Bob's row). Together Alice sees only her own row without salary.
3. **Clearer flowcharts:** one simple chart per person (Alice, Carol, Frank, Grace) showing exactly what each one can and can't see.
