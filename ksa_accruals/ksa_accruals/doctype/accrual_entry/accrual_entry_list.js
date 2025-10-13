console.log("✅ accrual_entry_list.js loaded");

frappe.listview_settings['Accrual Entry'] = {
  onload(listview) {
    console.log("✅ Accrual Entry ListView onload triggered");
    listview.page.add_inner_button('Process Monthly Accruals', () => {
      frappe.call({
        method: 'ksa_accruals.api.accrual.process_monthly_accruals',
        freeze: true,
        callback(r) {
          frappe.msgprint(r.message || '✅ Accruals processed');
          listview.refresh();
        }
      });
    });
  }
};
