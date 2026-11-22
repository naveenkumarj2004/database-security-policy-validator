-- Scenario M3: RLS switched off on customers
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m3_rls_off_customers.sql
-- Expected failing checks (hand-written, see scenarios.md): 5 (rows customers for the 3 employees and 2 managers)
-- This file makes exactly ONE change.

ALTER TABLE customers DISABLE ROW LEVEL SECURITY;
