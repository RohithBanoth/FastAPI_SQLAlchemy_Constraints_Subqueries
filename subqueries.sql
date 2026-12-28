-- API 19: GET /reports/employees-by-department
-- Retrieve employees who belong to the IT department.
SELECT *
FROM employees
WHERE department_id=(
    SELECT department_id
    FROM departments
    WHERE department_name='IT'
)
ORDER BY employee_id;

-- API 20: GET /reports/above-average-salary
-- Retrieve employees earning more than the average salary.
SELECT *
FROM employees
WHERE salary>(
    SELECT AVG(salary)
    FROM employees
)
ORDER BY employee_id;

-- API 21: GET /reports/highest-salary
-- Retrieve employees receiving the highest salary.
SELECT *
FROM employees
WHERE salary=(
    SELECT MAX(salary)
    FROM employees
)
ORDER BY employee_id;

-- API 22: GET /reports/lowest-salary
-- Retrieve employees receiving the lowest salary.
SELECT *
FROM employees
WHERE salary=(
    SELECT MIN(salary)
    FROM employees
)
ORDER BY employee_id;

-- API 23: GET /reports/salary-comparison
-- Retrieve employees earning more than Rohith.
SELECT *
FROM employees
WHERE salary>(
    SELECT salary
    FROM employees
    WHERE email='rohith@gmail.com'
)
ORDER BY employee_id;

-- API 24: GET /reports/same-department
-- Retrieve employees belonging to the same department
-- as Rohith, excluding Rohith.
SELECT *
FROM employees
WHERE department_id=(
    SELECT department_id
    FROM employees
    WHERE email='rohith@gmail.com'
)
AND email<>'rohith@gmail.com'
ORDER BY employee_id;

-- API 25: GET /reports/above-average-age
-- Retrieve employees whose age is greater than the average age.
SELECT *
FROM employees
WHERE age>(
    SELECT AVG(age)
    FROM employees
)
ORDER BY employee_id;

-- API 26: GET /reports/second-highest-salary
-- Retrieve employees receiving the second-highest distinct salary.
SELECT *
FROM employees
WHERE salary=(
    SELECT DISTINCT salary
    FROM employees
    ORDER BY salary DESC
    LIMIT 1 OFFSET 1
)
ORDER BY employee_id;