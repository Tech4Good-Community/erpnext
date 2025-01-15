// Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Customer Visit Frequency"] = {
	"filters": [
        {
            "fieldname": "customer",
            "label": __("Customer"),
            "fieldtype": "Link",
            "options": "Customer",
            "get_query": function() {
				return {
					"filters": {
						"customer_group": "Uttam Didi SHG"
					}
				};
			}
        },
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": get_start_of_current_year()
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": get_end_of_current_year()
        },
        {
            "fieldname": "center_name",
            "label": __("Center"),
            "fieldtype": "Link",
            "options": "Warehouse"
        }
    ]
};

function get_start_of_current_year() {
    const now = new Date();
    return new Date(now.getFullYear(), 0, 1);  // January 1st of current year
}

function get_end_of_current_year() {
    const now = new Date();
    return new Date(now.getFullYear(), 11, 31);  // December 31st of current year
}
