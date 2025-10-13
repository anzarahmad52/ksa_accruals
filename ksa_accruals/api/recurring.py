import frappe
from frappe.utils import nowdate, add_months, add_years, getdate, formatdate
from frappe.model.document import Document


# ==========================================================
# AUTO: Generate all due recurring accruals (Scheduler)
# ==========================================================
def generate_recurring_accruals():
    """Daily scheduled task: automatically creates Journal Entries for active recurring accrual entries."""
    today = getdate(nowdate())
    accruals = frappe.get_all("Recurring Accrual Entry", filters={"is_active": 1}, fields="*")

    for acc in accruals:
        # Skip already posted periods
        if acc.get("last_posting_date"):
            if acc.frequency == "Monthly" and getdate(acc.last_posting_date) >= add_months(today, -1):
                continue
            if acc.frequency == "Yearly" and getdate(acc.last_posting_date) >= add_years(today, -1):
                continue

        # Context flag
        frappe.flags.in_recurring_accrual = True

        # Create Journal Entry
        je = frappe.new_doc("Journal Entry")
        je.voucher_type = "Accrual Entry"  # ✅ context: only accrual-based JEs get this
        je.company = acc.company
        je.posting_date = today

        # Dynamic remark including Accrual Type + Month + Year
        month_label = formatdate(today, "MMMM yyyy")
        acc_type = acc.accrual_type or "Accrual"
        je.remark = f"{acc_type} Accrual – {month_label}"
        je.user_remark = je.remark

        # Debit Line
        je.append("accounts", {
            "account": acc.debit_account,
            "party_type": acc.party_type,
            "party": acc.party,
            "cost_center": acc.cost_center,
            "debit_in_account_currency": acc.amount,
            "account_currency": acc.currency
        })

        # Credit Line
        je.append("accounts", {
            "account": acc.credit_account,
            "cost_center": acc.cost_center,
            "credit_in_account_currency": acc.amount,
            "account_currency": acc.currency
        })

        je.insert(ignore_permissions=True)
        je.submit()

        frappe.flags.in_recurring_accrual = False

        # Update Recurring Accrual Entry
        frappe.db.set_value("Recurring Accrual Entry", acc.name, {
            "last_posting_date": today,
            "journal_entry_created": je.name
        })
        frappe.db.commit()


# ==========================================================
# MANUAL: Post single accrual on demand
# ==========================================================
@frappe.whitelist()
def post_single_accrual(name):
    """Manual trigger for posting accrual Journal Entry for a given Recurring Accrual Entry."""
    acc = frappe.get_doc("Recurring Accrual Entry", name)
    today = getdate(nowdate())

    # Validation: prevent double posting
    if acc.last_posting_date:
        if acc.frequency == "Monthly" and getdate(acc.last_posting_date) >= add_months(today, -1):
            frappe.throw("Already posted for this month.")
        if acc.frequency == "Yearly" and getdate(acc.last_posting_date) >= add_years(today, -1):
            frappe.throw("Already posted for this year.")

    # Context flag for voucher type
    frappe.flags.in_recurring_accrual = True

    # Create Journal Entry
    je = frappe.new_doc("Journal Entry")
    je.voucher_type = "Accrual Entry"
    je.company = acc.company
    je.posting_date = today

    # Dynamic remark
    month_label = formatdate(today, "MMMM yyyy")
    acc_type = acc.accrual_type or "Accrual"
    je.remark = f"{acc_type} Accrual – {month_label}"
    je.user_remark = je.remark

    # Debit Line
    je.append("accounts", {
        "account": acc.debit_account,
        "party_type": acc.party_type,
        "party": acc.party,
        "cost_center": acc.cost_center,
        "debit_in_account_currency": acc.amount,
        "account_currency": acc.currency
    })

    # Credit Line
    je.append("accounts", {
        "account": acc.credit_account,
        "cost_center": acc.cost_center,
        "credit_in_account_currency": acc.amount,
        "account_currency": acc.currency
    })

    je.insert(ignore_permissions=True)
    je.submit()

    frappe.flags.in_recurring_accrual = False

    # Update Recurring Accrual Entry
    acc.last_posting_date = today
    acc.journal_entry_created = je.name
    acc.append("accrual_log", {
        "posting_date": today,
        "journal_entry": je.name,
        "amount": acc.amount,
        "remarks": acc.remarks
    })
    acc.save(ignore_permissions=True)
    frappe.db.commit()
    return je.name
