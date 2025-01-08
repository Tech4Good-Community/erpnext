// Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Post Sales Mean Self Income and Profit Report"] = {
	"filters": [
			{
				"fieldname": "customer",
				"label": __("Customer"),
				"fieldtype": "Link",
				"options": "Customer",
				"get_query": function() {
				return {
					"filters": {
						"customer_group": "Unnat Didi SHG"
					}
				};
			}
			},
			{
				"fieldname": "from_date",
				"label": __("From Date"),
				"fieldtype": "Date",
				//"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
			},
			{
				"fieldname": "to_date",
				"label": __("To Date"),
				"fieldtype": "Date",
				//"default": frappe.datetime.get_today(),
			},
			{
				"fieldname":"center_name",
				"label": __("Center"),
				"fieldtype": "Link",
				"options": "Warehouse",
			}
			
	]
};
