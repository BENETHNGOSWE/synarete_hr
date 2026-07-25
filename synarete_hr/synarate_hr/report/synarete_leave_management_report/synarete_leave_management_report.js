// Copyright (c) 2026, Synarete Tanzania Ltd
// License: MIT

frappe.query_reports["Synarete Leave Management Report"] = {
	filters: [
		{
			fieldname: "branch",
			label: __("Branch (Location)"),
			fieldtype: "Link",
			options: "Branch",
			width: "150px",
		},
		{
			fieldname: "department",
			label: __("Department"),
			fieldtype: "Link",
			options: "Department",
			width: "150px",
		},
		{
			fieldname: "employee_category",
			label: __("Employee Category"),
			fieldtype: "Select",
			options: "\nField Staff\nBack Office",
			width: "150px",
		},
		{
			fieldname: "leave_type",
			label: __("Leave Type"),
			fieldtype: "Link",
			options: "Leave Type",
			width: "150px",
			description: "Filter to specific leave type (shows balance for that type)",
		},
		{
			fieldname: "employee",
			label: __("Specific Employee"),
			fieldtype: "Link",
			options: "Employee",
			width: "150px",
		},
	],

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);

		// Color-code Current Status
		if (column.fieldname === "current_status" && data) {
			if (value && value.includes("On Leave")) {
				value = `<span style="color: white; background-color: #17a2b8; padding: 4px 8px; border-radius: 4px; font-weight: bold;">${value}</span>`;
			} else if (value && value.includes("Upcoming")) {
				value = `<span style="color: white; background-color: #fd7e14; padding: 4px 8px; border-radius: 4px; font-weight: bold;">${value}</span>`;
			} else if (value && value.includes("Recently Returned")) {
				value = `<span style="color: white; background-color: #6c757d; padding: 4px 8px; border-radius: 4px;">${value}</span>`;
			} else if (value && value.includes("Not Applied")) {
				value = `<span style="color: white; background-color: #adb5bd; padding: 4px 8px; border-radius: 4px;">${value}</span>`;
			}
		}

		// Highlight low remaining balance
		if (column.fieldname === "remaining_balance" && data && data.entitlement) {
			const percentage = (data.remaining_balance / data.entitlement) * 100;
			if (percentage <= 10 && data.entitlement > 0) {
				value = `<span style="color: red; font-weight: bold;">${value}</span>`;
			} else if (percentage <= 30 && data.entitlement > 0) {
				value = `<span style="color: orange; font-weight: bold;">${value}</span>`;
			}
		}

		// Highlight cash support
		if (column.fieldname === "total_cash_support" && data && data.total_cash_support > 0) {
			value = `<span style="color: green; font-weight: bold;">${value}</span>`;
		}

		return value;
	},
};
