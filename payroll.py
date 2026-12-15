import csv
from collections import defaultdict
# Read data input and store:
# Employee ID, name, department, type, salary/hourly rate, tax credit, monthly cut-off point and pension %
def get_employees_from_data(master_data, monthly_pay_inputs):
    master_data_dict = csv.DictReader(master_data)
    monthly_pay_dict = csv.DictReader(monthly_pay_inputs)

    pay_period = None
    employees = defaultdict(dict)

    for row in master_data_dict:
        for key in row.keys():
            employees[row["Employee_ID"]][key.lower()] = row[key]

    for row in monthly_pay_dict:
        if not pay_period:
            pay_period = row["Pay_Period"]
        for key in ["Overtime_Hours_1_5x", "Regular_Hours", "Overtime_Hours_2_0x", "Bonus_Amount"]:
            employees[row["Employee_ID"]][key.lower()] = row[key]
    return (employees, pay_period)


master_data = open("employee_master_data.csv")
monthly_pay_inputs = open("monthly_pay_inputs.csv")
employees, pay_period = get_employees_from_data(master_data, monthly_pay_inputs)

numeric_fields = [
    "annual_salary",
    "hourly_rate",
    "overtime_hours_1_5x",
    "regular_hours",
    "overtime_hours_2_0x",
    "bonus_amount"
]

def validate_data(employees):
    for employee in employees:
        employee_dict = employees[employee]
        for field in numeric_fields:
            try:
                float(employee_dict[field])
            except Exception:
                raise TypeError(f"Field {field} may only contain numeric values, found {employee_dict[field]}")
        total_hours = (float(employee_dict["regular_hours"]) + float(employee_dict["overtime_hours_1_5x"]) + float(employee_dict["overtime_hours_2_0x"]))
        if total_hours > 300:
            raise Exception(f"{employee_dict["full_name"]} exceeds 300 hours this period")
        if total_hours > 208:
            print(f"Warning: {employee_dict["full_name"]} exceeds 208 hours this period")
        
        if int(employee_dict["bonus_amount"]) > 2500:
            print(f"Warning: {employee_dict["full_name"]} exceeds 2500 bonus this period")

validate_data(employees)

# With data
def calculate_gross_pay(employee):
    salaried = employee["employment_type"] == "Salaried"
    gross = 0
    if salaried:
        gross += (float(employee["annual_salary"]) / 12)
    else:
        rate = float(employee["hourly_rate"])
        gross += rate * float(employee["regular_hours"])
        gross += (rate * 1.5) * float(employee["overtime_hours_1_5x"])
        gross += (rate * 2) * float(employee["overtime_hours_2_0x"])

    gross += float(employee["bonus_amount"]) 
    employee["gross_pay"] = round(gross,2)

def calculate_pension_contribution(employee):
    salary = employee["gross_pay"] - float(employee["bonus_amount"])
    employee["pension_deduction"] = salary * float(employee["pension_rate"])

def calculate_PRSI(employee):
    if employee["gross_pay"] > 1525.33:
        employee["PRSI"] = round(employee["gross_pay"] * 0.0435, 2)
    else:
        employee["PRSI"] = 0

    if employee["gross_pay"] > 2392:
        employee["employer_PRSI"] = round(employee["gross_pay"] * 0.114, 2)
    else:
        employee["employer_PRSI"] = round(employee["gross_pay"] * 0.0915)


def calculate_USC(employee):
    exempt = 1083.33
    band1 = (0.01, 1001.00, 0.005)
    band2 = (1001.01, 2391.67, 0.02)
    band3 = (2391.68, 5837.00, 0.03)
    band4 = (5837.01, float("inf"), 0.08)
    USC = 0
    if employee["gross_pay"] <= exempt:
        employee["USC"] = USC
        return
    
    for band in [band1,band2,band3,band4]:
        if employee["gross_pay"] > band[0]:
            if employee["gross_pay"] < band[1]:
                difference = employee["gross_pay"] - band[0]
                USC += difference * band[2]
                break
            else:
                USC += (band[1] - band[0]) * band[2]
    
    employee["USC"] = round(USC, 2)


def calculate_PAYE(employee):
    PAYE = 0
    cutoff = float(employee["monthly_cut_off_point"])
    if employee["gross_pay"] > cutoff: # should be charged more
        over_bracket = employee["gross_pay"] - cutoff
        PAYE += (over_bracket * 0.4)
        PAYE += (cutoff * 0.2)
    else:
        PAYE = employee["gross_pay"] * 0.2
    PAYE = max(0, PAYE-float(employee["monthly_tax_credit"]))
    employee["PAYE"] = round(PAYE, 2)
    
def calculate_net_pay(employee):
    employee["net_pay"] = round(employee["gross_pay"] - employee["pension_deduction"] - employee["USC"] - employee["PRSI"] - employee["PAYE"], 2)



for employee in employees.keys():
    calculate_gross_pay(employees[employee])
    calculate_pension_contribution(employees[employee])
    calculate_PAYE(employees[employee])
    calculate_USC(employees[employee])
    calculate_PRSI(employees[employee])
    calculate_net_pay(employees[employee])
from pprint import pprint
pprint(employees)

# Generate payslips per-employee including:
# Basic pay
# 1.5x OT
# 2x OT

# Generate summary exportable to PDF or CSV
# To be explored

