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
        {"label": _("Unnati Impacted Monthly Income"), "fieldname": "unnati_impacted_monthly_income", "fieldtype": "Currency", "width": 120},
        {"label": _("Improvement in Self Income"), "fieldname": "improvement_in_self_income", "fieldtype": "Percent", "width": 120},
        {"label": _("Purchase Frequency Category"), "fieldname": "total_sales_category", "fieldtype": "Data", "width": 120},
        {"label": _("Improvement Category"), "fieldname": "improvement_category", "fieldtype": "Data", "width": 120},
        {"label":_("Average Amount Paid"), "fieldname": "average_paid_amount", "fieldtype":"Currency", "width":120},
        {"label":_("Average Sales Amount"), "fieldname": "average_sales_amount", "fieldtype":"Currency", "width":120}
    ]

def get_data(filters):
    from_date = filters.get("from_date") or nowdate()
    to_date = filters.get("to_date") or nowdate()
    customer = filters.get("customer")

    data = []
    if customer:
        customers = frappe.get_all("Customer", filters={"name": customer, "customer_group": "Unnati Didi SHG"})
    else:
        # If the customer filter is not provided, fetch data for all customers
        customers = frappe.get_all("Customer", filters={"customer_group": "Unnati Didi SHG"})

    for customer in customers:
        mean_monthly_income = float(frappe.get_value("Customer", customer.name, "mean_monthly_income"))
        post_sales_data = get_post_sales_data(customer.name, from_date, to_date)
        print(post_sales_data)
        if post_sales_data:
            total_amount_paid = sum(doc.total_amount_paid for doc in post_sales_data)
            total_count = len(post_sales_data)
            if total_count > 0:
                 average_paid_amount = total_amount_paid / total_count
            else:
                average_paid_amount = 0
            total_sales_amount = sum(doc.total_sales_amount for doc in post_sales_data)
            if total_count > 0:
                 average_sales_amount = total_sales_amount / total_count
            else:
                average_paid_amount = 0
            overall_profit = total_sales_amount - total_amount_paid

            additional_amount_made = mean_monthly_income + overall_profit
            if mean_monthly_income != 0:
                improvement_in_self_income = (overall_profit / mean_monthly_income) * 100 if mean_monthly_income != 0 else 0
            else:
                improvement_in_self_income = 100
            
            # Categorize customers based on improvement in self income
            improvement_category = categorize_improvement(improvement_in_self_income)
            total_sales_category = categorize_total_sales(total_sales_amount)
            
            data.append({
                "customer_name": customer.name,
                "mean_monthly_income": mean_monthly_income,
                "total_amount_paid": total_amount_paid,
                "total_sales_amount": total_sales_amount,
                "overall_profit": overall_profit,
                "unnati_impacted_monthly_income": additional_amount_made,
                "improvement_in_self_income": improvement_in_self_income,
                "improvement_category": improvement_category,
                "total_sales_category": total_sales_category,
                "average_paid_amount": average_paid_amount,
                "average_sales_amount": average_sales_amount
            })

    return data

def get_post_sales_data(customer, from_date, to_date):
    post_sales_data = frappe.get_all(
        "Post Sales Tracker",
        filters={
            "customer_name": customer,
            "date": ["between", [from_date, to_date]]
        },
        fields=["total_amount_paid", "total_sales_amount"]
    )
    if post_sales_data != None:
        return post_sales_data
    else:
        return False 

def categorize_improvement(improvement_percentage):
    if 0 <= improvement_percentage <= 25:
        return "0-25%"
    elif 26 <= improvement_percentage <= 50:
        return "26-50%"
    elif 51 <= improvement_percentage <= 75:
        return "51-75%"
    elif 76 <= improvement_percentage <= 100:
        return "76-100%"
    else:
        return ">100%"

def categorize_total_sales(total_sales_amount):
    if 0 <= total_sales_amount <= 2500:
        return "<2500"
    elif 2501 <= total_sales_amount <= 5000:
        return "2500 - 5000"
    elif 5001 <= total_sales_amount <= 10000:
        return "5000 to 10000"
    elif total_sales_amount > 10000:
        return ">10000"