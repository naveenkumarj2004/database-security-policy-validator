-- Scenario C2: Harmless rename (same rule, new policy name)
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/c2_harmless_rename.sql
-- Expected failing checks (hand-written, see scenarios.md): none
-- This file makes exactly ONE change.

ALTER POLICY employee_own_row ON employees RENAME TO employee_own_row_v2;
