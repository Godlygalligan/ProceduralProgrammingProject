"""
AUTHOR: Jp Galligan
DATE: 2026-12-15
This program implements an application to take in employee data and create payslips and summaries
"""
import csv
import datetime as dt
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent


def round_eur(val):
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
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

INPUT_DIR = BASE_DIR / "input"
master_data = open(INPUT_DIR / "employee_master_data.csv")
monthly_pay_inputs = open(INPUT_DIR / "monthly_pay_inputs.csv")
employees, pay_period = get_employees_from_data(master_data, monthly_pay_inputs)

numeric_fields = [
    "annual_salary",
    "hourly_rate",
    "overtime_hours_1_5x",
    "regular_hours",
    "overtime_hours_2_0x",
    "bonus_amount",
    "monthly_tax_credit", 
    "monthly_cut_off_point", 
    "pension_rate"
]

def validate_data(employees):
    for employee in employees:
        validation_flag = []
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
            validation_flag.append(f"Warning: {employee_dict["full_name"]} exceeds 208 hours this period")
        
        if float(employee_dict["bonus_amount"]) > 2500:
            validation_flag.append(f"Warning: {employee_dict["full_name"]} exceeds 2500 bonus this period")
        employee_dict["validation_flag"] = ",".join(validation_flag) if validation_flag else "OK"

validate_data(employees)

# With data
def calculate_gross_pay(employee):
    salaried = employee["employment_type"] == "Salaried"
    gross = 0
    if salaried:
        gross += (float(employee["annual_salary"]) / 12)
        employee["basic_pay"] = gross
    else:
        rate = float(employee["hourly_rate"])
        basic_pay = rate * float(employee["regular_hours"])
        overtime_pay_1_5x = (rate * 1.5) * float(employee["overtime_hours_1_5x"])
        overtime_pay_2_0x = (rate * 2) * float(employee["overtime_hours_2_0x"])
        gross = gross + basic_pay + overtime_pay_1_5x + overtime_pay_2_0x

        employee["basic_pay"] = basic_pay
        employee["ot_1_5x_pay"] = overtime_pay_1_5x
        employee["ot_2_0x_pay"] = overtime_pay_2_0x

    gross += float(employee["bonus_amount"]) 
    employee["gross_pay"] = round(gross,2)

def calculate_pension_contribution(employee):
    salary_to_pension = employee["basic_pay"] 
    employee["pension"] = round(salary_to_pension * float(employee["pension_rate"]), 2)

def calculate_PRSI(employee):
    if employee["gross_pay"] > 1525.33:
        employee["employee_PRSI"] = round(employee["gross_pay"] * 0.0435, 2)
    else:
        employee["employee_PRSI"] = 0

    if employee["gross_pay"] > 2392:
        employee["employer_PRSI"] = round(employee["gross_pay"] * 0.114, 2)
    else:
        employee["employer_PRSI"] = round(employee["gross_pay"] * 0.0915, 2)


def calculate_USC(employee):
    exempt = 1083.33
    band1 = (0.01, 1001.00, 0.005)
    band2 = (1001.01, 2391.67, 0.02)
    band3 = (2391.68, 5837.00, 0.03)
    band4 = (5837.01, float("inf"), 0.08)
    USC = 0
    gross = employee["gross_pay"]
    if gross <= exempt:
        employee["USC"] = USC
        return
    
    for band in [band1,band2,band3,band4]:
        if gross > band[0]:
            if gross < band[1]:
                difference = gross - band[0]
                USC += difference * band[2]
                break
            else:
                USC += (band[1] - band[0]) * band[2]
    
    employee["USC"] = round(USC, 2)


def calculate_PAYE(employee):
    PAYE = 0
    gross = employee["gross_pay"] - employee["pension"]
    cutoff = float(employee["monthly_cut_off_point"])
    if gross > cutoff: # should be charged more
        over_bracket = gross - cutoff
        PAYE += (over_bracket * 0.4)
        PAYE += (cutoff * 0.2)
    else:
        PAYE = gross * 0.2
    PAYE = max(0, PAYE-float(employee["monthly_tax_credit"]))
    employee["PAYE"] = round(PAYE, 2)
    
def calculate_deductions(employee): 
    employee["total_deductions"] = round(employee["pension"] + employee["USC"] + employee["employee_PRSI"] + employee["PAYE"], 2)
def calculate_net_pay(employee):
    employee["net_pay"] = round(employee["gross_pay"] - employee["total_deductions"], 2) 


for employee in employees.keys():
    calculate_gross_pay(employees[employee])
    calculate_pension_contribution(employees[employee])
    calculate_PAYE(employees[employee])
    calculate_USC(employees[employee])
    calculate_PRSI(employees[employee])
    calculate_deductions(employees[employee])
    calculate_net_pay(employees[employee])

def convert_CSV_to_excel(file):
    file = Path(file)
    df = pd.read_csv(file)
    df.to_excel(file.with_suffix(".xlsx"), index=False)
    file.unlink()

CURRENCY_FIELDS = [
    "basic_pay", "ot_1_5x_pay", "ot_2_0x_pay", 
    "bonus_amount", "gross_pay", "pension", "PAYE", "USC", "employee_PRSI", "total_deductions", "net_pay", "employer_PRSI",
]
FIELDNAMES = [
    "employee_id", "full_name", "department", "employment_type",  *CURRENCY_FIELDS, "validation_flag"
]

OUTPUT_DIR = BASE_DIR / "output" / pay_period
PAYSLIPS_DIR = OUTPUT_DIR / "payslips"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PAYSLIPS_DIR.mkdir(parents=True, exist_ok=True)

breakdown_file = OUTPUT_DIR / f"payroll_breakdown_{pay_period}.csv"

def generate_breakdown_CSV(employees):


    totals = {field: Decimal("0.00") for field in CURRENCY_FIELDS}

    with open(breakdown_file, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=FIELDNAMES)
        writer.writeheader()

        for row in employees.values():
            formatted_row = {
                "employee_id": row["employee_id"],
                "full_name" : row["full_name"],
                "department": row["department"],
                "employment_type": row["employment_type"],
                "validation_flag": row["validation_flag"],
            }

            for field in CURRENCY_FIELDS:
                amount = round_eur(row[field] if field in row else 0)
                totals[field] += amount
                formatted_row[field] = amount
            writer.writerow(formatted_row)

        total_row = {
            "employee_id": "TOTAL",
            "full_name": f"{len(employees)} Employees",
            "department": "",
            "employment_type": "",
            "validation_flag": "",
            **{field: f"{totals[field]:.2f}" for field in CURRENCY_FIELDS}
        }

        writer.writerow(total_row)
    convert_CSV_to_excel(breakdown_file)


PAYSLIP_FIELDNAMES = [
    "employee_id", "full_name", "basic_pay", "ot_1_5x_pay", "ot_2_0x_pay",
    "bonus_amount", "gross_pay","PAYE", "USC", "employee_PRSI", "pension", "total_deductions", "net_pay" 
]

def generate_payslip_CSV(employee):
    row = employees[employee]

    filename = PAYSLIPS_DIR / f"payslip_{row["employee_id"]}_{pay_period}.csv"
    with open(filename, "w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=PAYSLIP_FIELDNAMES)
        writer.writeheader()
        
        formatted_row = {
            "employee_id": row["employee_id"],
            "full_name" : row["full_name"],
        }

        for field in CURRENCY_FIELDS[:-1]:
            formatted_row[field] = round_eur(row[field] if field in row else 0)
        writer.writerow(formatted_row)
    convert_CSV_to_excel(filename)

summary_file = OUTPUT_DIR / f"payroll_summary_{pay_period}.csv"

def generate_revenue_summary(employees):
    metrics = {
        "total_gross_pay": 0,
        "total_PAYE": 0,
        "total_USC": 0,
        "total_employee_PRSI": 0,
        "total_employer_PRSI": 0,
        "total_revenue_liability": 0,
        "total_voluntary_pension": 0,
        "total_net_pay": 0,
        "total_payroll_cost": 0
    }

    field_to_metric = {
        "gross_pay": "total_gross_pay",
        "PAYE": "total_PAYE",
        "USC": "total_USC",
        "employee_PRSI": "total_employee_PRSI",
        "employer_PRSI": "total_employer_PRSI",
        "pension": "total_voluntary_pension",
        "net_pay": "total_net_pay",
    }

    for employee in employees.values():
        for field in employee:
            if field in field_to_metric:
                metrics[field_to_metric[field]] += employee[field]
    for field in metrics:
        metrics[field] = round_eur(metrics[field])
    metrics["total_revenue_liability"] = metrics["total_PAYE"] + metrics["total_USC"] + metrics["total_employee_PRSI"] + metrics["total_employer_PRSI"]
    metrics["total_payroll_cost"] = metrics["total_gross_pay"] + metrics["total_employer_PRSI"]

    with open(summary_file, "w", newline="",encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["metric","amount_eur"])
        writer.writeheader()
        for metric, value in metrics.items():
            row = {"metric": metric, "amount_eur": value}
            writer.writerow(row)
    convert_CSV_to_excel(summary_file)

        
generate_breakdown_CSV(employees)
for employee in employees:
    generate_payslip_CSV(employee)
generate_revenue_summary(employees)


# Generate payslips per-employee including:
# Basic pay
# 1.5x OT
# 2x OT

# Generate summary exportable to PDF or CSV
# To be explored

