-- 1. NOT NULL CONSTRAINT
CREATE TABLE employees(
    employee_id INT NOT NULL,
    employee_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone_number VARCHAR(15)
);

-- 2. ADD NOT NULL
ALTER TABLE employees
ALTER COLUMN phone_number SET NOT NULL;

-- 3. DROP NOT NULL
ALTER TABLE employees
ALTER COLUMN phone_number DROP NOT NULL;

-- 4. UNIQUE CONSTRAINT
ALTER TABLE employees
ADD CONSTRAINT uq_employees_email UNIQUE(email);

-- 5. ADD UNIQUE
ALTER TABLE employees
ADD CONSTRAINT uq_employees_phone UNIQUE(phone_number);

-- 6. DROP UNIQUE
ALTER TABLE employees
DROP CONSTRAINT uq_employees_phone;

-- 7. PRIMARY KEY CONSTRAINT
ALTER TABLE employees
ADD CONSTRAINT pk_employees PRIMARY KEY(employee_id);

-- 8. CREATE PARENT TABLE
CREATE TABLE departments(
    department_id INT PRIMARY KEY,
    department_name VARCHAR(100) NOT NULL UNIQUE
);

-- 9. ADD COLUMN
ALTER TABLE employees
ADD COLUMN department_id INT;

-- 10. FOREIGN KEY CONSTRAINT
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id);

-- 11. DROP FOREIGN KEY
ALTER TABLE employees
DROP CONSTRAINT fk_employees_department;

-- 12. ON DELETE CASCADE
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id)
ON DELETE CASCADE;

-- 13. ON DELETE SET NULL
ALTER TABLE employees
DROP CONSTRAINT fk_employees_department;
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id)
ON DELETE SET NULL;

-- 14. ON DELETE RESTRICT
ALTER TABLE employees
DROP CONSTRAINT fk_employees_department;
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id)
ON DELETE RESTRICT;

-- 15. ON DELETE NO ACTION
ALTER TABLE employees
DROP CONSTRAINT fk_employees_department;
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id)
ON DELETE NO ACTION;

-- 16. ON DELETE SET DEFAULT
INSERT INTO departments(department_id,department_name)
VALUES(100,'Unassigned');
ALTER TABLE employees
ALTER COLUMN department_id SET DEFAULT 100;
ALTER TABLE employees
DROP CONSTRAINT fk_employees_department;
ALTER TABLE employees
ADD CONSTRAINT fk_employees_department
FOREIGN KEY(department_id)
REFERENCES departments(department_id)
ON DELETE SET DEFAULT;

-- 17. CHECK CONSTRAINT
ALTER TABLE employees
ADD COLUMN salary NUMERIC(10,2)
CONSTRAINT chk_employee_salary CHECK(salary>0);

-- 18. CHECK WITH BETWEEN
ALTER TABLE employees
ADD COLUMN age INT
CONSTRAINT chk_employee_age CHECK(age BETWEEN 18 AND 60);

-- 19. CHECK WITH IN
ALTER TABLE employees
ADD COLUMN employment_type VARCHAR(20)
CONSTRAINT chk_employment_type
CHECK(employment_type IN ('Permanent','Contract','Intern'));

-- 20. CHECK WITH MULTIPLE CONDITIONS
ALTER TABLE employees
ADD COLUMN experience INT
CONSTRAINT chk_employee_experience
CHECK(experience>=0 AND experience<=40);

-- 21. CHECK WITH MULTIPLE COLUMNS
ALTER TABLE employees
ADD COLUMN joining_date DATE,
ADD COLUMN relieving_date DATE;
ALTER TABLE employees
ADD CONSTRAINT chk_employee_dates
CHECK(relieving_date>joining_date);

-- 22. DROP CHECK CONSTRAINT
ALTER TABLE employees
DROP CONSTRAINT chk_employee_dates;

-- 23. SET DEFAULT
ALTER TABLE employees
ALTER COLUMN employment_type SET DEFAULT 'Permanent';

-- 24. UPDATE USING DEFAULT
UPDATE employees
SET employment_type=DEFAULT
WHERE employee_id=10;

-- 25. DROP DEFAULT
ALTER TABLE employees
ALTER COLUMN employment_type DROP DEFAULT;

-- 26. CREATE PROJECTS TABLE
CREATE TABLE projects(
    project_id INT PRIMARY KEY,
    project_name VARCHAR(100) NOT NULL,
    department_id INT NOT NULL REFERENCES departments(department_id)
);

-- 27. COMPOSITE PRIMARY KEY
CREATE TABLE employee_projects(
    employee_id INT REFERENCES employees(employee_id),
    project_id INT REFERENCES projects(project_id),
    CONSTRAINT pk_employee_projects PRIMARY KEY(employee_id,project_id)
);

-- 28. COMPOSITE UNIQUE CONSTRAINT
ALTER TABLE projects
ADD CONSTRAINT uq_department_project
UNIQUE(department_id,project_name);

-- 29. DROP COMPOSITE UNIQUE CONSTRAINT
ALTER TABLE projects
DROP CONSTRAINT uq_department_project;

-- 30. RETRIEVE NOT NULL INFORMATION
SELECT column_name,is_nullable
FROM information_schema.columns
WHERE table_schema='public'
AND table_name='employees'
ORDER BY ordinal_position;

-- 31. RETRIEVE UNIQUE CONSTRAINTS
SELECT constraint_name,constraint_type
FROM information_schema.table_constraints
WHERE table_schema='public'
AND table_name='employees'
AND constraint_type='UNIQUE';

-- 32. RETRIEVE ALL CONSTRAINTS
SELECT table_name,constraint_name,constraint_type
FROM information_schema.table_constraints
WHERE table_schema='public'
AND table_name IN ('employees','departments','projects','employee_projects')
ORDER BY table_name,constraint_type;