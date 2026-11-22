-- Scenario M5: Salary added to the masked view
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m5_salary_in_view.sql
-- Expected failing checks (hand-written, see scenarios.md): 1 (denied salary on employees_masked for aud_grace)
-- This file makes exactly ONE change.

CREATE OR REPLACE VIEW employees_masked AS
SELECT
    e.employee_id,
    e.employee_name,
    d.department_name,
    left(e.email, 1) || '****@' || split_part(e.email, '@', 2) AS email_masked,
    e.salary                         -- the change: new column added at the end
FROM employees e
JOIN departments d ON d.department_id = e.department_id;
