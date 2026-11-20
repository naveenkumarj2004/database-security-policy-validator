-- 03_security.sql
-- All security controls: CONNECT, GRANT, RLS, helper function, masked view.
-- Run as lab_admin inside exposure_lab.

-- Lock 1: front door (only the 4 job roles may connect)
REVOKE CONNECT ON DATABASE exposure_lab FROM PUBLIC;
GRANT CONNECT ON DATABASE exposure_lab TO employee_role, manager_role, hr_role, auditor_role;

-- Lock 2: table and column permissions (GRANT)
GRANT SELECT ON departments TO employee_role, manager_role, hr_role, auditor_role;
GRANT SELECT (employee_id, employee_name, email, department_id, db_username) ON employees TO employee_role;
GRANT SELECT ON employees TO manager_role, hr_role;
GRANT SELECT ON customers TO employee_role, manager_role;

-- Helper: returns the department of a given username
CREATE FUNCTION department_of(p_username TEXT)
RETURNS INT
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = public
AS $$
    SELECT department_id FROM employees WHERE db_username = p_username;
$$;

REVOKE EXECUTE ON FUNCTION department_of(TEXT) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION department_of(TEXT) TO manager_role;

-- Lock 3: row-level security on employees
ALTER TABLE employees ENABLE ROW LEVEL SECURITY;

CREATE POLICY employee_own_row ON employees
    FOR SELECT TO employee_role
    USING (db_username = current_user);

CREATE POLICY manager_own_department ON employees
    FOR SELECT TO manager_role
    USING (department_id = department_of(current_user));

CREATE POLICY hr_all_rows ON employees
    FOR SELECT TO hr_role
    USING (true);

-- Lock 3: row-level security on customers
ALTER TABLE customers ENABLE ROW LEVEL SECURITY;

CREATE POLICY employee_own_customers ON customers
    FOR SELECT TO employee_role
    USING (
        assigned_employee_id IN (
            SELECT employee_id FROM employees WHERE db_username = current_user
        )
    );

CREATE POLICY manager_department_customers ON customers
    FOR SELECT TO manager_role
    USING (
        assigned_employee_id IN (
            SELECT employee_id FROM employees
            WHERE department_id = department_of(current_user)
        )
    );

-- Lock 4: masked view for the auditor
CREATE VIEW employees_masked AS
SELECT
    e.employee_id,
    e.employee_name,
    d.department_name,
    left(e.email, 1) || '****@' || split_part(e.email, '@', 2) AS email_masked
FROM employees e
JOIN departments d ON d.department_id = e.department_id;

GRANT SELECT ON employees_masked TO auditor_role;
