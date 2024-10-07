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
            "fieldname" : "state",
            "label": __("State"),
            "fieldtype": "Select",
            "options": getUniqueStates(),
            "get_query": function () {
                return {
                    "filters": {
                        "state": "state"
                    }
                };
            }
        },
        {
            "fieldname":"block",
            "label": __("Block"),
            "fieldtype": "Select",
            "options": getUniqueblocks(),
            "get_query": function(){
                return{
                    "filters":{
                        "state": "state"
                    }
                };
            }

        }
        
        // Additional Filters
    ]
};

function getUniqueStates() {
    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            'doctype': 'Customer',
            'fields': ['state']
        },
        callback: function(response) {
            if (response.message) {
                var allStates = response.message.map(item => item.state);
                var uniqueStates = Array.from(new Set(allStates));
                updateFilterOptions(uniqueStates);
            } else {
                console.error('Error fetching unique states.');
            }
        }
    });
}

function getUniqueblocks(){
    frappe.call({
        method: 'frappe.client.get_list',
        args:{
            'doctype':'Customer',
            'fields':['block']
        },
        callback: function(response){
            if(response.message){
                var allblocks = response.message.map(item => item.block);
                var uniqueblocks = Array.from(new Set(allblocks));
                updateFilterOptionsforblocks(uniqueblocks);
            }
            else{
                console.error('Error fetching unique blocks.');
            }
        }
    });
}

function updateFilterOptions(states) {
    var filter = frappe.query_reports["Post Sales Report"].filters.find(filter => filter.fieldname === "state");
    filter.options = states;
}

function updateFilterOptionsforblocks(blocks){
    var filter = frappe.query_reports["Post Sales Report"].filters.find(filter => filter.fieldname === "block");
    filter.options = blocks;
}

