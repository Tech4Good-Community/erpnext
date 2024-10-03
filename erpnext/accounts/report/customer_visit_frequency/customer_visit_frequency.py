from __future__ import unicode_literals
import frappe
from frappe import _
import datetime

def execute(filters=None):
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    if filters.get("customer"):
        data = get_customer_visit_frequency(filters["customer"], from_date, to_date)
    else:
        # Fetch distinct customers
        customers = frappe.get_all(
            "Sales Invoice", 
            filters={"posting_date": ["between", [from_date, to_date]]},
            distinct=True, 
            fields=["customer"]
        )

        data = []
        for customer in customers:
            customer_data = get_customer_visit_frequency(customer.get("customer"), from_date, to_date)
            data.extend(customer_data)

    columns = [
        {"fieldname": "customer", "label": _("Customer"), "fieldtype": "Link", "options": "Customer", "width": 120},
        {"fieldname": "center_name", "label": _("Center"), "fieldtype": "Link", "options": "Warehouse", "width": 150},
        {"fieldname": "frequency", "label": _("Days since last visit"), "fieldtype": "Int", "width": 150},
        {"fieldname": "frequency_status", "label": _("Frequency Status"), "fieldtype": "Data", "width": 180},
        {"fieldname": "total_visits", "label": _("Total Visits"), "fieldtype": "Int", "width": 150}
    ]

    return columns, data

def get_customer_visit_frequency(customer, from_date, to_date):
    # Fetch Sales Invoices for the given customer and date range
    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer, "posting_date": ["between", [from_date, to_date]]},
        fields=["posting_date", "center_name"]
    )

    # Check if there are invoices for the customer
    if invoices:
        center_name = invoices[0].get("center_name") if invoices else None

        # If there is only one invoice, set the frequency as "Visited Only Once"
        if len(invoices) == 1:
            return [{
                "customer": customer, 
                "center_name": center_name,
                "frequency": _("Visited Only Once"), 
                "frequency_status": _("Visited Only Once"), 
                "total_visits": len(invoices)
            }]

        # If there are exactly two invoices, calculate the difference between them
        if len(invoices) == 2:
            numeric_values = get_numeric_values(invoices)
            frequency = abs(numeric_values[0] - numeric_values[1])
            return [{
                "customer": customer, 
                "center_name": center_name,
                "frequency": frequency, 
                "frequency_status": _("Visited Only Twice"), 
                "total_visits": len(invoices)
            }]

        # If there are more than two invoices, calculate the frequency and status
        status = get_frequency_status(len(invoices))

        # Sort invoices based on posting date in ascending order
        sorted_invoices = sorted(invoices, key=lambda x: x.get("posting_date"))

        # Convert the list of invoices into numeric values (days from start of year)
        numeric_values = get_numeric_values(sorted_invoices)

        # Calculate the total days between consecutive invoices
        total_days = sum([numeric_values[i + 1] - numeric_values[i] for i in range(len(numeric_values) - 1)])

        # Calculate the average frequency (days between visits)
        average_frequency = total_days / (len(numeric_values) - 1)
        return [{
            "customer": customer, 
            "center_name": center_name,
            "frequency": average_frequency, 
            "frequency_status": status, 
            "total_visits": len(invoices)
        }]

    # If no invoices, categorize as "Inactive"
    return [{
        "customer": customer, 
        "center_name": None,
        "frequency": _("Inactive"), 
        "frequency_status": _("Inactive"), 
        "total_visits": 0
    }]

def get_frequency_status(count):
    if 2 <= count <= 5:
        return _("2 to 5 days")
    elif 6 <= count <= 10:
        return _("6 to 10 days")
    else:
        return _("Inactive")

def get_numeric_values(invoices):
    start_of_year = datetime.datetime.strptime("2024-01-01", "%Y-%m-%d").date()

    # Convert posting_date to number of days since the start of the year
    numeric_values = [(invoice["posting_date"] - start_of_year).days for invoice in invoices]

    return numeric_values
