import frappe
from frappe import _
from booking_system.utils import calculate_distance


# ---------------------------
# CREATE BOOKING (POST JSON)
# ---------------------------
@frappe.whitelist(allow_guest=True, methods=["POST"])
def create_booking():

    data = frappe.request.get_json()

    customer_name = data.get("customer_name")
    customer_email = data.get("customer_email")
    customer_phone = data.get("customer_phone")
    customer_lat = float(data.get("customer_lat"))
    customer_lng = float(data.get("customer_lng"))
    service_category = data.get("service_category")
    booking_date = data.get("booking_date")
    booking_time = data.get("booking_time")
    notes = data.get("notes")

    # FIX: phone validation issue → ensure string format
    customer_phone = str(customer_phone)

    category_docname = frappe.db.get_value(
        "Service Category",
        {"category_name": service_category},
        "name"
    )

    if not category_docname:
        frappe.throw(_("Service Category not found"))

    doc = frappe.get_doc({
        "doctype": "Service Booking",
        "customer_name": customer_name,
        "customer_email": customer_email,
        "customer_phone": customer_phone,
        "customer_lat": customer_lat,
        "customer_lng": customer_lng,
        "service_category": category_docname,
        "booking_date": booking_date,
        "booking_time": booking_time,
        "notes": notes
    })

    doc.insert(ignore_permissions=True)

    return {
        "success": True,
        "message": "Booking created",
        "data": {
            "booking_id": doc.name,
            "status": doc.status,
            "provider": doc.provider
        }
    }


# ---------------------------
# GET PROVIDERS (POST JSON)
# ---------------------------
@frappe.whitelist(allow_guest=True, methods=["POST"])
def get_available_providers():

    data = frappe.request.get_json()

    latitude = float(data.get("latitude"))
    longitude = float(data.get("longitude"))
    service_category = data.get("service_category")
    radius_km = float(data.get("radius_km", 50))

    providers = frappe.get_all(
        "Service Provider",
        filters={"is_available": 1},
        fields=[
            "name",
            "provider_name",
            "provider_type",
            "latitude",
            "longitude",
            "rating",
            "service_radius_km"
        ]
    )

    result = []

    for p in providers:

        dist = calculate_distance(
            latitude, longitude,
            p.latitude, p.longitude
        )

        if dist > radius_km:
            continue

        if service_category:
            cat_id = frappe.db.get_value(
                "Service Category",
                {"category_name": service_category},
                "name"
            )

            exists = frappe.db.exists(
                "Provider Category Item",
                {
                    "parent": p.name,
                    "service_category": cat_id
                }
            )

            if not exists:
                continue

        p["distance_km"] = round(dist, 2)
        result.append(p)

    result.sort(key=lambda x: x["distance_km"])

    return {
        "success": True,
        "total": len(result),
        "providers": result
    }


# ---------------------------
# ACCEPT BOOKING
# ---------------------------
@frappe.whitelist(allow_guest=True)
def accept_booking():

    data = frappe.request.get_json()

    booking_id = data.get("booking_id")
    provider_id = data.get("provider_id")

    booking = frappe.get_doc(
        "Service Booking",
        booking_id,
        ignore_permissions=True
    )

    if booking.status != "Pending":
        frappe.throw("Only Pending bookings can be accepted")

    booking.provider = provider_id
    booking.status = "Accepted"
    booking.save(ignore_permissions=True)

    return {
        "success": True,
        "message": "Booking accepted"
    }


# ---------------------------
# BOOKING STATUS (NO PERMISSION ISSUE FIX)
# ---------------------------
@frappe.whitelist(allow_guest=True)
def booking_status():

    booking_id = frappe.request.args.get("booking_id")

    booking = frappe.get_doc(
        "Service Booking",
        booking_id,
        ignore_permissions=True
    )

    return {
        "success": True,
        "data": {
            "booking_id": booking.name,
            "status": booking.status,
            "customer": booking.customer_name,
            "provider": booking.provider,
            "price": booking.total_price
        }
    }