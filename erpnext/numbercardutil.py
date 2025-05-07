import frappe
from datetime import datetime, timedelta

@frappe.whitelist()
def improvement_in_self_income():
    to_date = datetime.today().date()
    from_date = to_date - timedelta(days=30)

    from_date = from_date.strftime("%Y-%m-%d")
    to_date = to_date.strftime("%Y-%m-%d")

    customers = frappe.get_all("Customer", filters={"customer_group": "Uttam Didi SHG"})

    improvement_values = []

    for customer in customers:
        customer_name = customer.name
        mean_monthly_income = float(frappe.get_value("Customer", customer_name, "mean_monthly_income") or 0)

        if mean_monthly_income == 0:
            continue  # Skip if no baseline income to compare with

        post_sales = frappe.get_all(
            "Post Sales Tracker",
            filters={
                "customer_name": customer_name,
                "date": ["between", [from_date, to_date]],
                "docstatus": 1
            },
            fields=["total_amount_paid", "total_sales_amount"]
        )

        if not post_sales:
            continue

        total_amount_paid = sum(float(d["total_amount_paid"]) for d in post_sales)
        total_sales_amount = sum(float(d["total_sales_amount"]) for d in post_sales)
        overall_profit = total_sales_amount - total_amount_paid

        # Individual improvement %
        improvement = (overall_profit / mean_monthly_income) * 100
        improvement_values.append(improvement)

    average_improvement = sum(improvement_values) / len(improvement_values) if improvement_values else 0

    return {
        "value": round(average_improvement, 2),
        "fieldtype": "Percent"
    }
