-- 01_reset_roles_and_db.sql
-- Rebuilds the project database and test users from scratch.
-- Assumes lab_admin already exists (created once by hand).
-- Run with: sudo -u postgres psql < ~/exposure-lab/sql/01_reset_roles_and_db.sql

DROP DATABASE IF EXISTS exposure_lab;

DROP ROLE IF EXISTS emp_alice, emp_bob, emp_dave, mgr_carol, mgr_erin, hr_frank, aud_grace;
DROP ROLE IF EXISTS employee_role, manager_role, hr_role, auditor_role;

CREATE ROLE employee_role NOLOGIN;
CREATE ROLE manager_role  NOLOGIN;
CREATE ROLE hr_role       NOLOGIN;
CREATE ROLE auditor_role  NOLOGIN;

CREATE ROLE emp_alice LOGIN PASSWORD 'TestPass123' IN ROLE employee_role;
CREATE ROLE emp_bob   LOGIN PASSWORD 'TestPass123' IN ROLE employee_role;
CREATE ROLE emp_dave  LOGIN PASSWORD 'TestPass123' IN ROLE employee_role;
CREATE ROLE mgr_carol LOGIN PASSWORD 'TestPass123' IN ROLE manager_role;
CREATE ROLE mgr_erin  LOGIN PASSWORD 'TestPass123' IN ROLE manager_role;
CREATE ROLE hr_frank  LOGIN PASSWORD 'TestPass123' IN ROLE hr_role;
CREATE ROLE aud_grace LOGIN PASSWORD 'TestPass123' IN ROLE auditor_role;

CREATE DATABASE exposure_lab OWNER lab_admin;
