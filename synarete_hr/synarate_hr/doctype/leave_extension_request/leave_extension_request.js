// Copyright (c) 2026, Synarete Tanzania Ltd
// License: MIT

frappe.ui.form.on("Leave Extension Request", {
	onload: function (frm) {
		// Auto-fill Employee only for a new request.
		// Existing requests can be opened by approvers.
		if (!frm.is_new() || frm.doc.employee) {
			return;
		}

		frappe.db
			.get_value(
				"Employee",
				{
					user_id: frappe.session.user,
				},
				"name",
			)
			.then(function (r) {
				if (frm.is_new() && !frm.doc.employee && r.message && r.message.name) {
					frm.set_value("employee", r.message.name);
				} else if (frm.is_new() && !frm.doc.employee) {
					frappe.show_alert(
						{
							message: __(
								"Your employee record could not be found. " + "Please contact HR.",
							),
							indicator: "orange",
						},
						5,
					);
				}
			});
	},

	refresh: function (frm) {
		// Only approved Leave Applications
		// belonging to the selected Employee.
		frm.set_query("leave_application", function () {
			if (!frm.doc.employee) {
				return {
					filters: {
						name: ["in", []],
					},
				};
			}

			return {
				filters: {
					employee: frm.doc.employee,
					status: "Approved",
					docstatus: 1,
				},
			};
		});

		update_return_date(frm);

		// Supporting Document is optional but visible.
		if (frm.fields_dict.custom_supporting_document) {
			frm.toggle_display("custom_supporting_document", true);
		}

		// Date to be Returned is visible but read-only.
		if (frm.fields_dict.custom_date_to_be_returned) {
			frm.toggle_display("custom_date_to_be_returned", true);
		}
	},

	employee: function (frm) {
		// Clear the selected Leave Application
		// if the Employee changes.
		if (frm.doc.leave_application) {
			frm.set_value("leave_application", "");
		}

		update_return_date(frm);
	},

	new_to_date: function (frm) {
		// Calculate Additional Days.
		if (frm.doc.new_to_date && frm.doc.original_to_date) {
			var new_date = frappe.datetime.str_to_obj(frm.doc.new_to_date);

			var old_date = frappe.datetime.str_to_obj(frm.doc.original_to_date);

			var diff = Math.round((new_date - old_date) / (1000 * 60 * 60 * 24));

			if (diff > 0) {
				frm.set_value("additional_days", diff);
			} else {
				frappe.msgprint({
					title: __("Invalid Date"),
					message: __("New To Date must be after Original To Date"),
					indicator: "red",
				});

				frm.set_value("new_to_date", "");
			}
		}

		update_return_date(frm);
	},

	additional_days: function (frm) {
		update_return_date(frm);
	},

	leave_application: function (frm) {
		// Fetch available balance from the selected
		// approved Leave Application.
		if (!frm.doc.leave_application) {
			return;
		}

		frappe.db
			.get_doc("Leave Application", frm.doc.leave_application)
			.then(function (leave_app) {
				frappe.call({
					method: "hrms.hr.doctype.leave_application.leave_application.get_leave_balance_on",

					args: {
						employee: leave_app.employee,
						leave_type: leave_app.leave_type,
						date: leave_app.to_date,
					},

					callback: function (r) {
						if (r && r.message !== undefined) {
							frm.set_value("available_balance", r.message);
						}
					},
				});
			});
	},
});

function update_return_date(frm) {
	if (!frm.doc.new_to_date || !frm.fields_dict.custom_date_to_be_returned) {
		return;
	}

	// Initial client-side calculation:
	// New To Date + next working day.
	// The server-side validation remains authoritative
	// and also checks the Employee Holiday List.
	var return_date = frappe.datetime.add_days(frm.doc.new_to_date, 1);

	var date_obj = frappe.datetime.str_to_obj(return_date);

	// Skip Saturday and Sunday.
	while (date_obj.getDay() === 0 || date_obj.getDay() === 6) {
		return_date = frappe.datetime.add_days(return_date, 1);

		date_obj = frappe.datetime.str_to_obj(return_date);
	}

	// Direct assignment avoids creating a save loop.
	frm.doc.custom_date_to_be_returned = return_date;
	frm.refresh_field("custom_date_to_be_returned");
}
