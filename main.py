from fastapi import FastAPI,Depends,HTTPException,Response
from sqlalchemy import func,select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from database import Base,engine,get_db
from models import Department,Employee,Project,EmployeeProject
from schemas import (
    DepartmentCreate,DepartmentResponse,EmployeeCreate,EmployeeResponse,
    ProjectCreate,ProjectResponse,EmployeeProjectCreate
)

app=FastAPI(title="SQLAlchemy Practice")
Base.metadata.create_all(bind=engine)
# Shared database operations
def handle_integrity_error(e:IntegrityError):
    code=e.orig.pgcode
    constraint=e.orig.diag.constraint_name
    if code=="23505":
        messages={
            "departments_department_name_key":"Department already exists",
            "employees_email_key":"Email already exists",
            "uq_department_project":"Project already exists in this department",
            "employee_projects_pkey":"Employee already assigned to this project"
        }
        raise HTTPException(409,messages.get(constraint,"Duplicate record")) from e
    if code in ("23503","23001"):
        raise HTTPException(409,"Referenced record is missing or still in use") from e
    if code=="23502":
        raise HTTPException(422,"A required field cannot be null") from e
    if code=="23514":
        if constraint=="chk_employee_dates":
            detail="Relieving date must be after joining date"
        else:
            detail="Check constraint failed"
        raise HTTPException(422,detail) from e
    raise HTTPException(500,"Database integrity error") from e

def get_record(db,model,key):
    row=db.get(model,key)
    if row is None:
        raise HTTPException(404,f"{model.__name__} not found")
    return row

def create_records(db,model,schema,data):
    bulk=isinstance(data,list)
    if bulk:
        items=data
    else:
        items=[data]
    if not items:
        raise HTTPException(422,"Provide at least one record")
    rows=[]
    for item in items:
        # Convert only the fields supplied by the user into a dictionary.
        item_data=item.model_dump(exclude_unset=True)
        # ** passes the dictionary entries as keyword arguments.
        row=model(**item_data)
        rows.append(row)
    try:
        db.add_all(rows)
        db.flush()  # Run the INSERTs and get generated IDs before committing.
        result=[]
        for row in rows:
            response=schema.model_validate(row)
            result.append(response)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        handle_integrity_error(e)
    except Exception:
        db.rollback()
        raise
    if bulk:
        return result
    else:
        return result[0]

def update_record(db,model,key,data):
    row=get_record(db,model,key)
    try:
        for field,value in data.model_dump().items():
            setattr(row,field,value)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        handle_integrity_error(e)
    except Exception:
        db.rollback()
        raise
    db.refresh(row)
    return row

def delete_record(db,model,key):
    row=get_record(db,model,key)
    try:
        db.delete(row)
        db.commit()
    except IntegrityError as e:
        db.rollback()
        handle_integrity_error(e)
    except Exception:
        db.rollback()
        raise
    return Response(status_code=204)

# 1-5. Departments
@app.post("/departments",response_model=DepartmentResponse|list[DepartmentResponse],status_code=201,tags=["Departments"])  # Group these routes in Swagger UI.
def create_departments(data:DepartmentCreate|list[DepartmentCreate],db:Session=Depends(get_db)):
    return create_records(db,Department,DepartmentResponse,data)

@app.get("/departments",response_model=list[DepartmentResponse],tags=["Departments"])
def get_departments(db:Session=Depends(get_db)):
    return db.scalars(select(Department).order_by(Department.department_id)).all()

@app.get("/departments/{department_id}",response_model=DepartmentResponse,tags=["Departments"])
def get_department(department_id:int,db:Session=Depends(get_db)):
    return get_record(db,Department,department_id)

@app.put("/departments/{department_id}",response_model=DepartmentResponse,tags=["Departments"])
def update_department(department_id:int,data:DepartmentCreate,db:Session=Depends(get_db)):
    return update_record(db,Department,department_id,data)

@app.delete("/departments/{department_id}",status_code=204,tags=["Departments"])
def delete_department(department_id:int,db:Session=Depends(get_db)):
    return delete_record(db,Department,department_id)

# 6-10. Employees
@app.post("/employees",response_model=EmployeeResponse|list[EmployeeResponse],status_code=201,tags=["Employees"])
def create_employees(data:EmployeeCreate|list[EmployeeCreate],db:Session=Depends(get_db)):
    return create_records(db,Employee,EmployeeResponse,data)

@app.get("/employees",response_model=list[EmployeeResponse],tags=["Employees"])
def get_employees(db:Session=Depends(get_db)):
    return db.scalars(select(Employee).order_by(Employee.employee_id)).all()

@app.get("/employees/{employee_id}",response_model=EmployeeResponse,tags=["Employees"])
def get_employee(employee_id:int,db:Session=Depends(get_db)):
    return get_record(db,Employee,employee_id)

@app.put("/employees/{employee_id}",response_model=EmployeeResponse,tags=["Employees"])
def update_employee(employee_id:int,data:EmployeeCreate,db:Session=Depends(get_db)):
    return update_record(db,Employee,employee_id,data)

@app.delete("/employees/{employee_id}",status_code=204,tags=["Employees"])
def delete_employee(employee_id:int,db:Session=Depends(get_db)):
    return delete_record(db,Employee,employee_id)

# 11-15. Projects
@app.post("/projects",response_model=ProjectResponse|list[ProjectResponse],status_code=201,tags=["Projects"])
def create_projects(data:ProjectCreate|list[ProjectCreate],db:Session=Depends(get_db)):
    return create_records(db,Project,ProjectResponse,data)

@app.get("/projects",response_model=list[ProjectResponse],tags=["Projects"])
def get_projects(db:Session=Depends(get_db)):
    return db.scalars(select(Project).order_by(Project.project_id)).all()

@app.get("/projects/{project_id}",response_model=ProjectResponse,tags=["Projects"])
def get_project(project_id:int,db:Session=Depends(get_db)):
    return get_record(db,Project,project_id)

@app.put("/projects/{project_id}",response_model=ProjectResponse,tags=["Projects"])
def update_project(project_id:int,data:ProjectCreate,db:Session=Depends(get_db)):
    return update_record(db,Project,project_id,data)

@app.delete("/projects/{project_id}",status_code=204,tags=["Projects"])
def delete_project(project_id:int,db:Session=Depends(get_db)):
    return delete_record(db,Project,project_id)

# 16-18. Employee-project assignments
@app.post("/employee-projects",response_model=EmployeeProjectCreate|list[EmployeeProjectCreate],status_code=201,tags=["Assignments"])
def assign_employees(data:EmployeeProjectCreate|list[EmployeeProjectCreate],db:Session=Depends(get_db)):
    return create_records(db,EmployeeProject,EmployeeProjectCreate,data)

@app.get("/employee-projects",response_model=list[EmployeeProjectCreate],tags=["Assignments"])
def get_assignments(db:Session=Depends(get_db)):
    stmt=select(EmployeeProject).order_by(EmployeeProject.employee_id,EmployeeProject.project_id)
    return db.scalars(stmt).all()

@app.delete("/employee-projects/{employee_id}/{project_id}",status_code=204,tags=["Assignments"])
def remove_assignment(employee_id:int,project_id:int,db:Session=Depends(get_db)):
    return delete_record(db,EmployeeProject,(employee_id,project_id))

# 19-26. Basic subqueries
@app.get("/reports/employees-by-department",response_model=list[EmployeeResponse],tags=["Reports"])
def employees_by_department(department_name:str="IT",db:Session=Depends(get_db)):
    department_id=select(Department.department_id).where(Department.department_name==department_name).scalar_subquery()
    stmt=select(Employee).where(Employee.department_id==department_id).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/above-average-salary",response_model=list[EmployeeResponse],tags=["Reports"])
def above_average_salary(db:Session=Depends(get_db)):
    average=select(func.avg(Employee.salary)).scalar_subquery()
    stmt=select(Employee).where(Employee.salary>average).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/highest-salary",response_model=list[EmployeeResponse],tags=["Reports"])
def highest_salary(db:Session=Depends(get_db)):
    highest=select(func.max(Employee.salary)).scalar_subquery()
    stmt=select(Employee).where(Employee.salary==highest).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/lowest-salary",response_model=list[EmployeeResponse],tags=["Reports"])
def lowest_salary(db:Session=Depends(get_db)):
    lowest=select(func.min(Employee.salary)).scalar_subquery()
    stmt=select(Employee).where(Employee.salary==lowest).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/salary-comparison",response_model=list[EmployeeResponse],tags=["Reports"])
def salary_comparison(email:str="rohith@gmail.com",db:Session=Depends(get_db)):
    salary=select(Employee.salary).where(Employee.email==email).scalar_subquery()
    stmt=select(Employee).where(Employee.salary>salary).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/same-department",response_model=list[EmployeeResponse],tags=["Reports"])
def same_department(email:str="rohith@gmail.com",db:Session=Depends(get_db)):
    department_id=select(Employee.department_id).where(Employee.email==email).scalar_subquery()
    stmt=select(Employee).where(Employee.department_id==department_id,Employee.email!=email).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/above-average-age",response_model=list[EmployeeResponse],tags=["Reports"])
def above_average_age(db:Session=Depends(get_db)):
    average=select(func.avg(Employee.age)).scalar_subquery()
    stmt=select(Employee).where(Employee.age>average).order_by(Employee.employee_id)
    return db.scalars(stmt).all()

@app.get("/reports/second-highest-salary",response_model=list[EmployeeResponse],tags=["Reports"])
def second_highest_salary(db:Session=Depends(get_db)):
    second=select(Employee.salary).distinct().order_by(Employee.salary.desc()).offset(1).limit(1).scalar_subquery()
    stmt=select(Employee).where(Employee.salary==second).order_by(Employee.employee_id)
    return db.scalars(stmt).all()
