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

    data.sort(key=lambda x: x.get("date", datetime.date.min))  # Safely sort by date
    return columns, data

def get_data_for_customer(customer, from_date=None, to_date=None, mean_monthly_income=None, center_name=None):
    columns = get_columns()
    data = []

    # Fetch customers by name and optional center
    customer_filters = {"name": customer}
    if center_name:
        customer_filters["center_name"] = center_name

    center_customers = frappe.get_all(
        "Customer",
        filters=customer_filters,
        fields=["name"]
    )

    if not center_customers:
        return columns, []

    filters = {
        "docstatus": 1,
        "customer": ["in", [cust.name for cust in center_customers]]
    }

    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer", "grand_total"]
    )

    for si in sales_invoices:
        # Now apply date filters to Post Sales Tracker
        post_sales_filters = {
            "sales_invoice": si.name,
            "docstatus": 1
        }
        
        if from_date and to_date:
            post_sales_filters["date"] = ["between", [from_date, to_date]]
        elif from_date:
            post_sales_filters["date"] = [">=", from_date]
        elif to_date:
            post_sales_filters["date"] = ["<=", to_date]
        
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters=post_sales_filters,
            fields=["total_sales_amount", "date", "center_name"]
        )

        if post_sales_data:
            entry = post_sales_data[0]
            profit = entry.total_sales_amount - si.grand_total
            data.append({
                "date": entry.date,
                "sales_invoice": si.name,
                "customer_name": si.customer,
                "total_amount": si.grand_total,
                "total_sales_amount": entry.total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income,
                "center_name": entry.center_name
            })

    return columns, data

def get_overall_data(from_date=None, to_date=None, center_name=None):
    columns = get_columns()
    data = []

    filters = {"docstatus": 1}

    sales_invoices = frappe.get_all(
        "Sales Invoice",
        filters=filters,
        fields=["name", "customer", "grand_total"]
    )

    for si in sales_invoices:
        # Now apply date filters to Post Sales Tracker
        post_sales_filters = {
            "sales_invoice": si.name,
            "docstatus": 1
        }
        
        if from_date and to_date:
            post_sales_filters["date"] = ["between", [from_date, to_date]]
        elif from_date:
            post_sales_filters["date"] = [">=", from_date]
        elif to_date:
            post_sales_filters["date"] = ["<=", to_date]
        
        post_sales_data = frappe.get_all(
            "Post Sales Tracker",
            filters=post_sales_filters,
            fields=["total_sales_amount", "date", "center_name"]
        )

        if post_sales_data:
            entry = post_sales_data[0]
            profit = entry.total_sales_amount - si.grand_total
            mean_monthly_income = get_mean_monthly_income(si.customer)
            data.append({
                "date": entry.date,
                "sales_invoice": si.name,
                "customer_name": si.customer,
                "total_amount": si.grand_total,
                "total_sales_amount": entry.total_sales_amount,
                "profit": profit,
                "mean_monthly_income": mean_monthly_income,
                "center_name": entry.center_name
            })

    return columns, data

def get_mean_monthly_income(customer):
    return frappe.get_value("Customer", customer, "mean_monthly_income") or 0

def get_columns():
    return [
        {"label": _("Posting Date"), "fieldname": "date", "fieldtype": "Date", "width": 150},
        {"label": _("Sales Invoice"), "fieldname": "sales_invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 180},
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Data", "width": 200},
        {"label": _("Center Name"), "fieldname": "center_name", "fieldtype": "Link", "options": "Warehouse", "width": 180},
        {"label": _("Total Amount"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 150},
        {"label": _("Total Sales Amount"), "fieldname": "total_sales_amount", "fieldtype": "Currency", "width": 180},
        {"label": _("Profit"), "fieldname": "profit", "fieldtype": "Currency", "width": 150},
        {"label": _("Mean Monthly Income"), "fieldname": "mean_monthly_income", "fieldtype": "Currency", "width": 180}
    ]
