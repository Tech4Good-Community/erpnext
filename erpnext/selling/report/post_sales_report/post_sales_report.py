import frappe
from frappe import _
import datetime

def execute(filters=None):
    customer = filters.get("customer")
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    state = filters.get("state")
    block = filters.get("block")

    if customer:
        mean_monthly_income = get_mean_monthly_income(customer)
        columns, data = get_data_for_customer(customer, from_date, to_date, mean_monthly_income, state)
    else:
        columns, data = get_overall_data(from_date, to_date, state, block)

    # Sort data by the "date" field in ascending order
    data.sort(key=lambda x: x.get("date"))

    return columns, data

def get_data_for_customer(customer, from_date=None, to_date=None, mean_monthly_income=None, state=None):
    columns = get_columns()
    data = []

    # Fetch customers in the specific state
    state_customers = frappe.get_all(
        "Customer",
        filters={"customer_name": customer, "state": state},
        fields=["name"]
    )

    # Fetch all sales invoices for the customers within the date range
    filters = {"docstatus": 1, "customer_name": ["in", [cust.name for cust in state_customers]]}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]

    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer_name", "grand_total"]
    )

    # Iterate through sales invoices
    for sales_invoice in sales_invoices:
        sales_invoice_name = sales_invoice.name
        customer_name = sales_invoice.customer_name
        total_amount = sales_invoice.grand_total

        # Check if a record exists in Post Sales Tracker for the sales invoice
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters={"sales_invoice": sales_invoice_name},
            fields=["total_sales_amount", "date"]
        )

        if post_sales_data:
            # Extract date and calculate profit using total_sales_amount from Post Sales Tracker
            date = post_sales_data[0].date
            total_sales_amount = post_sales_data[0].total_sales_amount
            profit = total_sales_amount - total_amount

            data.append({
                "date": date,
                "sales_invoice": sales_invoice_name,
                "customer_name": customer_name,
                "total_amount": total_amount,
                "total_sales_amount": total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income
            })

    # Sort data by the "date" field in ascending order
    data.sort(key=lambda x: (x.get("date", datetime.date.min) or datetime.date.min))

    return columns, data

def get_overall_data(from_date=None, to_date=None, state=None, block = None):
    columns = get_columns()
    data = []

    # Fetch all sales invoices within the date range and state
    filters = {"docstatus": 1}
    if from_date and to_date:
        filters["posting_date"] = ["between", [from_date, to_date]]
    if state :
        # Fetch customers in the specific state
        state_customers = frappe.get_all(
            "Customer",
            filters={"state": state},
            fields=["name"]
        )
        filters["customer_name"] = ["in", [cust.name for cust in state_customers]]
    if block :
        state_customers = frappe.get_all(
            "Customer",
            filters = {"state": state, "block": block},
            fields = ["name"]  
        )
        filters["customer_name"] = ["in", [cust.name for cust in state_customers]]
    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer_name", "grand_total"]
    )

    # Iterate through sales invoices
    for sales_invoice in sales_invoices:
        sales_invoice_name = sales_invoice.name
        customer_name = sales_invoice.customer_name
        total_amount = sales_invoice.grand_total

        # Check if a record exists in Post Sales Tracker for the sales invoice
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters={"sales_invoice": sales_invoice_name},
            fields=["total_sales_amount", "date"]
        )

        if post_sales_data:
            # Extract date and calculate profit using total_sales_amount from Post Sales Tracker
            date = post_sales_data[0].date
            total_sales_amount = post_sales_data[0].total_sales_amount
            profit = total_sales_amount - total_amount

            # Fetch mean monthly income for the respective customer
            mean_monthly_income = get_mean_monthly_income(customer_name)

            data.append({
                "date": date,
                "sales_invoice": sales_invoice_name,
                "customer_name": customer_name,
                "total_amount": total_amount,
                "total_sales_amount": total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income
            })

    # Sort data by the "date" field in ascending order
    data.sort(key=lambda x: (x.get("date", datetime.date.min) or datetime.date.min))

    return columns, data

def get_mean_monthly_income(customer):
    # Fetch mean monthly income for the respective customer
    mean_monthly_income = frappe.get_value("Customer", customer, "mean_monthly_income")
    return mean_monthly_income

def get_columns():
    return [
        {"label": _("Posting Date"), "fieldname": "date", "fieldtype": "Date", "width": 120},
        {"label": _("Sales Invoice"), "fieldname": "sales_invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 120},
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Data", "width": 120},
        {"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 120},
        {"label": _("Total Sales Amount"), "fieldname": "total_sales_amount", "fieldtype": "Currency", "width": 120},
        {"label": _("Profit"), "fieldname": "profit", "fieldtype": "Currency", "width": 120},
        #{"label": _("Mean Monthly Income"), "fieldname": "mean_monthly_income", "fieldtype": "Currency", "width": 120}
    ]
