import frappe
from datetime import datetime, timedelta

@frappe.whitelist()
def improvement_in_self_income():
    user = frappe.session.user
    to_date = datetime.today().date()
    from_date = to_date - timedelta(days=30)

    from_date = from_date.strftime("%Y-%m-%d")
    to_date = to_date.strftime("%Y-%m-%d")

    # Get customers in the target group
    customers = frappe.get_all("Customer", filters={"customer_group": "Uttam Didi SHG"})

    # If not Administrator, restrict to centers assigned to user
    allowed_centers = []
    if user != "Administrator":
        allowed_centers = frappe.db.get_all(
            "Center User Details",
            filters={"center_user_id": user},
            pluck="centerwarehouse"
        )

    improvement_values = []

    for customer in customers:
        customer_name = customer.name
        mean_monthly_income = float(frappe.get_value("Customer", customer_name, "mean_monthly_income") or 0)
        if mean_monthly_income == 0:
            continue

        # Build filters
        filters = {
            "customer_name": customer_name,
            "date": ["between", [from_date, to_date]],
            "docstatus": 1
        }

        if user != "Administrator":
            filters["center_name"] = ["in", allowed_centers] if allowed_centers else "__invalid__"

        post_sales = frappe.get_all(
            "Post Sales Tracker",
            filters=filters,
            fields=["total_amount_paid", "total_sales_amount"]
        )

        if not post_sales:
            continue

        total_amount_paid = sum(float(d["total_amount_paid"]) for d in post_sales)
        total_sales_amount = sum(float(d["total_sales_amount"]) for d in post_sales)
        overall_profit = total_sales_amount - total_amount_paid

        improvement = (overall_profit / mean_monthly_income) * 100
        improvement_values.append(improvement)

    average_improvement = sum(improvement_values) / len(improvement_values) if improvement_values else 0

    return {
        "value": round(average_improvement, 2),
        "fieldtype": "Percent"
    }
