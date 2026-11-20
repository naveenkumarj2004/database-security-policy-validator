-- 02_schema_data.sql
-- Creates the tables and inserts synthetic (fake) data.
-- Run as lab_admin inside exposure_lab.

CREATE TABLE departments (
    department_id   INT PRIMARY KEY,
    department_name TEXT NOT NULL
);

CREATE TABLE employees (
    employee_id   INT PRIMARY KEY,
    employee_name TEXT NOT NULL,
    email         TEXT NOT NULL,
    department_id INT NOT NULL REFERENCES departments(department_id),
    salary        NUMERIC(10,2) NOT NULL,
    db_username   TEXT UNIQUE NOT NULL
);

CREATE TABLE customers (
    customer_id          INT PRIMARY KEY,
    customer_name        TEXT NOT NULL,
    customer_email       TEXT NOT NULL,
    assigned_employee_id INT NOT NULL REFERENCES employees(employee_id)
);

INSERT INTO departments (department_id, department_name) VALUES
    (1, 'Engineering'),
    (2, 'Sales'),
    (3, 'Human Resources');

INSERT INTO employees (employee_id, employee_name, email, department_id, salary, db_username) VALUES
    (1, 'Alice Brown', 'alice@example.com', 1,  85000.00, 'emp_alice'),
    (2, 'Bob Smith',   'bob@example.com',   1,  78000.00, 'emp_bob'),
    (3, 'Carol White', 'carol@example.com', 1, 110000.00, 'mgr_carol'),
    (4, 'Dave Green',  'dave@example.com',  2,  65000.00, 'emp_dave'),
    (5, 'Erin Black',  'erin@example.com',  2,  95000.00, 'mgr_erin'),
    (6, 'Frank Gray',  'frank@example.com', 3,  90000.00, 'hr_frank');

INSERT INTO customers (customer_id, customer_name, customer_email, assigned_employee_id) VALUES
    (101, 'Acme Corp',     'contact@acme.example.com',   1),
    (102, 'Blue Sky Ltd',  'info@bluesky.example.com',   1),
    (103, 'Cedar Systems', 'hello@cedar.example.com',    2),
    (104, 'Delta Foods',   'sales@delta.example.com',    4),
    (105, 'Echo Media',    'team@echo.example.com',      4),
    (106, 'Falcon Travel', 'support@falcon.example.com', 5);

