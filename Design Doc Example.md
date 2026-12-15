# Software Design Document - Example

**Payroll processing app**

Student name

- [Software Design Document - Example](#software-design-document---example)
  - [Program Overview](#program-overview)
  - [Program Requirements](#program-requirements)
    - [Functional Requirements](#functional-requirements)
    - [Technical Requirements](#technical-requirements)
    - [Input format](#input-format)
      - [Employee Data](#employee-data)
    - [Output format](#output-format)
      - [Payslip](#payslip)
      - [Payroll Summary](#payroll-summary)
        - [Header](#header)
        - [Employee Breakdown](#employee-breakdown)
      - [Period Totals \& Sign-Off Summary](#period-totals--sign-off-summary)
  - [Testing Approach](#testing-approach)

## Program Overview

The payroll application is a software that assists users in something. Users can do ~~(a list of build in operation)~~. The software aims to provide a simple and efficient way to ~~(a list of advantages that user can get using this application)~~.

The application will be developed using the Python programming language in conjunction with the procedural design philosophy.

## Program Requirements

### Functional Requirements

- Read timetable, rate, salary (where applicable), bonuses, PPSN, Name, department from CSV
- Calculate salary, or just take salary for salaried employees
- Deduct pension (tax-free)
- Apply overtime pay for hourly staff, warning if hours per week exceeds 48, block anything above 80
- Add taxes to salary, including PAYE, USC, PRSI. The data contains the tax credits for PAYE
- Add bonuses, and apply tax based on salary band
- Payslip for every worker, including hours at the regular rate, hours at overtime rate, and bonus
- Period payroll summary reports including:
  - Metadata:
    - Company name
    - Pay frequency & period
    - Pay date
    - Report Generated Date
    - Total Employees Paid
  - Employee-By-Employee breakdown:
    - ID & Name
    - Department
    - Gross Pay
    - PAYE
    - USC
    - PRSI
    - Pension deduction
    - Net Pay
  - Period totals:
    - Total Gross Pay
    - Total PAYE / Total USC / Total Employee PRSI
    - Total Net Pay

### Technical Requirements

- Platform: cross-platform (Windows, Linux, MacOS)
- Language: Developed Python, ensuring wide support and maintainability
- Database: CSV files

### Input format

#### Employee Data
```csv
PPSN, name, hours, rate, bonuses, tax credit, salary, pension_contribution
1234567A, John Doe, 36 (0), 25 (0), 150, 300, 0 (30000), 300
```

### Output format

#### Payslip

```csv
PPSN, name, gross_pay, PAYE, USC, PRSI, pension, net_pay, reg_hours, hours_overtime
1234567A,John Doe, 2500, 200, 50, 50, 100 ,2100, 169, 20
```

#### Payroll Summary

##### Header
**Company Name**: <br>
*Monthly* - December 2026 <br>
*Pay Date* - 23/12/2026 <br>
*Report Generated* - 17/12/2026 <br>
*Total Employees Paid* 45 45

##### Employee Breakdown
Per employee: <br>
```csv
PPSN, name, gross_pay, PAYE, USC, PRSI, pension, net_pay, reg_hours, hours_overtime
1234567A,John Doe, 2500, 200, 50, 50, 100 ,2100, 169, 20
```

#### Period Totals & Sign-Off Summary
*Total Gross Pay* - 100000 <br>
*Total PAYE* - 20000 <br>
*Total USC* - 5000 <br>
*Total PRSI* - 5000 <br>
*Total pension deductions* - 10000
*Total Net Pay* - 600000

## Testing Approach

The approach to testing this application will be multifaceted but primarily focus on the concept of unit test, where ~~(every function what?)~~.
