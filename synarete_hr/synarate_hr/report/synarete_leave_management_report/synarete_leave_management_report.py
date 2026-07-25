# Copyright (c) 2026, Synarete Tanzania Ltd
# License: MIT

import frappe
from frappe import _
from frappe.utils import getdate, today, add_days, flt


def execute(filters=None):
    """Main entry point for the report"""
    if not filters:
        filters = {}
    
    columns = get_columns()
    data = get_data(filters)
    
    return columns, data


def get_columns():
    """Define all report columns"""
    return [
        {
            "fieldname": "employee_id",
            "label": _("Employee ID"),
            "fieldtype": "Link",
            "options": "Employee",
            "width": 120
        },
        {
            "fieldname": "employee_name",
            "label": _("Employee Name"),
            "fieldtype": "Data",
            "width": 180
        },
        {
            "fieldname": "department",
            "label": _("Department"),
            "fieldtype": "Link",
            "options": "Department",
            "width": 140
        },
        {
            "fieldname": "designation",
            "label": _("Position/Job Title"),
            "fieldtype": "Data",
            "width": 150
        },
        {
            "fieldname": "branch",
            "label": _("Location/Branch"),
            "fieldtype": "Data",
            "width": 130
        },
        {
            "fieldname": "employee_category",
            "label": _("Category"),
            "fieldtype": "Data",
            "width": 100
        },
        {
            "fieldname": "leave_type",
            "label": _("Leave Type"),
            "fieldtype": "Data",
            "width": 140
        },
        {
            "fieldname": "entitlement",
            "label": _("Entitlement (Days)"),
            "fieldtype": "Float",
            "width": 120,
            "precision": 1
        },
        {
            "fieldname": "days_used",
            "label": _("Days Used"),
            "fieldtype": "Float",
            "width": 100,
            "precision": 1
        },
        {
            "fieldname": "extension_days",
            "label": _("Extension Days"),
            "fieldtype": "Float",
            "width": 110,
            "precision": 1
        },
        {
            "fieldname": "remaining_balance",
            "label": _("Remaining Balance"),
            "fieldtype": "Float",
            "width": 130,
            "precision": 1
        },
        {
            "fieldname": "current_status",
            "label": _("Current Status"),
            "fieldtype": "Data",
            "width": 170
        },
        {
            "fieldname": "current_leave_start",
            "label": _("Leave Start Date"),
            "fieldtype": "Date",
            "width": 130
        },
        {
            "fieldname": "current_leave_end",
            "label": _("Leave End Date"),
            "fieldtype": "Date",
            "width": 130
        },
        {
            "fieldname": "last_leave_date",
            "label": _("Last Leave Taken"),
            "fieldtype": "Date",
            "width": 130
        },
        {
            "fieldname": "expected_return",
            "label": _("Expected Return Date"),
            "fieldtype": "Date",
            "width": 130
        },
        {
            "fieldname": "total_cash_support",
            "label": _("Cash Support (TZS)"),
            "fieldtype": "Currency",
            "width": 160
        }
    ]


def get_data(filters):
    """Build the report data - ONE ROW PER EMPLOYEE"""
    today_date = getdate()
    
    # Build employee filters
    employee_filters = {"status": "Active"}
    
    if filters.get("branch"):
        employee_filters["branch"] = filters["branch"]
    if filters.get("department"):
        employee_filters["department"] = filters["department"]
    if filters.get("employee_category"):
        employee_filters["custom_employee_category"] = filters["employee_category"]
    if filters.get("employee"):
        employee_filters["name"] = filters["employee"]
    
    employees = frappe.get_all(
        "Employee",
        filters=employee_filters,
        fields=[
            "name", "employee_name", "department", "designation",
            "branch", "custom_employee_category", "company"
        ],
        order_by="employee_name"
    )
    
    data = []
    
    for emp in employees:
        # Get the MOST RELEVANT leave for this employee
        relevant_leave = get_relevant_leave_for_employee(emp.name, today_date)
        
        # Determine which leave type to use for balance calculation
        if relevant_leave:
            leave_type = relevant_leave["leave_type"]
        else:
            # If no relevant leave, default to "Annual Leave" if exists, else None
            leave_type = "Annual Leave" if frappe.db.exists("Leave Type", "Annual Leave") else None
        
        # Apply leave type filter (if user filters by specific leave type)
        if filters.get("leave_type"):
            if leave_type != filters["leave_type"]:
                # Try to find a leave of the filtered type for this employee
                filtered_leave = get_relevant_leave_for_employee(
                    emp.name, today_date, specific_leave_type=filters["leave_type"]
                )
                if filtered_leave:
                    relevant_leave = filtered_leave
                    leave_type = filters["leave_type"]
                else:
                    leave_type = filters["leave_type"]
                    relevant_leave = None
        
        # Build the row
        row = build_employee_row(emp, leave_type, relevant_leave, today_date)
        if row:
            data.append(row)
    
    return data


def get_relevant_leave_for_employee(employee, today_date, specific_leave_type=None):
    """
    Find the most relevant leave for an employee:
    Priority order:
    1. Currently active leave (today is between from/to)
    2. Next upcoming approved leave (within next 60 days)
    3. Most recent past leave (last 30 days)
    4. None
    """
    
    filters_sql = "employee = %s AND status = 'Approved' AND docstatus = 1"
    params = [employee]
    
    if specific_leave_type:
        filters_sql += " AND leave_type = %s"
        params.append(specific_leave_type)
    
    # Get all approved leaves for employee
    leaves = frappe.db.sql(f"""
        SELECT name, leave_type, from_date, to_date, total_leave_days,
               custom_cash_support_amount
        FROM `tabLeave Application`
        WHERE {filters_sql}
        ORDER BY from_date DESC
    """, params, as_dict=True)
    
    if not leaves:
        return None
    
    # 1. Check for currently active leave
    for leave in leaves:
        if leave.from_date <= today_date <= leave.to_date:
            return {
                "leave_type": leave.leave_type,
                "from_date": leave.from_date,
                "to_date": leave.to_date,
                "total_days": leave.total_leave_days,
                "cash_support": leave.custom_cash_support_amount or 0,
                "status": "On Leave",
                "type": "current"
            }
    
    # 2. Check for upcoming leave (next 60 days)
    upcoming = [
        l for l in leaves 
        if l.from_date > today_date and l.from_date <= add_days(today_date, 60)
    ]
    if upcoming:
        next_leave = sorted(upcoming, key=lambda x: x.from_date)[0]
        return {
            "leave_type": next_leave.leave_type,
            "from_date": next_leave.from_date,
            "to_date": next_leave.to_date,
            "total_days": next_leave.total_leave_days,
            "cash_support": next_leave.custom_cash_support_amount or 0,
            "status": "Upcoming Leave",
            "type": "upcoming"
        }
    
    # 3. Most recent past leave (within last 30 days)
    past_leaves = [l for l in leaves if l.to_date < today_date]
    if past_leaves:
        last = past_leaves[0]
        days_since = (today_date - last.to_date).days
        if days_since <= 30:
            return {
                "leave_type": last.leave_type,
                "from_date": last.from_date,
                "to_date": last.to_date,
                "total_days": last.total_leave_days,
                "cash_support": last.custom_cash_support_amount or 0,
                "status": "Recently Returned",
                "type": "recent"
            }
        else:
            # Return the last leave date info but mark as "Not Applied"
            return {
                "leave_type": last.leave_type,
                "from_date": None,
                "to_date": None,
                "total_days": 0,
                "cash_support": 0,
                "status": "Leave Not Applied Yet",
                "type": "none",
                "last_leave_date": last.to_date
            }
    
    return None


def build_employee_row(employee, leave_type, relevant_leave, today_date):
    """Build a single row of data for the employee"""
    
    # If no leave type, show employee with "No Leave Applied"
    if not leave_type:
        return {
            "employee_id": employee.name,
            "employee_name": employee.employee_name,
            "department": employee.department,
            "designation": employee.designation,
            "branch": employee.branch,
            "employee_category": employee.custom_employee_category,
            "leave_type": "-",
            "entitlement": 0,
            "days_used": 0,
            "extension_days": 0,
            "remaining_balance": 0,
            "current_status": "📭 Leave Not Applied Yet",
            "current_leave_start": None,
            "current_leave_end": None,
            "last_leave_date": None,
            "expected_return": None,
            "total_cash_support": 0
        }
    
    # Calculate balances for the relevant leave type
    entitlement = get_total_allocated(employee.name, leave_type)
    days_used = get_days_used(employee.name, leave_type)
    extension_days = get_extension_days(employee.name, leave_type)
    remaining = (entitlement or 0) - (days_used or 0)
    
    # Total cash support across ALL leaves of this employee
    total_cash_support = get_total_cash_support(employee.name)
    
    # Status info
    status_emoji_map = {
        "On Leave": "🏖️ On Leave",
        "Upcoming Leave": "📅 Upcoming Leave",
        "Recently Returned": "✅ Recently Returned",
        "Leave Not Applied Yet": "📭 Leave Not Applied Yet"
    }
    
    if relevant_leave:
        status = status_emoji_map.get(relevant_leave["status"], relevant_leave["status"])
        leave_start = relevant_leave.get("from_date")
        leave_end = relevant_leave.get("to_date")
        last_leave = relevant_leave.get("last_leave_date") or relevant_leave.get("to_date")
        
        # Expected return = day after to_date (if on leave or upcoming)
        if relevant_leave.get("to_date") and relevant_leave["type"] in ("current", "upcoming"):
            expected_return = add_days(relevant_leave["to_date"], 1)
        else:
            expected_return = None
    else:
        status = "📭 Leave Not Applied Yet"
        leave_start = None
        leave_end = None
        last_leave = None
        expected_return = None
    
    return {
        "employee_id": employee.name,
        "employee_name": employee.employee_name,
        "department": employee.department,
        "designation": employee.designation,
        "branch": employee.branch,
        "employee_category": employee.custom_employee_category,
        "leave_type": leave_type,
        "entitlement": flt(entitlement, 1),
        "days_used": flt(days_used, 1),
        "extension_days": flt(extension_days, 1),
        "remaining_balance": flt(remaining, 1),
        "current_status": status,
        "current_leave_start": leave_start,
        "current_leave_end": leave_end,
        "last_leave_date": last_leave,
        "expected_return": expected_return,
        "total_cash_support": flt(total_cash_support)
    }


def get_total_allocated(employee, leave_type):
    """Get total allocated days for employee + leave type in current year"""
    today_date = getdate()
    
    result = frappe.db.sql("""
        SELECT COALESCE(SUM(total_leaves_allocated), 0) as total
        FROM `tabLeave Allocation`
        WHERE employee = %s
        AND leave_type = %s
        AND from_date <= %s
        AND to_date >= %s
        AND docstatus = 1
    """, (employee, leave_type, today_date, today_date), as_dict=True)
    
    return result[0].total if result else 0


def get_days_used(employee, leave_type):
    """Get total days used from approved leave applications"""
    result = frappe.db.sql("""
        SELECT COALESCE(SUM(total_leave_days), 0) as total
        FROM `tabLeave Application`
        WHERE employee = %s
        AND leave_type = %s
        AND status = 'Approved'
        AND docstatus = 1
    """, (employee, leave_type), as_dict=True)
    
    return result[0].total if result else 0


def get_extension_days(employee, leave_type):
    """Get total extension days from approved extension requests"""
    try:
        result = frappe.db.sql("""
            SELECT COALESCE(SUM(additional_days), 0) as total
            FROM `tabLeave Extension Request`
            WHERE employee = %s
            AND leave_type = %s
            AND workflow_state = 'Approved'
            AND docstatus = 1
        """, (employee, leave_type), as_dict=True)
        
        return result[0].total if result else 0
    except Exception:
        return 0


def get_total_cash_support(employee):
    """Get total cash support across all leaves for this employee"""
    try:
        result = frappe.db.sql("""
            SELECT COALESCE(SUM(custom_cash_support_amount), 0) as total
            FROM `tabLeave Application`
            WHERE employee = %s
            AND status = 'Approved'
            AND docstatus = 1
            AND custom_cash_support_amount > 0
        """, (employee,), as_dict=True)
        
        return result[0].total if result else 0
    except Exception:
        return 0