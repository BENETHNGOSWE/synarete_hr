import frappe

from hrms.hr.doctype.leave_application.leave_application import (
    get_leave_details as hrms_get_leave_details,
)


ALLOWED_ROLES = {
    "HR Manager",
    "HR User",
    "General Manager",
    "MD",
    "System Manager",
    "Administrator",
}


@frappe.whitelist()
def get_leave_details(
    employee,
    date,
    for_salary_slip=False,
):
    result = hrms_get_leave_details(
        employee,
        date,
        for_salary_slip=for_salary_slip,
    )

    user_roles = set(
        frappe.get_roles(
            frappe.session.user
        )
    )

    if not user_roles.intersection(ALLOWED_ROLES):
        original_allocations = (
            result.get("leave_allocation")
            or {}
        )

        # Keep the leave type names for the dropdown,
        # but remove allocation amounts and balances.
        result["leave_allocation"] = {
            leave_type: {}
            for leave_type in original_allocations
        }

    return result