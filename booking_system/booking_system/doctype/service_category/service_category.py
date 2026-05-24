# Copyright (c) 2026, Jay Nasit and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ServiceCategory(Document):
	# pass
	def validate(self):
		if self.base_price < 0:
			frappe.throw("Base price cannot be negative")
		if self.price_per_km < 0:
			frappe.throw("Price per km cannot be negative")
