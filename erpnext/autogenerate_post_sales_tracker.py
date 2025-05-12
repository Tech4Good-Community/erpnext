import frappe
from frappe import _
import logging

logger = logging.getLogger("post_sales_tracker")

if not logger.handlers:
    file_handler = logging.FileHandler(frappe.get_site_path("logs", "post_sales_tracker.log"))
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    logger.setLevel(logging.INFO)


def get_profit_percentage():
    """Returns the profit percentage from settings or fallback default."""
    settings = frappe.get_single("Post Sales Tracker Settings")
    if getattr(settings, "enabled", False):
        return settings.profit_percentage / 100
    return 0.15


def create_post_sales_tracker(invoice_doc, customer_name, tracker_date, profit_percentage):
    """Creates and inserts a Post Sales Tracker for a given invoice."""
    tracker = frappe.new_doc("Post Sales Tracker")
    tracker.customer_name = customer_name
    tracker.sales_invoice = invoice_doc.name
    tracker.date = tracker_date
    tracker.total_sales_amount = invoice_doc.base_grand_total * (1 + profit_percentage)

    for item in invoice_doc.items:
        tracker.append("items", {
            "item_code": item.item_code,
            "item_name": item.item_name,
            "quantity": item.qty,
        })

    tracker.insert(ignore_permissions=True)
    tracker.submit()
    return tracker


@frappe.whitelist()
def backfill_post_sales_tracker():
    profit_percentage = get_profit_percentage()
    logger.info(f"Using profit percentage: {profit_percentage}")

    customers = frappe.get_all("Customer", filters={"customer_group": "Uttam Didi SHG"}, pluck="name")

    for customer in customers:
        invoices = frappe.get_all(
            "Sales Invoice",
            filters={"customer": customer, "docstatus": 1},
            fields=["name", "posting_date", "base_grand_total"],
            order_by="posting_date asc"
        )

        logger.info(f"Processing customer '{customer}' with {len(invoices)} invoices")

        if len(invoices) <= 1:
            logger.info(f"[Backfill] Skipped '{customer}' — only {len(invoices)} invoice(s)")
            continue

        for i in range(len(invoices) - 1):
            current = invoices[i]
            next_invoice = invoices[i + 1]

            if not frappe.db.exists("Post Sales Tracker", {"sales_invoice": current["name"]}):
                current_doc = frappe.get_doc("Sales Invoice", current["name"])
                tracker = create_post_sales_tracker(current_doc, customer, next_invoice["posting_date"], profit_percentage)

                logger.info(msg)
        msg = f"{len(invoices) - 1} Post Sales Trackers are created"
        frappe.msgprint(msg)

    frappe.db.commit()


@frappe.whitelist()
def generate_post_sales_tracker(sales_invoice_name):
    settings = frappe.get_single("Post Sales Tracker Settings")
    if getattr(settings, "enable_post_sales_tracker_generation", "Yes") == "No":
        msg = "Post Sales Tracker generation is disabled in settings."
        logger.info(msg)
        frappe.msgprint(msg)
        return msg

    profit_percentage = get_profit_percentage()
    logger.info(f"Using profit percentage: {profit_percentage}")

    current_invoice = frappe.get_doc("Sales Invoice", sales_invoice_name)

    previous_invoice = frappe.get_all(
        "Sales Invoice",
        filters={
            "customer": current_invoice.customer,
            "posting_date": ["<", current_invoice.posting_date],
            "docstatus": 1
        },
        fields=["name", "posting_date", "base_grand_total"],
        order_by="posting_date desc",
        limit=1
    )

    if not previous_invoice:
        msg = f"No previous invoice found for '{current_invoice.customer}' before {current_invoice.posting_date}"
        logger.info(msg)
        frappe.msgprint(msg)
        return msg

    previous = previous_invoice[0]
    if frappe.db.exists("Post Sales Tracker", {"sales_invoice": previous["name"]}):
        msg = f"Tracker already exists for invoice '{previous['name']}'"
        logger.info(msg)
        frappe.msgprint(msg)
        return msg

    previous_doc = frappe.get_doc("Sales Invoice", previous["name"])
    tracker = create_post_sales_tracker(previous_doc, current_invoice.customer, current_invoice.posting_date, profit_percentage)

    msg = f"[Auto] Created tracker for previous invoice '{previous['name']}' (Customer: {current_invoice.customer})"
    logger.info(msg)
    frappe.msgprint(msg)

    frappe.db.commit()
    return msg
