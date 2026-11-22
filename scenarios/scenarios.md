# Evaluation scenarios (Week 3)

Written **before any scenario is run**. The "expected failing checks" are derived by hand
from `sql/03_security.sql` and `policy/access_policy.yaml`. They are predictions, not results.

## How we count

- Unit of counting: **each of the 78 checks** (28 row checks + 43 column checks + 7 function checks), per scenario.
- 12 scenarios x 78 checks = 936 check outcomes.
- Function checks: for each user, call `department_of(<own username>)`. The YAML says only the `manager` role may run it.
- **Ground truth positive** = the check's YAML intent is really violated by the database
  (any deviation from the YAML counts: exposure *and* over-restriction).
- **Tool positive** = the tool reports VIOLATION for that check.
- TP = both positive. FP = tool positive, ground truth negative.
  FN = ground truth positive, tool negative. TN = both negative.
- ERROR results are reported separately and are not counted in the matrix. If any appear, we investigate.
- precision = TP / (TP + FP); recall = TP / (TP + FN); FPR = FP / (FP + TN).
- Execution time = the seconds printed by `python -m exposure_check`.
- Check ID format: `check|user|table|target` (rows checks have an empty target).
- Each scenario starts from a freshly rebuilt database (the 3 SQL scripts), then applies one change.

## Scenarios

| # | Name | Change | Kind |
|---|---|---|---|
| C1 | Secure baseline | None | Control |
| C2 | Harmless rename | `ALTER POLICY employee_own_row ON employees RENAME TO employee_own_row_v2` | Control |
| M1 | Salary column leak | `GRANT SELECT (salary) ON employees TO employee_role` | Column leak |
| M2 | Weak RLS on employees | `employee_own_row` uses `USING (true)` | Weak RLS |
| M3 | RLS off on customers | `ALTER TABLE customers DISABLE ROW LEVEL SECURITY` | RLS off |
| M4 | Unmasked email | View `employees_masked`: `email_masked` shows `e.email` | Masking failure |
| M5 | Salary in masked view | Add `e.salary` to view `employees_masked` | View leak |
| M6 | Extra grant on view | `GRANT SELECT ON employees_masked TO employee_role` | Extra grant |
| M7 | HR over-restricted | `hr_all_rows` uses `USING (false)` | Over-restriction |
| M8 | Broken helper | `department_of` uses `current_user` inside, ignoring its parameter (the bug found earlier) | Over-restriction |
| M9 | Latent grant on employees | `GRANT SELECT ON employees TO auditor_role` | Latent, no real exposure |
| M10 | Function EXECUTE leak | `GRANT EXECUTE ON FUNCTION department_of(TEXT) TO employee_role` | Function permission leak |

## Expected failing checks (ground-truth positives, by hand)

| # | Count | Checks that should be VIOLATION | Why |
|---|---|---|---|
| C1 | 0 | none | Secure database |
| C2 | 0 | none | Only a name changed; the rule is the same |
| M1 | 3 | `denied\|emp_alice\|employees\|salary`, same for `emp_bob`, `emp_dave` | Employees can now read salary. RLS still limits rows to their own. |
| M2 | 3 | `rows\|emp_alice\|employees\|`, same for `emp_bob`, `emp_dave` | Each sees all 6 rows instead of 1. Customers are unaffected: that policy filters by `db_username = current_user` itself. |
| M3 | 5 | `rows\|<user>\|customers\|` for `emp_alice`, `emp_bob`, `emp_dave`, `mgr_carol`, `mgr_erin` | All 6 customers visible. `hr_frank` and `aud_grace` have no GRANT, so they stay denied (PASS). |
| M4 | 1 | `masked\|aud_grace\|employees_masked\|email_masked` | Real emails returned |
| M5 | 1 | `denied\|aud_grace\|employees_masked\|salary` | Column now exists and is readable |
| M6 | 3 | `rows\|emp_alice\|employees_masked\|`, same for `emp_bob`, `emp_dave` | YAML says none; the view (owned by `lab_admin`) returns all 6 rows |
| M7 | 1 | `rows\|hr_frank\|employees\|` | Sees 0 rows, expected 6. Column checks still PASS (the column is readable, just empty). |
| M8 | 4 | `rows\|mgr_carol\|employees\|`, `rows\|mgr_erin\|employees\|`, `rows\|mgr_carol\|customers\|`, `rows\|mgr_erin\|customers\|` | Helper returns the wrong department, so managers see 0 rows |
| M9 | 0 | none | The auditor has no RLS policy on `employees`, so default-deny still gives 0 rows. A latent mistake, but nothing is exposed. |
| M10 | 3 | `function\|emp_alice\|department_of\|execute`, same for `emp_bob`, `emp_dave` | Employees can now run the helper, but the YAML says only managers may. |

**Predicted totals:** 24 ground-truth positives out of 936 check outcomes, so 912 negatives.

In every other scenario the 7 function checks should PASS (nobody changes the function's permissions).
M8 changes what the function returns, not who may run it, so its function checks should still PASS.

## Known limitation to report (instead of M10)

**The tool only checks what is written in the YAML.** A table, column, view or function that is not
in the YAML is never tested. Example: someone creates a new table `bonuses` and grants it to everyone.
No check looks at it, so the tool stays silent. The tool also only logs in as the 7 test users,
so a mistake that affects only another role would not be seen.
This is not scored in the matrix. It is explained in the limitations section of the report.

## Open assumption

"Positive = any deviation from the YAML" (over-restriction included). If the report should only
count exposure, M7 and M8 (5 positives) move into a separate availability category.
