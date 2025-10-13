import frappe
from frappe.model.document import Document
from frappe.utils import add_months, add_years, get_last_day, nowdate, getdate, flt, formatdate
from dateutil.relativedelta import relativedelta
from ksa_accruals.api.recurring import post_single_accrual


class RecurringAccrualEntry(Document):
    def onload(self):
        """Link Journal Entries in the dashboard"""
        self.add_linked_doctype(
            doctype='Journal Entry',
            filter_dict={
                'reference_doctype': 'Recurring Accrual Entry',
                'reference_name': self.name
            },
            link_title='Linked Journal Entries'
        )


# ==========================================================
#  INTERNAL: Create Journal Entry for Specific Posting Date
# ==========================================================
def _create_accrual_je(entry_doc, posting_date, amount):
    """Create and submit Journal Entry for given accrual log row"""
    je = frappe.new_doc("Journal Entry")

    # ✅ Always create as Accrual Entry
    je.voucher_type = "Accrual Entry"
    je.company = entry_doc.company
    je.posting_date = getdate(posting_date)

    # Descriptive remark
    month_label = formatdate(je.posting_date, "MMMM yyyy")
    acc_type = entry_doc.accrual_type or "Accrual"
    je.user_remark = f"{acc_type} Accrual – {month_label} (Recurring Accrual: {entry_doc.name})"

    # 🔗 Safely link back to parent Recurring Accrual Entry
    if frappe.db.has_column("Journal Entry", "reference_name"):
        je.reference_name = entry_doc.name
    if frappe.db.has_column("Journal Entry", "reference_doctype"):
        je.reference_doctype = "Recurring Accrual Entry"

    # Debit line
    je.append("accounts", {
        "account": entry_doc.debit_account,
        "debit_in_account_currency": flt(amount),
        "cost_center": entry_doc.cost_center,
        "party_type": entry_doc.party_type,
        "party": entry_doc.party
    })

    # Credit line
    je.append("accounts", {
        "account": entry_doc.credit_account,
        "credit_in_account_currency": flt(amount),
        "cost_center": entry_doc.cost_center,
        "party_type": entry_doc.party_type,
        "party": entry_doc.party
    })

    je.insert(ignore_permissions=True)
    je.submit()
    return je.name

# ==========================================================
#  FUNCTION: Generate Contract-Based Accrual Schedule
# ==========================================================
@frappe.whitelist()
def generate_contract_schedule(name):
    """
    Build Recurring Accrual Log between Start Date and End Date.
    Handles pro-rata amounts for first and last partial months.
    """
    doc = frappe.get_doc("Recurring Accrual Entry", name)

    # --- Basic validations ---
    if not doc.posting_date:
        frappe.throw("Please set Start Date.")
    if not getattr(doc, "end_date", None):
        frappe.throw("Please add End Date field in the parent doctype.")
    if not doc.frequency:
        frappe.throw("Please select Frequency (Monthly or Yearly).")

    # --- Clear old data ---
    doc.set("accrual_log", [])
    start_date = getdate(doc.posting_date)
    end_date = getdate(doc.end_date)
    if end_date < start_date:
        frappe.throw("End Date cannot be before Start Date.")

    # --- Determine periods ---
    months_diff = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
    if doc.frequency == "Monthly":
        periods, delta = months_diff + 1, relativedelta(months=1)
    elif doc.frequency == "Yearly":
        periods, delta = (months_diff // 12) + 1, relativedelta(years=1)
    else:
        frappe.throw("Unsupported frequency type. Choose Monthly or Yearly.")

    # --- Check if fixed amount ---
    is_fixed = False
    if doc.accrual_type:
        is_fixed = bool(frappe.db.get_value("Accrual Type", doc.accrual_type, "is_fixed_amount"))

    # --- Amount setup ---
    total_amount = flt(doc.amount or 0)
    if total_amount <= 0:
        frappe.throw("Total Amount must be greater than zero.")

    if is_fixed:
        amount_per_period = total_amount
        remarks = f"Fixed recurring amount ({doc.accrual_type}) using total amount per period."
    else:
        if periods <= 0:
            frappe.throw("No valid periods between Start and End dates.")
        amount_per_period = round(total_amount / periods, 2)
        remarks = "Auto-generated schedule based on contract period (proportional split)."

    # --- Status check ---
    has_status = any(df.fieldname == "status" for df in frappe.get_meta("Recurring Accrual Log").fields)

    # --- Generate rows (with pro-rata handling) ---
    posting_date = start_date
    for i in range(periods):
        period_start = posting_date
        period_end = get_last_day(posting_date)

        # Pro-rata for first period (if starts mid-month)
        if i == 0 and start_date.day != 1:
            total_days_in_month = (period_end - period_start.replace(day=1)).days + 1
            days_covered = (period_end - period_start).days + 1
            ratio = days_covered / total_days_in_month

        # Pro-rata for last period (if ends before month end)
        elif i == periods - 1 and end_date.day != get_last_day(end_date).day:
            total_days_in_month = (get_last_day(end_date) - end_date.replace(day=1)).days + 1
            days_covered = end_date.day
            ratio = days_covered / total_days_in_month
        else:
            ratio = 1.0

        amount_this_period = round(amount_per_period * ratio, 2)
        row_remarks = remarks + (f" (Pro-rated {ratio:.0%})" if ratio < 1 else "")

        doc.append("accrual_log", {
            "posting_date": period_end,
            "amount": amount_this_period,
            "remarks": row_remarks,
            "status": "Pending" if has_status else None
        })

        posting_date += delta

    # --- Save ---
    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return f"Schedule generated successfully with {periods} period(s) (pro-rata applied)."


# ==========================================================
#  FUNCTION: Auto Post All Due Accruals (Month-End Only)
# ==========================================================
@frappe.whitelist()
def auto_post_due_accruals():
    """
    Run daily (via scheduler)
    Posts Journal Entries for any due unposted accruals,
    but ONLY if today is the last day of the month.
    """
    today = getdate(nowdate())
    last_day_today = get_last_day(today)

    # 🔒 Only run on last day of the month
    if today != last_day_today:
        frappe.logger().info(f"⏭ Skipped auto accrual posting — today {today} is not month-end.")
        return "Skipped: Not end of month."

    entries = frappe.get_all(
        "Recurring Accrual Entry",
        filters={"is_active": 1},
        fields=["name", "posting_date", "end_date", "company"]
    )

    has_status = any(df.fieldname == "status" for df in frappe.get_meta("Recurring Accrual Log").fields)

    for entry in entries:
        doc = frappe.get_doc("Recurring Accrual Entry", entry.name)

        if doc.end_date and getdate(doc.end_date) < today:
            if not any((not l.journal_entry) for l in doc.accrual_log):
                frappe.db.set_value("Recurring Accrual Entry", doc.name, "is_active", 0)
            continue

        for log in doc.accrual_log:
            if log.journal_entry or getdate(log.posting_date) > today:
                continue

            try:
                je_name = _create_accrual_je(doc, log.posting_date, log.amount)
                update_vals = {
                    "journal_entry": je_name,
                    "remarks": f"Auto-posted on {today} (Month End)"
                }
                if has_status:
                    update_vals["status"] = "Posted"

                frappe.db.set_value("Recurring Accrual Log", log.name, update_vals)
                frappe.db.set_value("Recurring Accrual Entry", doc.name, {
                    "last_posting_date": log.posting_date,
                    "journal_entry_created": je_name
                })
                frappe.db.commit()

            except Exception:
                frappe.log_error(frappe.get_traceback(), f"Auto Accrual Failed for {doc.name}")

        if doc.accrual_log and all(l.journal_entry for l in doc.accrual_log):
            frappe.db.set_value("Recurring Accrual Entry", doc.name, "is_active", 0)

    return "Auto accruals posted successfully (Month End)."


# ==========================================================
#  FUNCTION: Manual - Post Next Due Accrual
# ==========================================================
@frappe.whitelist()
def post_accrual_now(name):
    """Manual trigger to post next due accrual (uses existing backend logic)."""
    je_name = post_single_accrual(name)
    frappe.db.set_value("Recurring Accrual Entry", name, "journal_entry_created", je_name)
    return f"Posted successfully. Journal Entry: {je_name}"


# ==========================================================
#  FUNCTION: Manual - Post for Selected Log Row
# ==========================================================
@frappe.whitelist()
def post_accrual_for_log(log_name):
    """Post JE for a specific row in Recurring Accrual Log (manual selection)."""
    if not log_name:
        frappe.throw("Log row ID is required.")

    log_row = frappe.db.get_value(
        "Recurring Accrual Log",
        log_name,
        ["parent", "posting_date", "journal_entry", "status", "amount"],
        as_dict=True,
    )
    if not log_row:
        frappe.throw(f"Recurring Accrual Log {log_name} not found.")

    if log_row.journal_entry or (log_row.status and log_row.status != "Pending"):
        frappe.throw(f"Accrual log {log_row.posting_date} is already posted or processed.")

    entry = frappe.get_doc("Recurring Accrual Entry", log_row.parent)
    try:
        je_name = _create_accrual_je(entry, log_row.posting_date, log_row.amount)
        frappe.db.set_value("Recurring Accrual Log", log_name, {
            "journal_entry": je_name,
            "status": "Posted",
            "remarks": "Manually posted via Post JE button."
        })
        frappe.db.set_value("Recurring Accrual Entry", entry.name, {
            "last_posting_date": log_row.posting_date,
            "journal_entry_created": je_name
        })
        frappe.db.commit()
        return f"Journal Entry {je_name} created for {log_row.posting_date}"

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), f"Accrual posting failed for log {log_name}")
        frappe.throw(f"Error while posting: {e}")
