
# 1. KeyError - Missing salary in an employee dictionary
employee={"id":101,"name":"Rohith","age":25}
try:
    print(employee["id"])
    print(employee["name"])
    print(employee["salary"])
except KeyError as e:
    print(f"Missing employee field: {e}")
else:
    print("Employee details retrieved successfully")
finally:
    print("Employee retrieval operation completed")
print("Program execution completed")

# 2. IndexError - Requesting the fourth employee from a list of three
employees=["Rohith","Rahul","Priya"]
try:
    print(employees[0])
    print(employees[1])
    print(employees[2])
    print(employees[3])
except IndexError as e:
    print(f"Unable to retrieve employee: {e}")
else:
    print("Employee details retrieved successfully")
finally:
    print("Employee retrieval operation completed")
print("Program execution completed")

# 3. TypeError - Adding an integer bonus to a salary stored as text
salary="50000"
bonus=5000
try:
    total_salary=salary+bonus
except TypeError as e:
    print(f"Unable to calculate salary: {e}")
else:
    print("Salary calculated successfully")
    print("Total Salary:",total_salary)
finally:
    print("Salary calculation operation completed")
print("Program execution completed")

# 4. ValueError - Converting an invalid age to an integer
age="Twenty Five"
try:
    employee_age=int(age)
except ValueError as e:
    print(f"Invalid employee age: {e}")
else:
    print("Age converted successfully")
    print("Employee Age:",employee_age)
finally:
    print("Age conversion operation completed")
print("Program execution completed")

# 5. ZeroDivisionError - Calculating an average for an empty department
total_salary=0
employee_count=0
try:
    average_salary=total_salary/employee_count
except ZeroDivisionError as e:
    print(f"Unable to calculate average salary: {e}")
else:
    print("Average salary calculated successfully")
    print("Average Salary:",average_salary)
finally:
    print("Average salary calculation completed")
print("Program execution completed")

# 6. AttributeError - Reading a name when a lookup returns None
employee=None
try:
    employee_name=employee.name
except AttributeError as e:
    print(f"Unable to read employee name: {e}")
else:
    print("Employee Name:",employee_name)
finally:
    print("Employee lookup completed")
print("Program execution completed")

# 7. NameError - Using a bonus variable before defining it
annual_salary=600000
try:
    annual_pay=annual_salary+annual_bonus
except NameError as e:
    print(f"Unable to calculate annual pay: {e}")
else:
    print("Total Annual Pay:",annual_pay)
finally:
    print("Annual pay calculation completed")
print("Program execution completed")

# 8. FileNotFoundError - Opening a missing employee report
filename="employee_report_demo.csv"
try:
    with open(filename,"r",encoding="utf-8") as file:
        header=file.readline().strip()
except FileNotFoundError as e:
    print(f"Unable to open employee report: {e}")
else:
    print("Report Header:",header)
finally:
    print("Employee report lookup completed")
print("Program execution completed")

# 9. ModuleNotFoundError - Misspelling a package name
try:
    import sqlalchemi
except ModuleNotFoundError as e:
    print(f"Unable to import package: {e}")
else:
    print("Package imported successfully")
finally:
    print("Package import check completed")
print("Program execution completed")

# 10. JSONDecodeError - Missing comma between JSON fields
import json
employee_data='{"name":"Rohith" "age":25}'
try:
    employee=json.loads(employee_data)
except json.JSONDecodeError as e:
    print(f"Invalid employee JSON: {e}")
else:
    print("Employee data:",employee)
finally:
    print("JSON conversion completed")
print("Program execution completed")

# 11. ValidationError - Passing an invalid age to a Pydantic model
from pydantic import BaseModel,ValidationError

class Employee(BaseModel):
    name:str
    age:int
    salary:float

try:
    employee=Employee(name="Rohith",age="Twenty Five",salary=50000)
except ValidationError as e:
    print(f"Invalid employee details: {e}")
else:
    print("Employee validated successfully:",employee)
finally:
    print("Employee validation completed")
print("Program execution completed")

# 12. IntegrityError - Inserting a duplicate department name
from sqlalchemy import create_engine,text
from sqlalchemy.exc import IntegrityError
engine=create_engine("sqlite:///:memory:")
try:
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE departments(name TEXT UNIQUE NOT NULL)"))
        connection.execute(text("INSERT INTO departments(name) VALUES('IT')"))
        connection.execute(text("INSERT INTO departments(name) VALUES('IT')"))
except IntegrityError as e:
    print(f"Unable to save department: {e.orig}")
else:
    print("Departments saved successfully")
finally:
    engine.dispose()
    print("Department database closed")
print("Program execution completed")

#Handling multiple exceptions in a single except block
data={"total_salary":"150000","employee_count":"Three"}
try:
    total_salary=int(data["total_salary"])
    employee_count=int(data["employee_count"])
    average_salary=total_salary/employee_count
except (KeyError,ValueError,TypeError,ZeroDivisionError) as e:
    print(f"Exception Type: {type(e).__name__}")
    print(f"Unable to calculate average salary: {e}")
else:
    print("Average salary calculated successfully")
    print("Average Salary:",average_salary)
finally:
    print("Salary calculation operation completed")
print("Program execution completed")

try:
    print(10/0)
except Exception as e:
    print(f"{type(e).__name__}: {e}")

#Multiple Custom Exceptions - Employee Registration
class InvalidAgeError(Exception):
    pass

class InvalidSalaryError(Exception):
    pass

class DuplicateEmailError(Exception):
    pass

existing_emails=["rohith@gmail.com","rahul@gmail.com"]
age=15
salary=-5000
email="rohith@gmail.com"
try:
    if age<18:
        raise InvalidAgeError("Employee age must be at least 18")
    if salary<=0:
        raise InvalidSalaryError("Salary must be greater than zero")
    if email in existing_emails:
        raise DuplicateEmailError("Email already registered")
    existing_emails.append(email)
except InvalidAgeError as e:
    print(f"Invalid Age: {e}")
except InvalidSalaryError as e:
    print(f"Invalid Salary: {e}")
except DuplicateEmailError as e:
    print(f"Duplicate Email: {e}")
else:
    print("Employee registered successfully")
finally:
    print("Employee registration operation completed")
print("Program execution completed")