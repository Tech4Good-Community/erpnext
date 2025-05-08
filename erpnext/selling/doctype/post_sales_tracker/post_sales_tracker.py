# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.types import DF
from erpnext.accounts.doctype.post_sales_items.post_sales_items import Postsalesitems

class PostSalesTracker(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from erpnext.accounts.doctype.post_sales_items.post_sales_items import Postsalesitems
        from frappe.types import DF

        amended_from: DF.Link | None
        block: DF.Data | None
        center_name: DF.Link | None
        change_profit_percentage: DF.Check
        customer_group: DF.Data | None
        customer_name: DF.Link | None
        date: DF.Date
        items: DF.Table[Postsalesitems]
        payment_due_date: DF.Date | None
        percentage_of_profit_made: DF.Percent
        previous_visit_date: DF.Date | None
        sales_amount: DF.Check
        sales_invoice: DF.Link | None
        state: DF.Data | None
        total_amount_paid: DF.Currency
        total_quantity_bought: DF.Int
        total_sales_amount: DF.Currency
        village: DF.Data | None
    # end: auto-generated types

    


@frappe.whitelist()
def get_sales_invoice_items(doc, sales_invoice):
	if sales_invoice:
		sales_invoice_doc = frappe.get_doc("Sales Invoice", sales_invoice)
		items = []
		total_amount = 0.0

		for item in sales_invoice_doc.items:
			amount = (item.rate + (0.15 * item.rate)) * item.qty
			total_amount += amount
			items.append({
				"item_code": item.item_code,
				"item_name": item.item_name,
				"quantity": item.qty,
			})
	return items, total_amount


@frappe.whitelist()
def get_sales_amount(doc, sales_invoice, percentage_of_profit_made):
	if sales_invoice and percentage_of_profit_made:
		sales_invoice_doc = frappe.get_doc("Sales Invoice", sales_invoice)
		total_amount = 0.0
		percentage_change = float(percentage_of_profit_made)
		percentage = percentage_change / 100
		for item in sales_invoice_doc.items:
			try:
				rate = float(item.rate)
				qty = float(item.qty)
			except ValueError:
				# Handle the case where item.rate or item.qty is not a valid float
				rate = 0.0
				qty = 0.0

			amount = (rate + (percentage * rate)) * qty
			total_amount += amount

		return total_amount

@frappe.whitelist()
def get_sales_invoices():
    used = frappe.get_all("Post Sales Tracker",filters={"docstatus": 1} ,fields=["sales_invoice"])
    used_names = [d.sales_invoice for d in used if d.sales_invoice]

    invoices = frappe.get_all("Sales Invoice", 
        filters={
            "docstatus": 1,
            "name": ["not in", used_names]  # used_names must be a list of strings
        }, 
        fields=["name"])

    return invoices
    
    