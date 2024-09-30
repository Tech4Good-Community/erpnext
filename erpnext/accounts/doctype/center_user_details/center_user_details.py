# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class CenterUserDetails(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		block: DF.Data | None
		center_user_id: DF.Link
		center_user_name: DF.Data
		centerwarehouse: DF.Link
		name: DF.Int | None
		state: DF.Data | None
	# end: auto-generated types

	pass
