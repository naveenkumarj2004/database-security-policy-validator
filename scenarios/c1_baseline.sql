-- Scenario C1: Secure baseline (no change)
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/c1_baseline.sql
-- Expected failing checks (hand-written, see scenarios.md): none
-- This file makes exactly ONE change.

SELECT 1;  -- no-op: the database stays exactly as built
