rent = float(input("Enter room rent"))
food = float(input("enter a food  expenses:"))
electricity_units = float(input("Enter a electricity units"))
charge_per_units = float(input("Enter a charge per units"))
persons = int(input("Enter a number of persons "))
electricity_bill = electricity_units * charge_per_units
total_bill = rent + food + electricity_bill
per_person = total_bill / persons
print("Electricity Bill:", electricity_bill)
print("Total Bill:", total_bill)
print("Each Person Pays:", per_person)