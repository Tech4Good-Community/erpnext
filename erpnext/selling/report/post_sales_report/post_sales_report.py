import frappe
from frappe import _
import datetime

def execute(filters=None):
    customer = filters.get("customer")
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    center_name = filters.get("center_name")

    if customer:
        mean_monthly_income = get_mean_monthly_income(customer)
        columns, data = get_data_for_customer(customer, from_date, to_date, mean_monthly_income, center_name)
    else:
        columns, data = get_overall_data(from_date, to_date, center_name)

    data.sort(key=lambda x: x.get("date", datetime.date.min))  # Handle missing dates safely

    return columns, data

def get_data_for_customer(customer, from_date=None, to_date=None, mean_monthly_income=None, center_name=None):
    columns = get_columns()
    data = []

    # Fetch customers in the specific center
    center_customers = frappe.get_all(
        "Customer",
        filters={"customer_name": customer, "center_name": center_name},
        fields=["name"]
    )

    # Fetch all sales invoices for the customers within the date range
    filters = {"docstatus": 1, "customer": ["in", [cust.name for cust in center_customers]]}  # Corrected "customer_name" to "customer"
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]

    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer", "grand_total"]
    )

    # Iterate through sales invoices
    for sales_invoice in sales_invoices:
        sales_invoice_name = sales_invoice.name
        customer_name = sales_invoice.customer
        total_amount = sales_invoice.grand_total

        # Check if a record exists in Post Sales Tracker for the sales invoice
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters={"sales_invoice": sales_invoice_name, "center_name": center_name},
            fields=["total_sales_amount", "date", "center_name"]
        )

        if post_sales_data:
            date = post_sales_data[0].date
            total_sales_amount = post_sales_data[0].total_sales_amount
            profit = total_sales_amount - total_amount
            center_name = post_sales_data[0].center_name
            data.append({
                "date": date,
                "sales_invoice": sales_invoice_name,
                "customer_name": customer_name,
                "total_amount": total_amount,
                "total_sales_amount": total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income,
                "center_name": center_name
            })

    # Sort data by the "date" field in ascending order
    data.sort(key=lambda x: (x.get("date", datetime.date.min)))

    return columns, data

def get_overall_data(from_date=None, to_date=None, center_name=None):
    columns = get_columns()
    data = []

    # Fetch all sales invoices within the date range and center_name filter
    filters = {"docstatus": 1}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    
    # Apply filter for center_name if present
    if center_name:
        center_customers = frappe.get_all(
            "Customer",
            filters={"center_name": center_name},
            fields=["name"]
        )
        filters["customer"] = ["in", [cust.name for cust in center_customers]]

    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer", "grand_total", "center_name"]
    )

    # Iterate through sales invoices
    for sales_invoice in sales_invoices:
        sales_invoice_name = sales_invoice.name
        customer_name = sales_invoice.customer
        total_amount = sales_invoice.grand_total
        center_name = sales_invoice.center_name

        # Check if a record exists in Post Sales Tracker for the sales invoice
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters={"sales_invoice": sales_invoice_name, "center_name": center_name},
            fields=["total_sales_amount", "date", "center_name"]
        )

        if post_sales_data:
            date = post_sales_data[0].date
            total_sales_amount = post_sales_data[0].total_sales_amount
            profit = total_sales_amount - total_amount
            center_name = post_sales_data[0].center_name

            mean_monthly_income = get_mean_monthly_income(customer_name)

            data.append({
                "date": date,
                "sales_invoice": sales_invoice_name,
                "customer_name": customer_name,
                "total_amount": total_amount,
                "total_sales_amount": total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income,
                "center_name": center_name
            })

    data.sort(key=lambda x: (x.get("date", datetime.date.min)))

    return columns, data

def get_mean_monthly_income(customer):
    # Fetch mean monthly income for the respective customer
    mean_monthly_income = frappe.get_value("Customer", customer, "mean_monthly_income")
    return mean_monthly_income or 0  

def get_columns():
    return [
        {"label": _("Posting Date"), "fieldname": "date", "fieldtype": "Date", "width": 300},
        {"label": _("Sales Invoice"), "fieldname": "sales_invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 300},
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Data", "width": 300},
        {"label": _("Center Name"), "fieldname": "center_name", "fieldtype": "Link", "options": "Warehouse", "width": 300},
        {"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 300},
        {"label": _("Total Sales Amount"), "fieldname": "total_sales_amount", "fieldtype": "Currency", "width": 300},
        {"label": _("Profit"), "fieldname": "profit", "fieldtype": "Currency", "width": 300},
    ]

