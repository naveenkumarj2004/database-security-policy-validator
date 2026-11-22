-- Scenario M1: Salary column leak
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m1_salary_grant.sql
-- Expected failing checks (hand-written, see scenarios.md): 3 (denied salary for emp_alice, emp_bob, emp_dave)
-- This file makes exactly ONE change.

GRANT SELECT (salary) ON employees TO employee_role;
