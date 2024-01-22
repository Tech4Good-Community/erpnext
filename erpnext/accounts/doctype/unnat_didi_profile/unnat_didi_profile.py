# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class UnnatDidiProfile(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		age: DF.Int
		average_monthly_household_income: DF.Currency
		average_monthly_income_of_self: DF.Currency
		block: DF.Data | None
		data_gpot: DF.Data | None
		date_of_joining_the_programme: DF.Date | None
		education: DF.Data | None
		is_leader: DF.Check
		is_unnat_didi_working_as_a_master_trainer_in_our_programme: DF.Literal["", "Yes", "No"]
		leadership_position_held: DF.Data | None
		name1: DF.Data | None
		photograph: DF.AttachImage | None
		shg_name: DF.Data | None
		social_category: DF.Literal
		state: DF.Data | None
		total_household_members: DF.Int
		village: DF.Data | None
	# end: auto-generated types

	pass
