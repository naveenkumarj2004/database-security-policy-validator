-- Scenario M7: HR over-restricted
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m7_hr_over_restricted.sql
-- Expected failing checks (hand-written, see scenarios.md): 1 (rows employees for hr_frank)
-- This file makes exactly ONE change.

ALTER POLICY hr_all_rows ON employees USING (false);
