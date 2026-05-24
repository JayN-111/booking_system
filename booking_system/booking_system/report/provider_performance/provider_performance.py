import frappe

def execute(filters=None):
    columns = [
        {"label": "Provider Name",    "fieldname": "provider_name",  "fieldtype": "Data",     "width": 180},
        {"label": "Type",             "fieldname": "provider_type",  "fieldtype": "Data",     "width": 110},
        {"label": "Total Bookings",   "fieldname": "total_bookings", "fieldtype": "Int",      "width": 120},
        {"label": "Completed",        "fieldname": "completed",      "fieldtype": "Int",      "width": 100},
        {"label": "Pending",          "fieldname": "pending",        "fieldtype": "Int",      "width": 100},
        {"label": "Cancelled",        "fieldname": "cancelled",      "fieldtype": "Int",      "width": 100},
        {"label": "Avg Rating",       "fieldname": "avg_rating",     "fieldtype": "Float",    "width": 100},
        {"label": "Total Price",      "fieldname": "total_price",    "fieldtype": "Currency", "width": 140},
    ]

    where_conditions = "WHERE 1=1"
    params = {}

    if filters:
        if filters.get("provider_type"):
            where_conditions += " AND sp.provider_type = %(provider_type)s"
            params["provider_type"] = filters["provider_type"]

    data = frappe.db.sql(f"""
        SELECT
            sp.provider_name,
            sp.provider_type,
            COUNT(sb.name)                                      AS total_bookings,
            IFNULL(SUM(sb.status = 'Completed'), 0)             AS completed,
            IFNULL(SUM(sb.status = 'Pending'), 0)               AS pending,
            IFNULL(SUM(sb.status = 'Cancelled'), 0)             AS cancelled,
            ROUND(AVG(NULLIF(sb.rating, 0)), 2)                 AS avg_rating,
            IFNULL(SUM(sb.total_price), 0)                      AS total_price
        FROM `tabService Provider` sp
        LEFT JOIN `tabService Booking` sb
            ON sb.provider = sp.name
        {where_conditions}
        GROUP BY sp.name
        ORDER BY total_bookings DESC
    """, params, as_dict=True)

    return columns, data