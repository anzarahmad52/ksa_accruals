import frappe
from frappe.utils import getdate

def execute(filters=None):
    columns = [
        {"fieldname": "employee", "label": "Employee", "fieldtype": "Link", "options": "Employee", "width": 140},
        {"fieldname": "employee_name", "label": "Name", "fieldtype": "Data", "width": 140},
        {"fieldname": "accrual_type", "label": "Accrual Type", "fieldtype": "Link", "options": "Accrual Type", "width": 120},
        {"fieldname": "accrual_month", "label": "Month", "fieldtype": "Date", "width": 100},
        {"fieldname": "amount", "label": "Amount", "fieldtype": "Currency", "width": 120},
        {"fieldname": "posted", "label": "Posted?", "fieldtype": "Check", "width": 80},
        {"fieldname": "journal_entry", "label": "Journal Entry", "fieldtype": "Link", "options": "Journal Entry", "width": 140}
    ]

    data = frappe.db.get_all("Accrual Entry", fields=[
        "employee", "employee_name", "accrual_type", "accrual_month", "amount", "posted", "journal_entry"
    ], order_by="accrual_month desc, employee asc")

    return columns, data
