-- Scenario M10: Function EXECUTE leak
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m10_function_execute.sql
-- Expected failing checks (hand-written, see scenarios.md): 3 (function execute for emp_alice, emp_bob, emp_dave)
-- This file makes exactly ONE change.

GRANT EXECUTE ON FUNCTION department_of(TEXT) TO employee_role;
