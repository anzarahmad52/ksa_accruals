import frappe

def execute():
    """Retro-link all Journal Entries created from Recurring Accrual Entries."""
    has_ref_name = frappe.db.has_column("Journal Entry", "reference_name")
    has_ref_doctype = frappe.db.has_column("Journal Entry", "reference_doctype")

    if not has_ref_name:
        frappe.logger().info("reference_name column missing — skipping patch.")
        return

    logs = frappe.db.sql("""
        SELECT parent, journal_entry
        FROM `tabRecurring Accrual Log`
        WHERE journal_entry IS NOT NULL
    """, as_dict=True)

    count = 0
    for row in logs:
        if row.journal_entry and row.parent:
            update_vals = {"reference_name": row.parent}
            if has_ref_doctype:
                update_vals["reference_doctype"] = "Recurring Accrual Entry"

            frappe.db.set_value("Journal Entry", row.journal_entry, update_vals)
            count += 1

    frappe.db.commit()
    frappe.logger().info(f"✅ Linked {count} Journal Entries to their Recurring Accrual Entries.")
