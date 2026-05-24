frappe.pages["booking-dashboard"].on_page_load = function (wrapper) {
    var page = frappe.ui.make_app_page({
        parent: wrapper,
        title: "Booking Dashboard",
        single_column: true
    });

    // Add date filter buttons in toolbar
    page.add_field({
        fieldtype: "Date",
        fieldname: "from_date",
        label: "From Date",
        change: function() { refresh_dashboard(wrapper, page); }
    });
    page.add_field({
        fieldtype: "Date",
        fieldname: "to_date",
        label: "To Date",
        change: function() { refresh_dashboard(wrapper, page); }
    });

    // Add "Today" and "Clear" shortcut buttons
    page.add_inner_button("Today", function () {
        var today = frappe.datetime.get_today();
        page.fields_dict.from_date.set_value(today);
        page.fields_dict.to_date.set_value(today);
        refresh_dashboard(wrapper, page);
    });

    page.add_inner_button("This Month", function () {
        page.fields_dict.from_date.set_value(frappe.datetime.month_start());
        page.fields_dict.to_date.set_value(frappe.datetime.month_end());
        refresh_dashboard(wrapper, page);
    });

    page.add_inner_button("Clear Filter", function () {
        page.fields_dict.from_date.set_value("");
        page.fields_dict.to_date.set_value("");
        refresh_dashboard(wrapper, page);
    });

    // Load all records by default on first open
    refresh_dashboard(wrapper, page);
};

function refresh_dashboard(wrapper, page) {
    var from_date = page.fields_dict.from_date.get_value();
    var to_date   = page.fields_dict.to_date.get_value();

    frappe.call({
        method: "booking_system.booking_system.page.booking_dashboard.booking_dashboard.get_dashboard_data",
        args: { from_date: from_date, to_date: to_date },
        callback: function (r) {
            if (!r.message) return;
            render_dashboard(wrapper, r.message);
        }
    });
}

function render_dashboard(wrapper, d) {
    var s = d.stats;

    var date_label = (!d.from_date && !d.to_date)
        ? "Showing: All Records"
        : (d.from_date === d.to_date)
            ? "Showing: " + d.from_date
            : "Showing: " + (d.from_date || "start") + " → " + (d.to_date || "now");

    $(wrapper).find(".page-content").html(`
        <div style="padding:24px">

            <p style="color:#888;margin-bottom:20px;font-size:13px">${date_label}</p>

            <!-- Stat Cards -->
            <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-bottom:24px">
                ${stat_card("Total",     s.total,     "#5b4fcf")}
                ${stat_card("Pending",   s.pending,   "#f39c12")}
                ${stat_card("Accepted",  s.accepted,  "#1abc9c")}
                ${stat_card("Completed", s.completed, "#27ae60")}
                ${stat_card("Cancelled", s.cancelled, "#e74c3c")}
            </div>

            <!-- Revenue -->
            <div style="padding:16px 20px;border:1px solid #e0e0e0;
                        border-radius:8px;margin-bottom:28px;display:inline-block;min-width:240px">
                <p style="margin:0;color:#888;font-size:13px">Total Revenue</p>
                <p style="margin:0;font-size:28px;font-weight:600">
                    ₹${Number(s.revenue).toLocaleString("en-IN", {minimumFractionDigits: 2})}
                </p>
            </div>

            <!-- Bookings Table -->
            <h4 style="margin-bottom:12px">
                All Bookings
                <span style="font-weight:400;font-size:13px;color:#888;margin-left:8px">
                    (${d.recent_bookings.length} records)
                </span>
            </h4>

            ${d.recent_bookings.length === 0
                ? `<p style="color:#aaa;padding:24px 0">No bookings found for this period.</p>`
                : `<table style="width:100%;border-collapse:collapse;font-size:13px">
                    <thead style="background:#f5f5f5">
                        <tr>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">ID</th>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">Customer</th>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">Date</th>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">Time</th>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">Provider</th>
                            <th style="padding:10px 8px;text-align:left;border-bottom:1px solid #e0e0e0">Status</th>
                            <th style="padding:10px 8px;text-align:right;border-bottom:1px solid #e0e0e0">Price</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${d.recent_bookings.map(b => `
                            <tr style="border-bottom:1px solid #f0f0f0">
                                <td style="padding:9px 8px">
                                    <a href="/app/service-booking/${b.name}">${b.name}</a>
                                </td>
                                <td style="padding:9px 8px">${b.customer_name}</td>
                                <td style="padding:9px 8px">${b.booking_date || "—"}</td>
                                <td style="padding:9px 8px">${b.booking_time || "—"}</td>
                                <td style="padding:9px 8px">${b.provider || "Unassigned"}</td>
                                <td style="padding:9px 8px">
                                    <span style="padding:2px 10px;border-radius:12px;
                                        font-size:12px;color:#fff;
                                        background:${status_color(b.status)}">
                                        ${b.status}
                                    </span>
                                </td>
                                <td style="padding:9px 8px;text-align:right">
                                    ₹${Number(b.total_price || 0).toFixed(2)}
                                </td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>`
            }
        </div>
    `);
}

function stat_card(label, value, color) {
    return `
        <div style="border:1px solid #e0e0e0;border-radius:8px;padding:16px">
            <p style="margin:0 0 6px;color:#888;font-size:13px">${label}</p>
            <p style="margin:0;font-size:26px;font-weight:600;color:${color}">${value}</p>
        </div>`;
}

function status_color(s) {
    return {
        Pending:   "#f39c12",
        Accepted:  "#1abc9c",
        Completed: "#27ae60",
        Cancelled: "#e74c3c"
    }[s] || "#888";
}