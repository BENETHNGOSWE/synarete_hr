// Copyright (c) 2026, Synarete Tanzania Ltd
// License: MIT

frappe.ui.form.on("Leave Type Conversion Request", {
	onload: function (frm) {
		// Auto-fill employee on new form
		if (frm.is_new() && !frm.doc.employee) {
			frappe.db.get_value("Employee", { user_id: frappe.session.user }, "name").then((r) => {
				if (r.message && r.message.name) {
					frm.set_value("employee", r.message.name);
				}
			});
		}
	},

	refresh: function (frm) {
		// Filter Leave Applications to only show approved ones for this employee
		frm.set_query("leave_application", function () {
			return {
				filters: {
					employee: frm.doc.employee,
					status: "Approved",
					docstatus: 1,
				},
			};
		});

		// Filter new leave type to exclude current
		frm.set_query("new_leave_type", function () {
			return {
				filters: {
					name: ["!=", frm.doc.current_leave_type || ""],
				},
			};
		});
	},

	employee: function (frm) {
		if (frm.doc.leave_application) {
			frm.set_value("leave_application", "");
			frm.set_value("new_leave_type", "");
		}
	},

	leave_application: function (frm) {
		if (frm.doc.leave_application) {
			// After leave is selected, trigger save to calculate balances
			frm.set_value("new_leave_type", "");

			// Manually trigger balance calculation
			setTimeout(() => {
				frm.trigger("refresh_balances");
			}, 500);
		}
	},

	new_leave_type: function (frm) {
		// Recalculate balances when new type changes
		if (frm.doc.new_leave_type && frm.doc.leave_application) {
			frm.trigger("refresh_balances");
		}
	},

	refresh_balances: function (frm) {
		// Fetch and display balances for both leave types
		if (!frm.doc.employee || !frm.doc.from_date) return;

		// Current leave type balance
		if (frm.doc.current_leave_type) {
			frappe.call({
				method: "hrms.hr.doctype.leave_application.leave_application.get_leave_balance_on",
				args: {
					employee: frm.doc.employee,
					leave_type: frm.doc.current_leave_type,
					date: frm.doc.to_date,
				},
				callback: function (r) {
					if (r.message !== undefined) {
						frm.set_value("current_remaining", r.message);
						frm.set_value(
							"current_after_conversion",
							r.message + (frm.doc.total_days || 0),
						);
					}
				},
			});
		}

		// New leave type balance
		if (frm.doc.new_leave_type) {
			frappe.call({
				method: "hrms.hr.doctype.leave_application.leave_application.get_leave_balance_on",
				args: {
					employee: frm.doc.employee,
					leave_type: frm.doc.new_leave_type,
					date: frm.doc.from_date,
				},
				callback: function (r) {
					if (r.message !== undefined) {
						frm.set_value("new_remaining", r.message);
						frm.set_value(
							"new_after_conversion",
							r.message - (frm.doc.total_days || 0),
						);

						// Warn if insufficient balance
						if (r.message < frm.doc.total_days) {
							frappe.show_alert(
								{
									message: __(
										"Insufficient balance in " +
											frm.doc.new_leave_type +
											". Available: " +
											r.message +
											", Required: " +
											frm.doc.total_days,
									),
									indicator: "red",
								},
								5,
							);
						}
					}
				},
			});
		}
	},
});
