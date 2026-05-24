import frappe

@frappe.whitelist()
def get_dashboard_data(from_date=None, to_date=None):
    today = frappe.utils.today()

    # Default: show all records (no date restriction)
    filters = {}
    if from_date:
        filters["booking_date"] = [">=", from_date]
    if from_date and to_date:
        filters["booking_date"] = ["between", [from_date, to_date]]

    total     = frappe.db.count("Service Booking", filters)
    pending   = frappe.db.count("Service Booking", {**filters, "status": "Pending"})
    accepted  = frappe.db.count("Service Booking", {**filters, "status": "Accepted"})
    completed = frappe.db.count("Service Booking", {**filters, "status": "Completed"})
    cancelled = frappe.db.count("Service Booking", {**filters, "status": "Cancelled"})

    # Revenue SQL — sum all bookings (regardless of status), filtered by date if given
    where_parts = ["1=1"]
    params = []
    if from_date and to_date:
        where_parts.append("booking_date BETWEEN %s AND %s")
        params = [from_date, to_date]
    elif from_date:
        where_parts.append("booking_date >= %s")
        params = [from_date]

    where_clause = "WHERE " + " AND ".join(where_parts)
    revenue = frappe.db.sql(
        f"SELECT IFNULL(SUM(total_price), 0) FROM `tabService Booking` {where_clause}",
        params
    )[0][0]

    # Recent bookings
    booking_filters = filters.copy()
    recent = frappe.get_all(
        "Service Booking",
        filters=booking_filters,
        fields=["name", "customer_name", "status",
                "provider", "total_price", "booking_time", "booking_date"],
        order_by="creation desc",
        limit=50
    )

    return {
        "today": today,
        "from_date": from_date or "",
        "to_date": to_date or "",
        "stats": {
            "total": total,
            "pending": pending,
            "accepted": accepted,
            "completed": completed,
            "cancelled": cancelled,
            "revenue": revenue
        },
        "recent_bookings": recent
    }