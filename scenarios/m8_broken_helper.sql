-- Scenario M8: Broken helper function (ignores its parameter)
-- Apply AFTER a fresh rebuild (01, 02, 03), as lab_admin:
--   psql -h localhost -U lab_admin -d exposure_lab -f scenarios/m8_broken_helper.sql
-- Expected failing checks (hand-written, see scenarios.md): 4 (rows employees and customers for mgr_carol, mgr_erin)
-- This file makes exactly ONE change.

-- Inside a SECURITY DEFINER function, current_user is the function OWNER (lab_admin),
-- not the caller. Owner and GRANTs are kept by CREATE OR REPLACE.
CREATE OR REPLACE FUNCTION department_of(p_username TEXT)
RETURNS INT
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = public
AS $$
    SELECT department_id FROM employees WHERE db_username = current_user;  -- the change
$$;
