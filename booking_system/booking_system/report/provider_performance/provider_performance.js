frappe.query_reports["Provider Performance"] = {
    filters: [

        {
            fieldname: "provider_type",
            label: __("Provider Type"),
            fieldtype: "Select",
            options: "\nDoctor\nNurse\nTherapist"
        }
    ],

    // Color rows based on performance
    formatter: function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        if (column.fieldname === "avg_rating") {
            if (data.avg_rating >= 4.5) {
                value = `<span style="color:green;font-weight:600">${data.avg_rating}</span>`;
            } else if (data.avg_rating >= 3.5) {
                value = `<span style="color:orange;font-weight:600">${data.avg_rating}</span>`;
            } else if (data.avg_rating > 0) {
                value = `<span style="color:red;font-weight:600">${data.avg_rating}</span>`;
            }
        }

        if (column.fieldname === "completed") {
            if (data.completed > 0) {
                value = `<span style="color:green">${data.completed}</span>`;
            }
        }

        if (column.fieldname === "cancelled") {
            if (data.cancelled > 0) {
                value = `<span style="color:red">${data.cancelled}</span>`;
            }
        }

        return value;
    }
};