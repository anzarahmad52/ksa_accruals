import frappe
from frappe.utils import nowdate, getdate
from datetime import datetime

# 🔄 Fallback default cost center (Company-level)
def get_default_cost_center():
    company = frappe.get_default("company")
    return frappe.db.get_value("Company", company, "default_cost_center")


@frappe.whitelist()
def process_monthly_accruals():
    today = getdate(nowdate())
    accrual_month = today.replace(day=1)

    # 🔍 Fetch all accrual types (HR and GL)
    accrual_types = frappe.get_all("Accrual Type", fields=["*"])
    employees = frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "employee_name", "ctc", "date_of_joining", "payroll_cost_center"])

    for acc in accrual_types:
        if is_hr_linked(acc.accrual_type_name):
            for emp in employees:
                # Fetch corresponding configuration for each employee-accrual type
                config = frappe.get_value("Accrual Configuration", {
                    "employee": emp.name,
                    "accrual_type": acc.name
                }, "*", as_dict=True)

                if not config:
                    continue  # Skip if no configuration found

                amount = calculate_hr_accrual(emp, acc, config, accrual_month)
                if amount and amount > 0:
                    create_accrual(emp, acc, config, amount, accrual_month)
        else:
            # General ledger (non-HR) accruals
            amount = calculate_gl_accrual(acc, accrual_month)
            if amount and amount > 0:
                dummy_emp = frappe._dict(name="HR-GENERAL", employee_name="HR General", payroll_cost_center=None)
                create_accrual(dummy_emp, acc, None, amount, accrual_month)

    return "✅ Monthly accruals processed."


# 🧠 Decide which types are HR-linked (employee-based)
def is_hr_linked(accrual_type_name):
    keywords = ["EOSB", "GOSI", "Vacation", "Iqama", "Ticket"]
    return any(k.lower() in accrual_type_name.lower() for k in keywords)


# 🧮 HR-based Accrual Calculation (CTC-driven)
def calculate_hr_accrual(emp, acc_type, config, accrual_month):
    basic = emp.ctc or 0

    if acc_type.accrual_type_name == "EOSB" and config.eosb_eligible:
        years = (accrual_month - getdate(emp.date_of_joining)).days / 365
        if years > 0:
            return ((0.5 * basic * min(years, 5)) + (basic * max(years - 5, 0))) / (years * 12)

    elif acc_type.accrual_type_name == "Vacation" and config.leave_days_per_year:
        housing = frappe.db.get_value("Employee", emp.name, "housing_allowance") or 0
        return ((basic + housing) / 30) * (config.leave_days_per_year / 12)

    elif acc_type.accrual_type_name == "Ticket" and config.ticket_amount_per_year:
        return config.ticket_amount_per_year / 12

    elif acc_type.accrual_type_name == "Iqama" and config.iqama_cost_per_year:
        return config.iqama_cost_per_year / 12

    elif acc_type.accrual_type_name == "GOSI":
        housing = frappe.db.get_value("Employee", emp.name, "housing_allowance") or 0
        gross = basic + housing
        if config.gosi_type == "Saudi":
            return gross * 0.12
        elif config.gosi_type == "Expat":
            return gross * 0.02

    return 0


# 📊 GL-linked Accrual Types (like Rent, Interest)
def calculate_gl_accrual(acc_type, accrual_month):
    if acc_type.calculation_method == "Fixed Monthly":
        return acc_type.fixed_monthly_amount
    elif acc_type.calculation_method == "Annual ÷ 12":
        return (acc_type.fixed_monthly_amount or 0) / 12
    elif acc_type.calculation_method == "Manual":
        return frappe.db.get_value("Monthly Accrual Estimate", {
            "accrual_type": acc_type.name,
            "accrual_month": accrual_month
        }, "estimated_amount") or 0
    return 0


# 📥 Create Accrual Entry + Journal Entry
def create_accrual(emp, acc_type, config, amount, accrual_month):
    if frappe.db.exists("Accrual Entry", {
        "employee": emp.name,
        "accrual_type": acc_type.accrual_type_name,
        "accrual_month": accrual_month
    }):
        return

    if not (acc_type.default_expense_account and acc_type.default_liability_account):
        frappe.throw(f"⚠️ Missing GL accounts in Accrual Type: {acc_type.accrual_type_name}")

    cost_center = emp.payroll_cost_center or get_default_cost_center()
    if not cost_center:
        frappe.throw("⚠️ Please set Payroll Cost Center in Employee or Company settings.")

    # Create Journal Entry
    je = frappe.new_doc("Journal Entry")
    je.voucher_type = "Journal Entry"
    je.posting_date = accrual_month
    je.remark = f"{acc_type.accrual_type_name} for {emp.employee_name} - {accrual_month.strftime('%B %Y')}"

    je.append("accounts", {
        "account": acc_type.default_expense_account,
        "debit_in_account_currency": round(amount, 2),
        "party_type": "Employee",
        "party": emp.name,
        "cost_center": cost_center
    })
    je.append("accounts", {
        "account": acc_type.default_liability_account,
        "credit_in_account_currency": round(amount, 2),
        "party_type": "Employee",
        "party": emp.name
    })
    je.insert(ignore_permissions=True)
    je.submit()

    # Create Accrual Entry record
    doc = frappe.new_doc("Accrual Entry")
    doc.employee = emp.name
    doc.employee_name = emp.employee_name
    doc.accrual_type = acc_type.accrual_type_name
    doc.accrual_month = accrual_month
    doc.amount = round(amount, 2)
    doc.posted = 1
    doc.journal_entry = je.name
    doc.remarks = f"Auto-posted for {acc_type.accrual_type_name} - {accrual_month.strftime('%B %Y')}"
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
