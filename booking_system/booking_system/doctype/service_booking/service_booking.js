frappe.ui.form.on("Service Booking", {

    // Trigger when service_category changes
    service_category: function(frm) {
        calculate_price(frm);
    },

    // Trigger when distance_km changes
    distance_km: function(frm) {
        calculate_price(frm);
    }
});

function calculate_price(frm) {
    if (!frm.doc.service_category || !frm.doc.distance_km) return;

    // Fetch base_price and price_per_km from Service Category
    frappe.db.get_value(
        "Service Category",
        frm.doc.service_category,
        ["base_price", "price_per_km"],
        function(data) {
            if (!data) return;

            var total = data.base_price + (data.price_per_km * frm.doc.distance_km);
            frm.set_value("total_price", total.toFixed(2));
        }
    );
}