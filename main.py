"""Provide CRUD and reporting endpoints for the employee management API."""

import logging
from typing import Annotated, NoReturn

from fastapi import Depends, FastAPI, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Department, Employee, EmployeeProject, Project
from schemas import (
    DepartmentCreate,
    DepartmentResponse,
    EmployeeCreate,
    EmployeeProjectCreate,
    EmployeeResponse,
    ProjectCreate,
    ProjectResponse,
)

DbSession = Annotated[Session, Depends(get_db)]

app = FastAPI(title="SQLAlchemy Practice")

Base.metadata.create_all(bind=engine)

logging.basicConfig(
    filename="app.log",
    encoding="utf-8",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def handle_integrity_error(integrity_error: IntegrityError) -> NoReturn:
    """Log a PostgreSQL constraint violation and raise the corresponding HTTP error."""
    sqlstate = getattr(integrity_error.orig, "pgcode", None) or getattr(
        integrity_error.orig, "sqlstate", None
    )
    diagnostics = getattr(integrity_error.orig, "diag", None)
    constraint_name = getattr(diagnostics, "constraint_name", None) or "unknown"

    if sqlstate == "23505":
        duplicate_messages = {
            "departments_department_name_key": "Department already exists",
            "employees_email_key": "Email already exists",
            "uq_department_project": "Project already exists in this department",
            "employee_projects_pkey": "Employee already assigned to this project",
        }
        status_code = 409
        error_message = duplicate_messages.get(constraint_name, "Duplicate record")
    elif sqlstate in ("23503", "23001"):
        status_code = 409
        error_message = "Referenced record is missing or still in use"
    elif sqlstate == "23502":
        status_code = 422
        error_message = "A required field cannot be null"
    elif sqlstate == "23514":
        status_code = 422
        error_message = "Check constraint failed"
        if constraint_name == "chk_employee_dates":
            error_message = "Relieving date must be after joining date"
    else:
        status_code = 500
        error_message = "Database integrity error"

    level = logging.ERROR if status_code == 500 else logging.WARNING
    logger.log(
        level,
        "IntegrityError | SQLSTATE=%s | constraint=%s | HTTP=%s",
        sqlstate,
        constraint_name,
        status_code,
    )
    raise HTTPException(
        status_code=status_code, detail=error_message
    ) from integrity_error


def handle_query_error(query_error: SQLAlchemyError, error_message: str) -> NoReturn:
    """Log the exception type and keep SQL statements and parameters out of the response."""
    logger.error("%s: %s", error_message, type(query_error).__name__)
    raise HTTPException(status_code=500, detail=error_message) from query_error


def get_record(db_session, orm_model, primary_key):
    """Find a row by primary key or raise HTTP 404."""
    try:
        row = db_session.get(orm_model, primary_key)
    except SQLAlchemyError as error:
        handle_query_error(error, f"Unable to retrieve {orm_model.__name__}")

    if row is None:
        logger.warning("%s not found", orm_model.__name__)
        raise HTTPException(status_code=404, detail=f"{orm_model.__name__} not found")
    return row


def create_records(db_session, orm_model, response_schema, request_data):
    """Insert one item or a batch atomically and preserve the input shape."""
    is_batch = isinstance(request_data, list)
    request_items = request_data if is_batch else [request_data]
    if not request_items:
        raise HTTPException(status_code=422, detail="Provide at least one record")
    records = []
    for request_item in request_items:
        field_values = request_item.model_dump(exclude_unset=True)
        records.append(orm_model(**field_values))

    try:
        db_session.add_all(records)
        db_session.flush()  # Fetch generated IDs before validating the response.
        responses = []
        for record in records:
            responses.append(response_schema.model_validate(record))
        db_session.commit()
    except IntegrityError as error:
        # get_db rolls back when the HTTPException propagates out of the endpoint.
        handle_integrity_error(error)

    logger.info("Created %d %s record(s)", len(records), orm_model.__name__)
    return responses if is_batch else responses[0]


def update_record(db_session, orm_model, response_schema, primary_key, update_data):
    """Validate and commit changes to one existing record."""
    row = get_record(db_session, orm_model, primary_key)
    for field_name, field_value in update_data.model_dump().items():
        setattr(row, field_name, field_value)
    try:
        db_session.flush()
        response = response_schema.model_validate(row)
        db_session.commit()
    except IntegrityError as error:
        handle_integrity_error(error)

    logger.info("Updated %s record", orm_model.__name__)
    return response


def delete_record(db_session, orm_model, primary_key):
    """Delete one record and return an empty HTTP 204 response."""
    row = get_record(db_session, orm_model, primary_key)
    try:
        db_session.delete(row)
        db_session.commit()
    except IntegrityError as error:
        handle_integrity_error(error)

    logger.info("Deleted %s record", orm_model.__name__)
    return Response(status_code=204)


# 1-5. Departments
@app.post(
    "/departments",
    response_model=DepartmentResponse | list[DepartmentResponse],
    status_code=201,
    tags=["Departments"],
)
def create_departments(
    department_data: DepartmentCreate | list[DepartmentCreate], db_session: DbSession
):
    """Create one department or a batch of departments in a single transaction."""
    return create_records(db_session, Department, DepartmentResponse, department_data)


@app.get("/departments", response_model=list[DepartmentResponse], tags=["Departments"])
def get_departments(db_session: DbSession):
    """List departments in ascending order of department ID."""
    try:
        stmt = select(Department).order_by(Department.department_id)
        departments = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve departments")
    logger.info("Retrieved %d departments", len(departments))
    return departments


@app.get(
    "/departments/{department_id}",
    response_model=DepartmentResponse,
    tags=["Departments"],
)
def get_department(department_id: int, db_session: DbSession):
    """Return one department or a 404 response if the ID is unknown."""
    department = get_record(db_session, Department, department_id)
    logger.info("Retrieved department")
    return department


@app.put(
    "/departments/{department_id}",
    response_model=DepartmentResponse,
    tags=["Departments"],
)
def update_department(
    department_id: int, department_data: DepartmentCreate, db_session: DbSession
):
    """Rename the department identified by the path parameter."""
    return update_record(
        db_session, Department, DepartmentResponse, department_id, department_data
    )


@app.delete("/departments/{department_id}", status_code=204, tags=["Departments"])
def delete_department(department_id: int, db_session: DbSession):
    """Delete a department unless a project still references it."""
    return delete_record(db_session, Department, department_id)


# 6-10. Employees
@app.post(
    "/employees",
    response_model=EmployeeResponse | list[EmployeeResponse],
    status_code=201,
    tags=["Employees"],
)
def create_employees(
    employee_data: EmployeeCreate | list[EmployeeCreate], db_session: DbSession
):
    """Create one employee or a batch and return the generated employee IDs."""
    return create_records(db_session, Employee, EmployeeResponse, employee_data)


@app.get("/employees", response_model=list[EmployeeResponse], tags=["Employees"])
def get_employees(db_session: DbSession):
    """List employees in ascending order of employee ID."""
    try:
        stmt = select(Employee).order_by(Employee.employee_id)
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve employees")
    logger.info("Retrieved %d employees", len(employees))
    return employees


@app.get(
    "/employees/{employee_id}", response_model=EmployeeResponse, tags=["Employees"]
)
def get_employee(employee_id: int, db_session: DbSession):
    """Return the employee with the requested ID or respond with 404."""
    employee = get_record(db_session, Employee, employee_id)
    logger.info("Retrieved employee")
    return employee


@app.put(
    "/employees/{employee_id}", response_model=EmployeeResponse, tags=["Employees"]
)
def update_employee(
    employee_id: int, employee_data: EmployeeCreate, db_session: DbSession
):
    """Replace the employee details and reject conflicting email addresses."""
    return update_record(
        db_session, Employee, EmployeeResponse, employee_id, employee_data
    )


@app.delete("/employees/{employee_id}", status_code=204, tags=["Employees"])
def delete_employee(employee_id: int, db_session: DbSession):
    """Delete an employee and their project assignments."""
    return delete_record(db_session, Employee, employee_id)


# 11-15. Projects
@app.post(
    "/projects",
    response_model=ProjectResponse | list[ProjectResponse],
    status_code=201,
    tags=["Projects"],
)
def create_projects(
    project_data: ProjectCreate | list[ProjectCreate], db_session: DbSession
):
    """Create one or more projects with names unique within each department."""
    return create_records(db_session, Project, ProjectResponse, project_data)


@app.get("/projects", response_model=list[ProjectResponse], tags=["Projects"])
def get_projects(db_session: DbSession):
    """List projects in ascending order of project ID."""
    try:
        stmt = select(Project).order_by(Project.project_id)
        projects = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve projects")
    logger.info("Retrieved %d projects", len(projects))
    return projects


@app.get("/projects/{project_id}", response_model=ProjectResponse, tags=["Projects"])
def get_project(project_id: int, db_session: DbSession):
    """Return a single project or respond with 404 if it does not exist."""
    project = get_record(db_session, Project, project_id)
    logger.info("Retrieved project")
    return project


@app.put("/projects/{project_id}", response_model=ProjectResponse, tags=["Projects"])
def update_project(project_id: int, project_data: ProjectCreate, db_session: DbSession):
    """Replace a project's name and department."""
    return update_record(db_session, Project, ProjectResponse, project_id, project_data)


@app.delete("/projects/{project_id}", status_code=204, tags=["Projects"])
def delete_project(project_id: int, db_session: DbSession):
    """Delete a project and its employee assignments."""
    return delete_record(db_session, Project, project_id)


# 16-18. Employee-project assignments
@app.post(
    "/employee-projects",
    response_model=EmployeeProjectCreate | list[EmployeeProjectCreate],
    status_code=201,
    tags=["Assignments"],
)
def assign_employees(
    assignment_data: EmployeeProjectCreate | list[EmployeeProjectCreate],
    db_session: DbSession,
):
    """Create one or more employee and project links, rejecting duplicate pairs."""
    return create_records(
        db_session, EmployeeProject, EmployeeProjectCreate, assignment_data
    )


@app.get(
    "/employee-projects",
    response_model=list[EmployeeProjectCreate],
    tags=["Assignments"],
)
def get_assignments(db_session: DbSession):
    """List assignments ordered by employee ID and then project ID."""
    try:
        stmt = select(EmployeeProject).order_by(
            EmployeeProject.employee_id, EmployeeProject.project_id
        )
        assignments = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve employee assignments")
    logger.info("Retrieved %d employee assignments", len(assignments))
    return assignments


@app.delete(
    "/employee-projects/{employee_id}/{project_id}",
    status_code=204,
    tags=["Assignments"],
)
def remove_assignment(employee_id: int, project_id: int, db_session: DbSession):
    """Remove a single assignment while keeping the employee and project."""
    return delete_record(db_session, EmployeeProject, (employee_id, project_id))


# 19-26. Basic subqueries
@app.get(
    "/reports/employees-by-department",
    response_model=list[EmployeeResponse],
    tags=["Reports"],
)
def employees_by_department(db_session: DbSession, department_name: str = "IT"):
    """Find employees by department name and return an empty list if none match."""
    try:
        department_id = (
            select(Department.department_id)
            .where(Department.department_name == department_name)
            .scalar_subquery()
        )
        stmt = (
            select(Employee)
            .where(Employee.department_id == department_id)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve employees by department")
    logger.info("Employees by department report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/above-average-salary",
    response_model=list[EmployeeResponse],
    tags=["Reports"],
)
def above_average_salary(db_session: DbSession):
    """List employees earning more than the company average."""
    try:
        average = select(func.avg(Employee.salary)).scalar_subquery()
        stmt = (
            select(Employee)
            .where(Employee.salary > average)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(
            error, "Unable to retrieve employees earning above the average salary"
        )
    logger.info("Above-average salary report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/highest-salary", response_model=list[EmployeeResponse], tags=["Reports"]
)
def highest_salary(db_session: DbSession):
    """Return every employee tied for the highest salary."""
    try:
        highest = select(func.max(Employee.salary)).scalar_subquery()
        stmt = (
            select(Employee)
            .where(Employee.salary == highest)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(
            error, "Unable to retrieve employees with the highest salary"
        )
    logger.info("Highest salary report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/lowest-salary", response_model=list[EmployeeResponse], tags=["Reports"]
)
def lowest_salary(db_session: DbSession):
    """Return every employee tied for the lowest salary."""
    try:
        lowest = select(func.min(Employee.salary)).scalar_subquery()
        stmt = (
            select(Employee)
            .where(Employee.salary == lowest)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve employees with the lowest salary")
    logger.info("Lowest salary report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/salary-comparison",
    response_model=list[EmployeeResponse],
    tags=["Reports"],
)
def salary_comparison(db_session: DbSession, email: str = "rohith@gmail.com"):
    """List employees earning more than the employee identified by email."""
    try:
        salary = (
            select(Employee.salary).where(Employee.email == email).scalar_subquery()
        )
        stmt = (
            select(Employee)
            .where(Employee.salary > salary)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve the salary comparison report")
    logger.info("Salary comparison report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/same-department", response_model=list[EmployeeResponse], tags=["Reports"]
)
def same_department(db_session: DbSession, email: str = "rohith@gmail.com"):
    """Find colleagues in the same department, excluding the employee identified by email."""
    try:
        department_id = (
            select(Employee.department_id)
            .where(Employee.email == email)
            .scalar_subquery()
        )
        stmt = (
            select(Employee)
            .where(Employee.department_id == department_id, Employee.email != email)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(error, "Unable to retrieve employees in the same department")
    logger.info("Same department report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/above-average-age",
    response_model=list[EmployeeResponse],
    tags=["Reports"],
)
def above_average_age(db_session: DbSession):
    """List employees older than the average age across all departments."""
    try:
        average = select(func.avg(Employee.age)).scalar_subquery()
        stmt = (
            select(Employee)
            .where(Employee.age > average)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(
            error, "Unable to retrieve employees older than the average age"
        )
    logger.info("Above-average age report | employees=%d", len(employees))
    return employees


@app.get(
    "/reports/second-highest-salary",
    response_model=list[EmployeeResponse],
    tags=["Reports"],
)
def second_highest_salary(db_session: DbSession):
    """Return all employees earning the second-highest distinct salary."""
    try:
        second = (
            select(Employee.salary)
            .distinct()
            .order_by(Employee.salary.desc())
            .offset(1)
            .limit(1)
            .scalar_subquery()
        )
        stmt = (
            select(Employee)
            .where(Employee.salary == second)
            .order_by(Employee.employee_id)
        )
        employees = db_session.scalars(stmt).all()
    except SQLAlchemyError as error:
        handle_query_error(
            error, "Unable to retrieve employees with the second-highest salary"
        )
    logger.info("Second-highest salary report | employees=%d", len(employees))
    return employees
