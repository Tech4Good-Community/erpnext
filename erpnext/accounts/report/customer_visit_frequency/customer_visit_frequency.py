# your_app/your_module/report/customer_visit_frequency/customer_visit_frequency.py
from __future__ import unicode_literals
import frappe
from frappe import _
import datetime

def execute(filters=None):
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    print(f"From Date: {from_date}, To Date: {to_date}")

    if filters.get("customer"):
        data = get_customer_visit_frequency(filters["customer"], from_date, to_date)
    else:
        # Fetch distinct customers
        customers = frappe.get_all("Sales Invoice", filters={"posting_date": ["between", [from_date, to_date]]},
                                   distinct=True, fields=["customer"])

        print(f"Distinct Customers: {customers}")

        # Loop through each customer to gather information
        data = []
        for customer in customers:
            customer_data = get_customer_visit_frequency(customer.get("customer"), from_date, to_date)
            data.extend(customer_data)

    columns = [
        {"fieldname": "customer", "label": _("Customer"), "fieldtype": "Link", "options": "Customer", "width": 120},
        {"fieldname": "frequency", "label": _("Days taken to visit again (Days)"), "fieldtype": "Int", "width": 150},
        {"fieldname": "frequency_status", "label": _("Frequency Status"), "fieldtype": "Data", "width": 180},
        {"fieldname": "total_visits", "label": _("Total Visits"), "fieldtype": "Int", "width": 150}
        # Add other columns as needed
    ]

    return columns, data

def get_customer_visit_frequency(customer, from_date, to_date):
    # Fetch Sales Invoices for the given customer and date range
    invoices = frappe.get_all(
        "Sales Invoice",
        filters={"customer": customer, "posting_date": ["between", [from_date, to_date]]},
        fields=["distinct posting_date"]
    )

    

    # Check if there are invoices for the customer
    if invoices:
        # If there is only one invoice, set the frequency as "Visited Only Once" and status as "Visited Once"
        if len(invoices) == 1:
            return [{"customer": customer, "frquency": _("Visited Only Once"), "frequency_status": _("Visited Only Once"), "total_visits":len(invoices)}]

        # If there are exactly two invoices, set the frequency to the difference in the numerics and status as "Visited Twice"
        if len(invoices) == 2:
            numeric_values = get_numeric_values(invoices)
            frequency = numeric_values[0] - numeric_values[1]
            return [{"customer": customer, "frequency": frequency, "frequency_status": _("Visited Only Twice"), "total_visits":len(invoices)}]

        # If there are more than two invoices, set the frequency status based on the number of intervals
        status = get_frequency_status(len(invoices))

        # Sort invoices based on posting date in ascending order
        sorted_invoices = sorted(invoices, key=lambda x: x.get("posting_date"))

        # Convert the list of invoices into numerics representing days from the start of the year
        numeric_values = get_numeric_values(sorted_invoices)

        # Calculate the total days between consecutive invoices
        total_days = sum([numeric_values[i + 1] - numeric_values[i] for i in range(len(numeric_values) - 1)])

        # Calculate the average frequency based on the total days and number of intervals
        average_frequency = total_days / (len(numeric_values) - 1)
        return [{"customer": customer, "frequency": average_frequency, "frequency_status": status, "total_visits":len(invoices)}]

    # If no invoices, categorize as "Inactive"
    return [{"customer": customer, "frequency": _("Inactive"), "frequency_status": _("Inactive"), "total_visits":len(invoices)}]

def get_frequency_status(count):
    # Set frequency status based on the number of intervals
    if 2 <= count <= 5:
        return "2 to 5 days"
    elif count > 5 and count < 10:
        return "6 to 10 days"
    else:
        return _("Inactive")

def get_numeric_values(invoices):
    # Convert the list of invoices into numerics representing days from the start of the year
    start_of_year = datetime.datetime.strptime("2024-01-01", "%Y-%m-%d").date()

    numeric_values = [(invoice["posting_date"] - start_of_year).days for invoice in invoices]

    return numeric_values
