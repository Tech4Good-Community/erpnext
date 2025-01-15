import frappe
from frappe import _
import datetime

def execute(filters=None):
    # Initialize filters if None
    if not filters:
        filters = {}

    # Fetch the date range from the filters
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    center_filter = filters.get("center_name")  # Assuming center filter is part of the filters

    # Fetch all customer data including the center_name
    customer_filter_conditions = {}
    
    if center_filter:
        customer_filter_conditions["center_name"] = center_filter  # Apply center filter if specified

    customers = frappe.get_all(
        "Customer",
        fields=["name", "center_name"],
        filters=customer_filter_conditions  # Apply the filter condition for center_name
    )

    # Store all customer data in a list
    data = []
    for customer in customers:
        customer_data = get_customer_visit_frequency(customer["name"], customer["center_name"], from_date, to_date)
        data.extend(customer_data)

    # Apply customer filter if specified
    if filters.get("customer"):
        data = [d for d in data if d["customer"] == filters["customer"]]

    # Define report columns
    columns = [
        {"fieldname": "customer", "label": _("Customer"), "fieldtype": "Link", "options": "Customer", "width": 300},
        {"fieldname": "center_name", "label": _("Center"), "fieldtype": "Link", "options": "Warehouse", "width": 300},
        {"fieldname": "frequency", "label": _("Days since last visit"), "fieldtype": "Int", "width": 300},
        {"fieldname": "frequency_status", "label": _("Frequency Status"), "fieldtype": "Data", "width": 300},
        {"fieldname": "total_visits", "label": _("Total Visits"), "fieldtype": "Int", "width": 300}
    ]

    return columns, data


def get_customer_visit_frequency(customer, center_name, from_date, to_date):
    # Fetch Sales Invoices for the given customer and date range
    filters = {"customer": customer}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
        
    invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["posting_date"],
        order_by="posting_date"
    )

    # Check if there are invoices for the customer
    if invoices:
        total_visits = len(invoices)

        # If there is only one invoice
        if total_visits == 1:
            last_visit = invoices[0].get("posting_date")
            days_since_last_visit = (datetime.datetime.now().date() - last_visit).days
            return [{
                "customer": customer, 
                "center_name": center_name,  # Use passed center_name
                "frequency": days_since_last_visit,  # Days since the last visit
                "frequency_status": _("Visited Once"), 
                "total_visits": total_visits
            }]

        # If there are multiple invoices
        sorted_invoices = invoices[-2:]  # Only the last 2 invoices
        last_two_dates = [invoice.get("posting_date") for invoice in sorted_invoices]

        # Calculate days between the last 2 invoices
        days_between_visits = (last_two_dates[1] - last_two_dates[0]).days

        # Frequency status
        status = get_frequency_status(days_between_visits)

        return [{
            "customer": customer, 
            "center_name": center_name,  # Use passed center_name
            "frequency": days_between_visits, 
            "frequency_status": status, 
            "total_visits": total_visits
        }]

    # If no invoices, categorize as "Inactive", but still fetch center_name
    return [{
        "customer": customer, 
        "center_name": center_name,  # Use passed center_name
        "frequency": _("Inactive"), 
        "frequency_status": _("Inactive"), 
        "total_visits": 0
    }]


def get_frequency_status(days_between_visits):
    if days_between_visits <= 5:
        return _("2 to 5 days")
    elif 6 <= days_between_visits <= 10:
        return _("6 to 10 days")
    elif days_between_visits > 10:
        return _("More than 10 days")
    else:
        return _("Inactive")
