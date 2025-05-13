import frappe
from frappe import _
import logging

frappe.utils.logger.set_log_level("DEBUG")  # Ensure debug logs are captured
logger = frappe.logger("autogenerate_post_sales_tracker", allow_site=True, file_count=10)

def get_profit_percentage():
    """Returns the profit percentage from settings or fallback default."""
    settings = frappe.get_single("Post Sales Tracker Settings")
    if getattr(settings, "enabled", False):
        return settings.profit_percentage / 100
    return 0.15


def create_post_sales_tracker(invoice_doc, customer_name, tracker_date, profit_percentage):
    """Creates and inserts a Post Sales Tracker for a given invoice."""
    try:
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
        frappe.db.commit()
        logger.info(f"Created Post Sales Tracker: {tracker.name} for invoice '{invoice_doc.name}' Customer Name: {customer_name}")
        return tracker.name
    except Exception as e:
        logger.error(f"Failed to create Post Sales Tracker for invoice '{invoice_doc.name}'. Error: {e}")
        return None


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
                logger.info(f"Created Post Sales Tracker: {tracker} for invoice '{current['name']}' Customer Name: {customer}")
        msg = f"{len(invoices) - 1} Post Sales Trackers are created"
        frappe.msgprint("{0} for customer '{1}'".format(msg, customer))

    frappe.db.commit()


def generate_post_sales_tracker(doc):
    try:
        if not doc:
            logger.info("No document provided to generate_post_sales_tracker.")
            return

        current_invoice = doc[0] if isinstance(doc, list) else doc
        logger.info(f"Current Sales invoice: {current_invoice}")

        settings = frappe.get_single("Post Sales Tracker Settings")
        if getattr(settings, "enable_post_sales_tracker_generation", "Yes") == "No":
            logger.info("Post Sales Tracker generation is disabled in settings.")
            return

        profit_percentage = get_profit_percentage()
        logger.info(f"Using profit percentage: {profit_percentage}")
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
            logger.info(f"No previous invoice found for '{current_invoice.customer}' before {current_invoice.posting_date}")
            return

        previous = previous_invoice[0]
        if frappe.db.exists("Post Sales Tracker", {"sales_invoice": previous["name"]}):
            logger.info(f"Post Sales Tracker already exists for previous invoice'{previous['name']}'")
            return {"message": "Post Sales Tracker already exists for Previous Sales Invoice {0}".format(previous['name'])}

        previous_doc = frappe.get_doc("Sales Invoice", previous["name"])
        post_sale_tracker_name = create_post_sales_tracker(previous_doc, current_invoice.customer, current_invoice.posting_date, profit_percentage)
        if post_sale_tracker_name:
            logger.info(f"Post Sales Tracker '{post_sale_tracker_name}' created for invoice '{previous['name']}'")
            return {"message": "Post Sales Tracker {0} created for Previous Sales Invoice {1}".format(post_sale_tracker_name, previous['name'])}
        else:
            logger.info(f"Failed to create Post Sales Tracker for invoice '{previous['name']}'")
            return {"message": "Failed to create Post Sales Tracker for Previous Sales Invoice {0}".format(previous['name'])}

    except Exception as e:
        logger.exception("Error in generate_post_sales_tracker")
        frappe.log_error(frappe.get_traceback(), "generate_post_sales_tracker Error")

@frappe.whitelist()
def OnSubmitSalesInvoiceCreatePostSalesTrackerEntry(doc_name):
    """Trigger to create a Post Sales Tracker entry when a Sales Invoice is submitted."""
    logger.info("OnSubmitSalesInvoiceCreatePostSalesTrackerEntry triggered for doc_name: %s", doc_name)
    if not doc_name:
        logger.info("No document name provided.")
        return False
    doc =frappe.get_all("Sales Invoice", filters={"name": doc_name}, fields=["name", "customer", "posting_date"])
    if not doc:
        logger.info("No document found with the provided name.")
        return False
    response = generate_post_sales_tracker(doc)
    if response and "message" in response:
        return response
