-- Scenario M6: Extra grant on the masked view
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m6_view_grant_employee.sql
-- Expected failing checks (hand-written, see scenarios.md): 3 (rows employees_masked for emp_alice, emp_bob, emp_dave)
-- This file makes exactly ONE change.

GRANT SELECT ON employees_masked TO employee_role;
