"""Map employees, departments, projects and their assignments to PostgreSQL tables."""

from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Department(Base):
    """Store a department with a unique name."""

    __tablename__ = "departments"
    department_id: Mapped[int] = mapped_column(primary_key=True)
    department_name: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True
    )


class Employee(Base):
    """Store employment details and retain the employee if their department is deleted."""

    __tablename__ = "employees"
    employee_id: Mapped[int] = mapped_column(primary_key=True)
    employee_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    phone_number: Mapped[str | None] = mapped_column(String(15))
    department_id: Mapped[int | None] = mapped_column(
        ForeignKey("departments.department_id", ondelete="SET NULL")
    )
    salary: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    age: Mapped[int] = mapped_column(nullable=False)
    employment_type: Mapped[str] = mapped_column(String(20), server_default="Permanent")
    experience: Mapped[int] = mapped_column(server_default="0")
    joining_date: Mapped[date | None]
    relieving_date: Mapped[date | None]
    __table_args__ = (
        CheckConstraint("salary>0", name="chk_employee_salary"),
        CheckConstraint("age BETWEEN 18 AND 60", name="chk_employee_age"),
        CheckConstraint("experience BETWEEN 0 AND 40", name="chk_employee_experience"),
        CheckConstraint(
            "employment_type IN ('Permanent','Contract','Intern')",
            name="chk_employment_type",
        ),
        CheckConstraint("relieving_date>joining_date", name="chk_employee_dates"),
    )


class Project(Base):
    """Keep project names unique within a department and prevent orphaned projects."""

    __tablename__ = "projects"
    project_id: Mapped[int] = mapped_column(primary_key=True)
    project_name: Mapped[str] = mapped_column(String(100), nullable=False)
    department_id: Mapped[int] = mapped_column(
        ForeignKey("departments.department_id", ondelete="RESTRICT")
    )
    __table_args__ = (
        UniqueConstraint("department_id", "project_name", name="uq_department_project"),
    )


class EmployeeProject(Base):
    """Link an employee to a project once using a composite primary key."""

    __tablename__ = "employee_projects"
    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employees.employee_id", ondelete="CASCADE"), primary_key=True
    )
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.project_id", ondelete="CASCADE"), primary_key=True
    )