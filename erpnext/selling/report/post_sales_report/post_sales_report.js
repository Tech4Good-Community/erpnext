frappe.query_reports["Post Sales Report"] = {
    "filters": [
        {
            "fieldname": "customer",
            "label": __("Uttam Didi Name"),
            "fieldtype": "Link",
            "options": "Customer",
            "get_query": function () {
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
            //"reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            //"reqd": 1
        },
        {
            "fieldname":"center_name",
            "label": __("Center"),
            "fieldtype":"Link",
            "options": "Warehouse",
        }
        
        // Additional Filters
    ]
};

