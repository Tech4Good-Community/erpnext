import frappe
from frappe import _
from frappe.utils import nowdate

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Link", "options": "Customer", "width": 120},
        {"label": _("Mean Monthly Income"), "fieldname": "mean_monthly_income", "fieldtype": "Currency", "width": 120},
        {"label": _("Total Amount Paid"), "fieldname": "total_amount_paid", "fieldtype": "Currency", "width": 120},
        {"label": _("Total Sales Amount"), "fieldname": "total_sales_amount", "fieldtype": "Currency", "width": 120},
        {"label": _("Overall Profit"), "fieldname": "overall_profit", "fieldtype": "Currency", "width": 120},
        {"label": _("Additional Amount Made"), "fieldname": "additional_amount_made", "fieldtype": "Currency", "width": 120},
        {"label": _("Improvement in Self Income"), "fieldname": "improvement_in_self_income", "fieldtype": "Percent", "width": 120}
    ]

def get_data(filters):
    from_date = filters.get("from_date") or nowdate()
    to_date = filters.get("to_date") or nowdate()

    data = []
    customers = frappe.get_all("Customer", filters={"disabled": 0})

    for customer in customers:
        mean_monthly_income = float(frappe.get_value("Customer", customer.name, "mean_monthly_income")) or 0
        
        post_sales_data = get_post_sales_data(customer.name, from_date, to_date)

        if post_sales_data:
            total_amount_paid = sum(doc.total_amount_paid for doc in post_sales_data)
            total_sales_amount = sum(doc.total_sales_amount for doc in post_sales_data)
            overall_profit = total_sales_amount - total_amount_paid

            additional_amount_made = mean_monthly_income + overall_profit
            if mean_monthly_income != 0:
                improvement_in_self_income = (overall_profit / mean_monthly_income) * 100 if mean_monthly_income != 0 else 0
            else:
                improvement_in_self_income = 100
            data.append({
                "customer_name": customer.name,
                "mean_monthly_income": mean_monthly_income,
                "total_amount_paid": total_amount_paid,
                "total_sales_amount": total_sales_amount,
                "overall_profit": overall_profit,
                "additional_amount_made": additional_amount_made,
                "improvement_in_self_income": improvement_in_self_income
            })

    return data



def get_post_sales_data(customer, from_date, to_date):
    return frappe.get_all(
        "Post Sales Tracker",
        filters={
            "customer_name": customer,
            "date": ["between", [from_date, to_date]]
        },
        fields=["total_amount_paid", "total_sales_amount"]
    )
