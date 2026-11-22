-- Scenario M4: Unmasked email in the auditor view
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m4_unmasked_email.sql
-- Expected failing checks (hand-written, see scenarios.md): 1 (masked email_masked for aud_grace)
-- This file makes exactly ONE change.

CREATE OR REPLACE VIEW employees_masked AS
SELECT
    e.employee_id,
    e.employee_name,
    d.department_name,
    e.email AS email_masked          -- the change: real email, no masking
FROM employees e
JOIN departments d ON d.department_id = e.department_id;
