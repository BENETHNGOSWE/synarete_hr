// Copyright (c) 2026, Synarete Tanzania Ltd
// License: MIT

frappe.ui.form.on("Leave Extension Request", {
	onload: function (frm) {
		// Auto-fill employee on new form based on logged-in user
		if (frm.is_new() && !frm.doc.employee) {
			frappe.db.get_value("Employee", { user_id: frappe.session.user }, "name").then((r) => {
				if (r.message && r.message.name) {
					frm.set_value("employee", r.message.name);
				}
			});
		}
	},

	refresh: function (frm) {
		// Filter Leave Applications dropdown to only show approved ones for this employee
		frm.set_query("leave_application", function () {
			return {
				filters: {
					employee: frm.doc.employee,
					status: "Approved",
					docstatus: 1,
				},
			};
		});

		// Show helpful message if no employee linked
		if (frm.is_new() && !frm.doc.employee) {
			frappe.show_alert(
				{
					message: __("Your employee record could not be found. Please contact HR."),
					indicator: "orange",
				},
				5,
			);
		}
	},

	employee: function (frm) {
		// Clear leave application when employee changes
		if (frm.doc.leave_application) {
			frm.set_value("leave_application", "");
		}
	},

	new_to_date: function (frm) {
		// Auto-calculate additional days when new_to_date changes
		if (frm.doc.new_to_date && frm.doc.original_to_date) {
			const new_date = frappe.datetime.str_to_obj(frm.doc.new_to_date);
			const old_date = frappe.datetime.str_to_obj(frm.doc.original_to_date);
			const diff = Math.round((new_date - old_date) / (1000 * 60 * 60 * 24));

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
	},

	leave_application: function (frm) {
		// Fetch available balance when leave application is selected
		if (frm.doc.leave_application) {
			frappe.db.get_doc("Leave Application", frm.doc.leave_application).then((leave_app) => {
				frappe.call({
					method: "hrms.hr.doctype.leave_application.leave_application.get_leave_balance_on",
					args: {
						employee: leave_app.employee,
						leave_type: leave_app.leave_type,
						date: leave_app.to_date,
					},
					callback: function (r) {
						if (r.message !== undefined) {
							frm.set_value("available_balance", r.message);
						}
					},
				});
			});
		}
	},
});
