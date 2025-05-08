// Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt



// your_app/your_app/doctype/post_sales_tracker/post_sales_tracker.js
frappe.ui.form.on('Post Sales Tracker', {
    onload: function(frm) {
        frappe.call({
            method: 'erpnext.selling.doctype.post_sales_tracker.post_sales_tracker.get_sales_invoices',
            callback: function(r) {
                if (r.message) {
                    let allowed_invoices = r.message.map(row => row.name);
                    frm.set_query('sales_invoice', () => {
                        return {
                            filters: {
                                name: ['in', allowed_invoices]
                            }
                        };
                    });
                }
            }
        });
    },
    sales_invoice: function(frm) {
        var sales_invoice = frm.doc.sales_invoice;
        var percentage_of_profit_made = frm.doc.percentage_of_profit_made

        if (sales_invoice) {
            frappe.call({
                method: 'erpnext.selling.doctype.post_sales_tracker.post_sales_tracker.get_sales_invoice_items',
                args: {
                    doc: frm.doc,
                    sales_invoice: sales_invoice,
                    percentage_of_profit_made: percentage_of_profit_made
                },
                callback: function(response) {
                    if (response.message) {

                        // Add new items to the child table
                        $.each(response.message[0], function(index, item) {
                            var row = frappe.model.add_child(frm.doc, 'Post Sales Tracker Item', 'items');
                            frappe.model.set_value(row.doctype, row.name, 'item_code', item.item_code);
                            frappe.model.set_value(row.doctype, row.name, 'item_name', item.item_name);
                            frappe.model.set_value(row.doctype, row.name, 'quantity', item.quantity);
                            
                            // Add other fields as needed
                        });

                        frm.doc.total_sales_amount = response.message[1]

                        // Refresh the form fields
                        frm.refresh_fields();
                    }
                }
                
            });
        }
    }
    
});
frappe.ui.form.on("Post Sales Tracker", {
    percentage_of_profit_made: function(frm) {
        var percentage_of_profit_made = frm.doc.percentage_of_profit_made;
        var sales_invoice = frm.doc.sales_invoice;

        if (percentage_of_profit_made && sales_invoice) {
            frappe.call({
                method: 'erpnext.selling.doctype.post_sales_tracker.post_sales_tracker.get_sales_amount',
                args: {
                    doc: frm.doc,
                    sales_invoice: sales_invoice,
                    percentage_of_profit_made: percentage_of_profit_made
                },
                callback: function(response) {
                    if (response.message) {
                        frm.doc.total_sales_amount = response.message;
                        frm.refresh_field('total_sales_amount');
                    }
                }
            });
        }
    }
});










frappe.ui.form.on('Post Sales Tracker', {
    sales_amount: function(frm) {
        // Get the checkbox value
        var edit_total_amount = frm.doc.sales_amount;

        // Set the read-only property of the editable field based on the checkbox value
        frm.set_df_property('Total Sales Amount', 'read_only', !edit_total_amount);
    }
});




