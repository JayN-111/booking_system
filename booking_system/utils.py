import frappe
import math

# utils.py — this runs during auto_assign_provider flow
def calculate_price(category_doc, distance_km):
    return category_doc.base_price + (category_doc.price_per_km * distance_km)
    
def calculate_distance(lat1, lng1, lat2, lng2):
    R = 6371

    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlng / 2) ** 2
    )

    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def calculate_price(category_doc, distance_km):
    return category_doc.base_price + (category_doc.price_per_km * distance_km)


def get_provider_categories(provider_name):
    """SAFE child table fetch"""
    rows = frappe.get_all(
        "Provider Category Item",
        filters={"parent": provider_name},
        fields=["service_category"]
    )
    return [r.service_category for r in rows]


def auto_assign_provider(customer_lat, customer_lng, service_category):
    providers = frappe.get_all(
        "Service Provider",
        filters={"is_available": 1},
        fields=[
            "name",
            "latitude",
            "longitude",
            "rating",
            "service_radius_km"
        ]
    )

    best_provider = None
    best_score = -1

    for p in providers:

        # categories check (FIXED)
        categories = get_provider_categories(p.name)

        if service_category not in categories:
            continue

        # distance
        dist = calculate_distance(
            customer_lat,
            customer_lng,
            p.latitude,
            p.longitude
        )

        if dist > (p.service_radius_km or 0):
            continue

        rating = p.rating or 1
        score = (1 / max(dist, 0.1)) * rating

        if score > best_score:
            best_score = score
            best_provider = p

    if best_provider:
        return frappe.get_doc("Service Provider", best_provider.name)

    return None