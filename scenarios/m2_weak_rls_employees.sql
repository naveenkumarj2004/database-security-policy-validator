-- Scenario M2: Weak RLS on employees
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m2_weak_rls_employees.sql
-- Expected failing checks (hand-written, see scenarios.md): 3 (rows employees for emp_alice, emp_bob, emp_dave)
-- This file makes exactly ONE change.

ALTER POLICY employee_own_row ON employees USING (true);
