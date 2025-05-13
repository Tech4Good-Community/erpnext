// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.ui.form.on("Post Sales Tracker Settings", {
    generate_post_sales_tracker: function(frm) {
        frappe.call({
            method: "erpnext.autogenerate_post_sales_tracker.backfill_post_sales_tracker",
            callback: function(r) {
                if (r.message) {
                    frappe.show_alert({
                        message: __('Post Sales Tracker Backfill Completed'),
                        indicator: 'green'
                    });
                }
            },
            error: function(err) {
                frappe.msgprint(__('Failed to backfill Post Sales Tracker.'));
                console.error("Post Sales Tracker Backfill Error:", err);
            }
        });
    }
});
