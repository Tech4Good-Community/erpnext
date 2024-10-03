// Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Customer Visit Frequency"] = {
	"filters": [
        {
            "fieldname": "customer",
            "label": __("Customer"),
            "fieldtype": "Link",
            "options": "Customer"
        },
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "reqd": 1
        },
        {
            "fieldname":"center_name",
            "label": __("Center"),
            "fieldtype":"Link",
            "options": "Warehouse",
        }
    ],
    "formatter": function (value, row, column, data, default_formatter) {
        if (column.fieldname === 'average_frequency') {
            // You can customize the display of the average frequency field if needed
            value = `<b>${value}</b> days`;
        }
        return default_formatter(value, row, column, data);
    },
    "onload": function (report) {
        // Add any additional initialization logic here
    },
    "script": function (report) {
        frappe.call({
            method: "your_app.your_module.get_customer_visit_frequency",
            args: {
                customer: report.get_filter_value('customer'),
                from_date: report.get_filter_value('from_date'),
                to_date: report.get_filter_value('to_date')
            },
            callback: function (r) {
                if (r.message) {
                    // Populate the report data with the result
                    report.report_data = r.message;
                    report.refresh();
                }
            }
        });
    }
};