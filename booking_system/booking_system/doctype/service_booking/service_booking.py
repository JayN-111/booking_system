# service_booking/service_booking.py
import frappe
from frappe.model.document import Document
from booking_system.utils import (
    calculate_distance,
    calculate_price,
    auto_assign_provider
)

class ServiceBooking(Document):

    def before_insert(self):
        self.status = "Pending"

    def after_insert(self):
        updates = {}

        # Only auto-assign if provider is NOT already set manually
        if not self.provider:
            provider = auto_assign_provider(
                self.customer_lat,
                self.customer_lng,
                self.service_category
            )
            if provider:
                dist = calculate_distance(
                    self.customer_lat, self.customer_lng,
                    provider.latitude, provider.longitude
                )
                updates["provider"]    = provider.name
                updates["distance_km"] = round(dist, 2)

        # Calculate price using distance_km — either from manual entry or auto-assign
        dist_to_use = updates.get("distance_km") or self.distance_km

        if dist_to_use and self.service_category:
            cat   = frappe.get_doc("Service Category", self.service_category)
            price = calculate_price(cat, float(dist_to_use))
            updates["total_price"] = round(price, 2)

        if updates:
            frappe.db.set_value("Service Booking", self.name, updates)

        self.send_booking_email()

    def send_booking_email(self):
        try:
            provider_line = ""
            if self.provider:
                p = frappe.get_doc("Service Provider", self.provider)
                provider_line = f"Assigned Provider: {p.provider_name} ({p.phone})"

            frappe.sendmail(
                recipients=[self.customer_email],
                subject=f"Booking Confirmed — {self.name}",
                message=f"""
                    Dear {self.customer_name},

                    Your booking has been created successfully.

                    Booking ID  : {self.name}
                    Service     : {self.service_category}
                    Date & Time : {self.booking_date} at {self.booking_time}
                    Status      : {self.status}
                    {provider_line}

                    We will notify you when a provider accepts.

                    Regards,
                    Booking System Team
                """.strip()
            )
            frappe.db.set_value("Service Booking", self.name, "email_sent", 1)

        except Exception as e:
            frappe.log_error(str(e), "Booking Email Error")