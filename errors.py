#A KeyError occurs when we try to access a dictionary key that does not exist.
employee={"id":101,"name":"Rohith","age":25}
print(employee["id"])
print(employee["name"])
print(employee["salary"])
print("Employee details retrieved successfully")

#An IndexError occurs when we try to access an index that is outside the available range
employees=["Rohith","Rahul","Priya"]
print(employees[0])
print(employees[1])
print(employees[2])
print(employees[3])
print("Employee details retrieved successfully")

#A TypeError occurs when we perform an operation on an incompatible data type.
salary="50000"
bonus=5000
total_salary=salary+bonus
print("Total Salary:",total_salary)

#A ValueError occurs when a function receives an argument of an acceptable data type, but its value is invalid for the operation.
age="Twenty Five"
employee_age=int(age)
print("Employee Age:",employee_age)

#A ZeroDivisionError occurs when we attempt to divide a number by zero
total_salary=0
employee_count=0
average_salary=total_salary/employee_count
print("Average Salary:",average_salary)

#An AttributeError occurs when we try to access an attribute or method that an object does not have
employee=None
print(employee.name)

#A NameError occurs when Python cannot find a variable, function or class name in the accessible scope.
salary=50000
total_salary=salary+bonus
print("Total Salary:",total_salary)

#A FileNotFoundError occurs when Python tries to access a file or directory that does not exist at the specified path.
with open("employees.csv","r") as file:
    data=file.read()
    print(data)
print("File read successfully")

#A ModuleNotFoundError occurs when Python tries to import a module or package that it cannot find.
import sqlalchemi
print("Package imported successfully")

#A JSONDecodeError occurs when Python tries to convert invalid JSON data into a Python object using json.loads().
import json
employee_data='{"name":"Rohith" "age":25}'
employee=json.loads(employee_data)
print(employee)

#A ValidationError occurs when the input data fails to satisfy the validation rules defined in a Pydantic model.
from pydantic import BaseModel

class Employee(BaseModel):
    name:str
    age:int
    salary:float

employee=Employee(name="Rohith",age="Twenty Five",salary=50000)
print(employee)

#An IntegrityError occurs when a database operation violates an integrity constraint defined in a database table.
from sqlalchemy import create_engine,text

engine=create_engine("sqlite:///:memory:")

with engine.begin() as connection:
    connection.execute(text("""
        CREATE TABLE departments(
            department_id INTEGER PRIMARY KEY,
            department_name VARCHAR(50) UNIQUE NOT NULL
        )
    """))
    connection.execute(text("INSERT INTO departments VALUES(1,'IT')"))
    connection.execute(text("INSERT INTO departments VALUES(2,'IT')"))
    print("Departments created successfully")
    