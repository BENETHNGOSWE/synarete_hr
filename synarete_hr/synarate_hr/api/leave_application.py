import frappe

from hrms.hr.doctype.leave_application.leave_application import (
    get_leave_details as hrms_get_leave_details,
)


ALLOWED_ROLES = {
    "HR Manager",
    "HR User",
    "General Manager",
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
        # Do not return allocation rows or balances to non-privileged users.
        # Leave Type options remain available via the DocType link field.
        result["leave_allocation"] = {}

    return result