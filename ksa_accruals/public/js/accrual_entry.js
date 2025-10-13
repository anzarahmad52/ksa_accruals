frappe.listview_settings['Accrual Entry'] = {
  onload(listview) {
    console.log("✅ Accrual Entry Doctype JS loaded");
    listview.page.add_inner_button(__('Process Monthly Accruals'), () => {
      frappe.call({
        method: 'ksa_accruals.api.accrual.process_monthly_accruals',
        freeze: true,
        callback: function(r) {
          frappe.msgprint(r.message || '✅ Accruals processed');
          listview.refresh();
        }
      });
    });
  }
};
