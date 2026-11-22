-- Scenario M9: Latent grant on employees for the auditor
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m9_latent_auditor_grant.sql
-- Expected failing checks (hand-written, see scenarios.md): 0 (RLS has no auditor policy, so the auditor still sees 0 rows)
-- This file makes exactly ONE change.

GRANT SELECT ON employees TO auditor_role;
