import frappe

def after_insert_handler(doc, method=None):
    frappe.logger().info(f"Booking created: {doc.name}")