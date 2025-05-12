import frappe
from frappe import _

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": _("Customer Name"), "fieldname": "customer_name", "fieldtype": "Link", "options": "Customer", "width": 180},
        {"label": _("Mean Monthly Income"), "fieldname": "mean_monthly_income", "fieldtype": "Currency", "width": 180},
        {"label": _("Total Amount Paid"), "fieldname": "total_amount_paid", "fieldtype": "Currency", "width": 180},
        {"label": _("Center Name"), "fieldname": "center_name", "fieldtype": "Link", "options": "Warehouse", "width": 200},
        {"label": _("Total Sales Amount"), "fieldname": "total_sales_amount", "fieldtype": "Currency", "width": 180},
        {"label": _("Overall Profit"), "fieldname": "overall_profit", "fieldtype": "Currency", "width": 180},
        {"label": _("Unnat Impacted Monthly Income"), "fieldname": "unnat_impacted_monthly_income", "fieldtype": "Currency", "width": 200},
        {"label": _("Improvement in Self Income"), "fieldname": "improvement_in_self_income", "fieldtype": "Percent", "width": 200},
        {"label": _("Purchase Frequency Category"), "fieldname": "total_sales_category", "fieldtype": "Data", "width": 220},
        {"label": _("Improvement Category"), "fieldname": "improvement_category", "fieldtype": "Data", "width": 220},
        {"label": _("Average Amount Paid"), "fieldname": "average_paid_amount", "fieldtype": "Currency", "width": 180},
        {"label": _("Average Sales Amount"), "fieldname": "average_sales_amount", "fieldtype": "Currency", "width": 180}
    ]

def get_data(filters):
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    customer = filters.get("customer")
    center_name = filters.get("center_name")  # Get center name from filters

    data = []

    # Fetch data for customers based on the customer filter
    customer_filters = {"customer_group": "Unnat Didi SHG"}
    if customer:
        customer_filters["name"] = customer
    if center_name:
        customer_filters["center_name"] = center_name  # Filter by the selected center

    customers = frappe.get_all("Customer", filters=customer_filters)

    for customer in customers:
        # Fetch and ensure mean_monthly_income is treated as a float
        mean_monthly_income = float(frappe.get_value("Customer", customer.name, "mean_monthly_income") or 0)

        post_sales_data = get_post_sales_data(customer.name, from_date, to_date, center_name)

        if post_sales_data:
            total_amount_paid = sum(float(doc['total_amount_paid']) for doc in post_sales_data)
            total_sales_amount = sum(float(doc['total_sales_amount']) for doc in post_sales_data)
            total_count = len(post_sales_data)
            average_paid_amount = total_amount_paid / total_count if total_count > 0 else 0
            average_sales_amount = total_sales_amount / total_count if total_count > 0 else 0

            # Ensure overall_profit is treated as a float
            overall_profit = float(total_sales_amount - total_amount_paid)

            # Safely calculate additional_amount_made
            additional_amount_made = float(mean_monthly_income) + float(overall_profit)

            improvement_in_self_income = (overall_profit / mean_monthly_income) * 100 if mean_monthly_income != 0 else (overall_profit)

            improvement_category = categorize_improvement(improvement_in_self_income)
            total_sales_category = categorize_total_sales(total_sales_amount)

            # Append the data for each customer
            data.append({
                "customer_name": customer.name,
                "center_name": center_name or post_sales_data[0].get("center_name"),  # Get from data or filter
                "mean_monthly_income": mean_monthly_income,
                "total_amount_paid": total_amount_paid,
                "total_sales_amount": total_sales_amount,
                "overall_profit": overall_profit,
                "unnat_impacted_monthly_income": additional_amount_made,
                "improvement_in_self_income": improvement_in_self_income,
                "improvement_category": improvement_category,
                "total_sales_category": total_sales_category,
                "average_paid_amount": average_paid_amount,
                "average_sales_amount": average_sales_amount
            })

    return data

def get_post_sales_data(customer, from_date, to_date, center_name):
    filters = {
        "customer_name": customer
    }
    if center_name:
        filters["center_name"] = center_name  # Filter by the selected center
    if from_date and to_date:
        filters["date"] = ["between", [from_date, to_date]]

    post_sales_data = frappe.get_all(
        "Post Sales Tracker",
        filters=filters,
        fields=["total_amount_paid", "total_sales_amount", "center_name"]
    )

    return post_sales_data if post_sales_data else False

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
