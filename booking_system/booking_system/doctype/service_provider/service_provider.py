# Copyright (c) 2026, Jay Nasit and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ServiceProvider(Document):
	# pass
	def validate(self):
		if not (-90 <= self.latitude <= 90):
			frappe.throw("Invalid latitude")
		if not (-180 <= self.longitude <= 180):
			frappe.throw("Invalid longitude")

	def update_rating(self):
		"""Called after a booking is rated"""
		result = frappe.db.sql("""
			SELECT AVG(rating) as avg_rating, COUNT(*) as total
			FROM `tabService Booking`
			WHERE provider = %s AND rating IS NOT NULL
		""", self.name, as_dict=True)

		if result:
			self.rating = result[0].avg_rating or 0
			self.total_bookings = result[0].total or 0
			self.save(ignore_permissions=True)
