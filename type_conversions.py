#String to Integer
a="100"
print(a)
print(type(a))

b=int(a)
print(b)
print(type(b))

#int to float
product_price=1500
print("Original Price:",product_price)
print(type(product_price))
product_price=float(product_price)
print("Converted Price:",product_price)
print(type(product_price))

#foat to int
delivery_time=25.8
print("Calculated delivery time:",delivery_time)
delivery_time=int(delivery_time)
print("Delivery time:",delivery_time,"minutes")

#int to string
order_id=1001
order_number="ORD-"+str(order_id)
print("Your Order ID:",order_number)

#string to float
distance="12.5"
price_per_km=15
total_fare=float(distance)*price_per_km
print("Total Fare:",total_fare)

#int to bool
stock_quantity=10
is_available=bool(stock_quantity)
print("Product Available:",is_available)

#bool to int
monday=True
tuesday=False
wednesday=True
total_present=int(monday)+int(tuesday)+int(wednesday)
print("Total Days Present:",total_present)

#string to bool
username="Rohith"
is_provided=bool(username)
print("Username Provided:",is_provided)

#list to set
customer_ids=[101,102,101,103,102,104,101]
unique_customers=set(customer_ids)
print("Unique Customers:",unique_customers)
print("Total Orders:",len(customer_ids))
print("Total Unique Customers:",len(unique_customers))

#set to list
categories={"Electronics","Clothing","Furniture","Mobiles"}
product_categories=list(categories)
print("Product Categories:",product_categories)
print(type(product_categories))

#tuple to list
cart=("Laptop","Mouse","Keyboard")
cart=list(cart)
cart.append("Headphones")
print("Updated Cart:",cart)

#list to tuple
cart=["Laptop","Mouse","Keyboard"]
confirmed_order=tuple(cart)
print("Confirmed Order:",confirmed_order)
print(type(confirmed_order))

#string to list
otp="482615"
otp_digits=list(otp)
print("OTP Digits:",otp_digits)
print(type(otp_digits))

#list to string\
otp_digits=["4","8","2","6","1","5"]
otp="".join(otp_digits)
print("Entered OTP:",otp)
print(type(otp))

#list to dict
products=[("Laptop",50000),("Mouse",500),("Keyboard",1500)]
product_prices=dict(products)
print("Product Prices:",product_prices)
print("Mouse Price:",product_prices["Mouse"])

#dict to list
products={"Laptop":50000,"Mouse":500,"Keyboard":1500}
product_names=list(products)
print("Available Products:",product_names)

#tuple to set
login_locations=("Hyderabad","Chennai","Hyderabad","Mumbai","Chennai")
unique_locations=set(login_locations)
print("Unique Login Locations:",unique_locations)
print("Total Unique Locations:",len(unique_locations))

#string to set
username="rohith"
unique_characters=set(username)
print("Unique Characters:",unique_characters)
print("Total Characters:",len(username))
print("Total Unique Characters:",len(unique_characters))

#dict tp set
user_data={"name":"Rohith","email":"rohith@gmail.com"}
required_fields={"name","email","password"}
received_fields=set(user_data)
missing_fields=required_fields-received_fields
print("Received Fields:",received_fields)
print("Missing Fields:",missing_fields)

#dict to JSON string
#The process of converting a Python object into a JSON string is called Serialization.
import json
user_data={"id":101,"name":"Rohith","is_active":True}
json_data=json.dumps(user_data)
print(json_data)
print(type(json_data))

#JSON string to dict
#Deserialization
import json
json_data='{"id":101,"name":"Rohith","is_active":true}'
user_data=json.loads(json_data)
print(user_data)
print(type(user_data))
print("Username:",user_data["name"])
print("Active Status:",user_data["is_active"])

#string to datatime
from datetime import datetime
login_time="2026-12-29 10:30:00"
converted_time=datetime.strptime(login_time,"%Y-%m-%d %H:%M:%S")
print(converted_time)
print(type(converted_time))

#string to bytes
message="Hello Rohith"
encoded_message=message.encode("utf-8")
decoded_message=encoded_message.decode("utf-8")
print("Original Message:",message)
print("Encoded Message:",encoded_message)
print("Decoded Message:",decoded_message)