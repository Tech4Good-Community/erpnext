frappe.query_reports["Post Sales Report"] = {
    "filters": [
        {
            "fieldname": "customer",
            "label": __("Unnat Didi Name"),
            "fieldtype": "Link",
            "options": "Customer",
            "get_query": function () {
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
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "reqd": 1
        },
        {
            "fieldname": "state",
            "label": __("State"),
            "fieldtype": "Select",
            "options": getUniqueStates(),
        },
        {
            "fieldname": "block",
            "label": __("Block"),
            "fieldtype": "Data",
            "get_query": function () {
                return {
                    "filters": {
                        "block": "block"
                    }
                };
            }
        },
        // Additional Filters
    ]
};

function getUniqueStates() {
    // Fetch unique values of 'state' field from 'Post Sales Tracker'
    var uniqueStates = null;

    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            'doctype': 'Post Sales Tracker',
            'field': 'state',
            'distinct': 1
        },
        async: false,
        callback: function (response) {
			console.log(response)
            // Extract states from the response
            uniqueStates = response.message;
        }
    });

    return uniqueStates;
}
