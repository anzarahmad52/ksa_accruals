import frappe

def after_install():
    """
    Runs automatically after installing KSA Accruals.
    1️⃣ Ensures 'Accrual Entry' exists in Journal Entry voucher_type.
    2️⃣ Adds 'reference_name' custom field to Journal Entry for linking Recurring Accrual Entries.
    """

    # --- STEP 1: Ensure 'Accrual Entry' exists in voucher_type options ---
    try:
        df = frappe.db.get_value(
            "DocField",
            {"parent": "Journal Entry", "fieldname": "voucher_type"},
            ["name", "options"],
            as_dict=True
        )

        if not df:
            frappe.logger().warning("Unable to locate 'voucher_type' field in Journal Entry.")
        else:
            options = (df.options or "").split("\n")
            if "Accrual Entry" not in options:
                options.append("Accrual Entry")
                frappe.db.set_value("DocField", df.name, "options", "\n".join(options))
                frappe.db.commit()
                frappe.logger().info("✅ Added 'Accrual Entry' to Journal Entry voucher types.")
            else:
                frappe.logger().info("ℹ️ 'Accrual Entry' already exists — no change made.")
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "KSA Accruals after_install (voucher_type)")
        frappe.logger().error(f"Error adding Accrual Entry voucher type: {e}")

    # --- STEP 2: Create 'reference_name' custom field if missing ---
    try:
        fieldname = "reference_name"
        dt = "Journal Entry"

        if not frappe.db.exists("Custom Field", {"dt": dt, "fieldname": fieldname}):
            frappe.get_doc({
                "doctype": "Custom Field",
                "dt": dt,
                "label": "Reference Name",
                "fieldname": fieldname,
                "fieldtype": "Data",
                "insert_after": "voucher_type",
                "read_only": 1,
                "in_list_view": 1,
                "allow_in_quick_entry": 1,
                "no_copy": 1,
                "description": "Linked document name (auto-created by KSA Accruals)"
            }).insert(ignore_permissions=True)
            frappe.db.commit()
            frappe.logger().info("✅ Added custom field 'reference_name' to Journal Entry.")
        else:
            frappe.logger().info("ℹ️ 'reference_name' already exists — no change made.")
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "KSA Accruals after_install (reference_name)")
        frappe.logger().error(f"Error creating reference_name field: {e}")
