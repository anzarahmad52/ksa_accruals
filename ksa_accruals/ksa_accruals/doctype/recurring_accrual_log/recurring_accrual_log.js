frappe.ui.form.on('Recurring Accrual Log', {
    refresh(frm) {
        // ─────────────────────────────────────────────
        // ✅ Add inline "Post JE" button for each row
        // ─────────────────────────────────────────────
        frm.fields_dict.accrual_log.grid.add_formatter('journal_entry', function (value, df, d) {
            // Keep Journal Entry link clickable if it exists
            if (value) {
                return `<a href="/app/journal-entry/${value}" target="_blank">${value}</a>`;
            }

            // Otherwise show inline Post JE button
            return `
                <button class="btn btn-xs btn-primary post-je-btn" data-log="${d.name}">
                    ${__('Post JE')}
                </button>
            `;
        });

        // Attach click event after grid renders
        frm.fields_dict.accrual_log.grid.wrapper.on('click', '.post-je-btn', function (e) {
            const log_name = e.currentTarget.dataset.log;
            const row = frm.fields_dict.accrual_log.grid.grid_rows_by_docname[log_name].doc;
            if (!log_name) return;

            frappe.confirm(
                __('Create Journal Entry for posting date {0}?', [row.posting_date]),
                () => {
                    frappe.call({
                        method: 'ksa_accruals.ksa_accruals.doctype.recurring_accrual_entry.recurring_accrual_entry.post_accrual_for_log',
                        args: { log_name },
                        freeze: true,
                        freeze_message: __('Posting accrual for {0}', [row.posting_date]),
                        callback: r => {
                            if (r.message) {
                                frappe.show_alert({ message: r.message, indicator: 'green' });
                                frm.reload_doc();
                            }
                        }
                    });
                }
            );
        });

        // ─────────────────────────────────────────────
        // ✅ Existing grid toolbar "Post JE" button (multi-select)
        // ─────────────────────────────────────────────
        frm.fields_dict.accrual_log.grid.add_custom_button(__('Post JE'), function () {
            const selected = frm.fields_dict.accrual_log.grid.get_selected_children();
            if (!selected.length) {
                frappe.msgprint(__('Please select at least one row.'));
                return;
            }

            frappe.confirm(
                __('Create Journal Entry for selected {0} row(s)?', [selected.length]),
                () => {
                    selected.forEach(row => {
                        frappe.call({
                            method: 'ksa_accruals.ksa_accruals.doctype.recurring_accrual_entry.recurring_accrual_entry.post_accrual_for_log',
                            args: { log_name: row.name },
                            freeze: true,
                            freeze_message: __('Posting accrual for {0}', [row.posting_date]),
                            callback: r => {
                                if (r.message) {
                                    frappe.show_alert({ message: r.message, indicator: 'green' });
                                    frm.reload_doc();
                                }
                            }
                        });
                    });
                }
            );
        }, __('Actions'));
    }
});
