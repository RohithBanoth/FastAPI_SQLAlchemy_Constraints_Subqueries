"""Validate employee API requests and serialize ORM records for JSON responses."""

from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_serializer

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]
PositiveID = Annotated[int, Field(gt=0)]


class Schema(BaseModel):
    """Read attributes from ORM rows and reject unexpected request fields."""

    model_config = ConfigDict(from_attributes=True, extra="forbid")


class DepartmentCreate(Schema):
    """Validate the name supplied when creating or renaming a department."""

    department_name: Name


class DepartmentResponse(DepartmentCreate):
    """Include the generated department ID with the department name."""

    department_id: int


class EmployeeCreate(Schema):
    """Validate contact information, salary, age and employment details."""

    employee_name: Name
    email: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True, max_length=100, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        ),
    ]
    phone_number: str | None = Field(default=None, max_length=15)
    department_id: PositiveID | None = None
    salary: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    age: int = Field(ge=18, le=60)
    employment_type: Literal["Permanent", "Contract", "Intern"] = "Permanent"
    experience: int = Field(default=0, ge=0, le=40)
    joining_date: date | None = None
    relieving_date: date | None = None


class EmployeeResponse(EmployeeCreate):
    """Include the employee ID and serialize salary to two decimal places."""

    employee_id: int

    @field_serializer("salary", when_used="json")
    def format_salary(self, salary: Decimal) -> str:
        """Preserve two decimal places when rendering a salary as JSON text."""
        return f"{salary:.2f}"


class ProjectCreate(Schema):
    """Validate a project name and its required department ID."""

    project_name: Name
    department_id: PositiveID


class ProjectResponse(ProjectCreate):
    """Return the project ID together with its name and department."""

    project_id: int


class EmployeeProjectCreate(Schema):
    """Identify a project assignment by its employee and project IDs."""

    employee_id: PositiveID
    project_id: PositiveID