import frappe
from frappe.utils import getdate
from dateutil.relativedelta import relativedelta

def execute(doc, method):
    """Auto-calculate or validate total amount for proportional (non-fixed) recurring accruals."""

    # --- Basic field validations
    if not doc.posting_date or not getattr(doc, "end_date", None):
        frappe.throw("Start Date and End Date are required before saving.")

    start_date = getdate(doc.posting_date)
    end_date = getdate(doc.end_date)

    if end_date < start_date:
        frappe.throw("End Date cannot be before Start Date.")

    # --- Determine period count
    months_diff = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
    if doc.frequency == "Monthly":
        periods = months_diff + 1
    elif doc.frequency == "Yearly":
        periods = (months_diff // 12) + 1
    else:
        periods = 1

    # --- Check if Accrual Type is fixed
    is_fixed = False
    if doc.accrual_type:
        acc_type_flag = frappe.db.get_value("Accrual Type", doc.accrual_type, "is_fixed_amount")
        is_fixed = bool(acc_type_flag)

    # --- Calculate and update total amount
    if is_fixed:
        # Fixed → same amount each period (user-specified)
        if doc.amount <= 0:
            frappe.throw("Total Amount must be greater than zero for fixed accruals.")
        frappe.msgprint(f"💰 Fixed Accrual: Amount will repeat ({doc.amount}) for each of {periods} period(s).")
    else:
        # Proportional → entered amount is per-period, total = per_period × periods
        per_period = float(doc.amount or 0)
        total_amount = round(per_period * periods, 2)
        doc.amount = total_amount
        frappe.msgprint(f"💡 Total Amount recalculated as {total_amount} ({periods} × {per_period} per period).")

    # --- Optional: update remarks summary
    doc.remarks = f"{'Fixed' if is_fixed else 'Proportional'} schedule over {periods} period(s)."
