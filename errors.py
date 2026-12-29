#A KeyError occurs when we try to access a dictionary key that does not exist.
employee={"id":101,"name":"Rohith","age":25}
print(employee["id"])
print(employee["name"])
#print(employee["salary"])
print("Employee details retrieved successfully")

#An IndexError occurs when we try to access an index that is outside the available range
employees=["Rohith","Rahul","Priya"]
print(employees[0])
print(employees[1])
print(employees[2])
#print(employees[3])
print("Employee details retrieved successfully")

#A TypeError occurs when we perform an operation on an incompatible data type.
salary="50000"
bonus=5000
#total_salary=salary+bonus
print("Total Salary:",total_salary)

#A ValueError occurs when a function receives an argument of an acceptable data type, but its value is invalid for the operation.
age="Twenty Five"
#employee_age=int(age)
print("Employee Age:",employee_age)

#A ZeroDivisionError occurs when we attempt to divide a number by zero
total_salary=0
employee_count=0
average_salary=total_salary/employee_count
print("Average Salary:",average_salary)