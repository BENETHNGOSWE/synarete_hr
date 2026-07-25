# Copyright (c) 2026, Synarete Tanzania Ltd
# License: MIT

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today


class LeaveTypeConversionRequest(Document):
    def validate(self):
        self.validate_leave_application()
        self.validate_different_types()
        self.calculate_balances()
        self.validate_balance_sufficient()
    
    def validate_leave_application(self):
        """Ensure leave is approved and belongs to employee"""
        if not self.leave_application:
            return
        
        leave_app = frappe.get_doc("Leave Application", self.leave_application)
        
        if leave_app.status != "Approved":
            frappe.throw(
                _("Original Leave Application must be Approved. Current status: {0}").format(leave_app.status)
            )
        
        if leave_app.employee != self.employee:
            frappe.throw(_("This leave application does not belong to you."))
    
    def validate_different_types(self):
        """Current and new leave type must be different"""
        if self.current_leave_type and self.new_leave_type:
            if self.current_leave_type == self.new_leave_type:
                frappe.throw(_("New Leave Type must be different from Current Leave Type"))
    
    def calculate_balances(self):
        """Calculate balances for both leave types"""
        if not self.employee or not self.from_date:
            return
        
        try:
            from hrms.hr.doctype.leave_application.leave_application import get_leave_balance_on
            
            # ===== CURRENT LEAVE TYPE =====
            if self.current_leave_type:
                # Get total allocated for current type
                allocations = frappe.get_all("Leave Allocation",
                    filters={
                        "employee": self.employee,
                        "leave_type": self.current_leave_type,
                        "from_date": ["<=", self.from_date],
                        "to_date": [">=", self.from_date],
                        "docstatus": 1
                    },
                    fields=["total_leaves_allocated"]
                )
                self.current_allocated = sum(a.total_leaves_allocated for a in allocations) or 0
                
                # Get current remaining balance (AFTER this leave was taken)
                self.current_remaining = get_leave_balance_on(
                    employee=self.employee,
                    leave_type=self.current_leave_type,
                    date=self.to_date or getdate()
                ) or 0
                
                # Used so far for current type
                self.current_used = (self.current_allocated or 0) - (self.current_remaining or 0)
                
                # 🎯 After conversion: these days will be RETURNED to current type
                self.current_after_conversion = (self.current_remaining or 0) + (self.total_days or 0)
            
            # ===== NEW LEAVE TYPE =====
            if self.new_leave_type:
                new_allocations = frappe.get_all("Leave Allocation",
                    filters={
                        "employee": self.employee,
                        "leave_type": self.new_leave_type,
                        "from_date": ["<=", self.from_date],
                        "to_date": [">=", self.from_date],
                        "docstatus": 1
                    },
                    fields=["total_leaves_allocated"]
                )
                self.new_allocated = sum(a.total_leaves_allocated for a in new_allocations) or 0
                
                # Current remaining for new type (BEFORE conversion)
                self.new_remaining = get_leave_balance_on(
                    employee=self.employee,
                    leave_type=self.new_leave_type,
                    date=self.from_date
                ) or 0
                
                # Used so far for new type
                self.new_used = (self.new_allocated or 0) - (self.new_remaining or 0)
                
                # 🎯 After conversion: these days will be DEDUCTED from new type
                self.new_after_conversion = (self.new_remaining or 0) - (self.total_days or 0)
        
        except ImportError:
            pass
    
    def validate_balance_sufficient(self):
        """Check new leave type has enough balance"""
        if not self.total_days or self.new_remaining is None:
            return
        
        if self.total_days > self.new_remaining:
            frappe.throw(
                _("Insufficient {0} balance. Available: {1} days, Required: {2} days").format(
                    self.new_leave_type, self.new_remaining, self.total_days
                )
            )
    
    def on_submit(self):
        """Execute conversion when workflow approves"""
        workflow_state = getattr(self, 'workflow_state', None)
        
        if workflow_state == "Approved" or not workflow_state:
            self.convert_leave_type()
            self.notify_employee("approved")
    
    def on_cancel(self):
        workflow_state = getattr(self, 'workflow_state', None)
        if workflow_state == "Rejected":
            self.notify_employee("rejected")
    
    def convert_leave_type(self):
        """
        Properly convert leave type with balance transfer:
        1. Return days to OLD leave type (via positive ledger entry)
        2. Deduct days from NEW leave type (via negative ledger entry on updated leave)
        3. Update the leave application to use new type
        """
        try:
            leave_app = frappe.get_doc("Leave Application", self.leave_application)
            old_type = leave_app.leave_type
            new_type = self.new_leave_type
            days = self.total_days
            
            # ===== STEP 1: Reverse the old leave ledger entries =====
            self._reverse_old_leave_ledger(leave_app, old_type, days)
            
            # ===== STEP 2: Update Leave Application to new type =====
            leave_app.flags.ignore_validate_update_after_submit = True
            leave_app.flags.ignore_permissions = True
            leave_app.leave_type = new_type
            leave_app.save()
            
            # ===== STEP 3: Create new ledger entries for new type =====
            self._create_new_leave_ledger(leave_app, new_type, days)
            
            # ===== STEP 4: Add audit trail comment =====
            leave_app.add_comment(
                "Comment",
                f"<b>Leave Type Converted via {self.name}</b><br>"
                f"From: {old_type} ({days} days returned)<br>"
                f"To: {new_type} ({days} days deducted)<br>"
                f"Reason: {self.reason}"
            )
            
            frappe.msgprint(
                _("Successfully converted {0} days from <b>{1}</b> to <b>{2}</b>. Balances updated.").format(
                    days, old_type, new_type
                ),
                indicator="green",
                title=_("Conversion Complete")
            )
        except Exception as e:
            frappe.log_error(
                title="Leave Type Conversion Failed",
                message=f"{self.name}: {str(e)}\n\n{frappe.get_traceback()}"
            )
            frappe.throw(_("Failed to convert leave type. Error logged. Please contact HR. Error: {0}").format(str(e)))
    
    def _reverse_old_leave_ledger(self, leave_app, old_leave_type, days):
        """
        Reverse the leave ledger entry for the old leave type.
        This RETURNS the days to the employee's old leave balance.
        """
        # Find existing ledger entries for this leave application & old type
        existing_entries = frappe.get_all("Leave Ledger Entry",
            filters={
                "transaction_type": "Leave Application",
                "transaction_name": leave_app.name,
                "leave_type": old_leave_type,
                "employee": leave_app.employee,
                "docstatus": 1
            },
            fields=["name", "leaves", "from_date", "to_date"]
        )
        
        if not existing_entries:
            frappe.msgprint(
                _("Warning: No leave ledger entry found for original {0}").format(old_leave_type),
                indicator="orange"
            )
            return
        
        # Create reversal entries (positive leaves = adding back to balance)
        for entry in existing_entries:
            reversal = frappe.get_doc({
                "doctype": "Leave Ledger Entry",
                "employee": leave_app.employee,
                "leave_type": old_leave_type,
                "transaction_type": "Leave Application",
                "transaction_name": leave_app.name,
                "leaves": abs(entry.leaves),  # Positive = return to balance
                "from_date": entry.from_date,
                "to_date": entry.to_date,
                "is_carry_forward": 0,
                "is_expired": 0,
                "is_lwp": 0
            })
            reversal.insert(ignore_permissions=True)
            reversal.submit()
        
        frappe.msgprint(
            _("{0} days returned to {1} balance").format(days, old_leave_type),
            indicator="blue",
            alert=True
        )
    
    def _create_new_leave_ledger(self, leave_app, new_leave_type, days):
        """
        Create a leave ledger entry for the new leave type.
        This DEDUCTS the days from the new leave type's balance.
        """
        new_entry = frappe.get_doc({
            "doctype": "Leave Ledger Entry",
            "employee": leave_app.employee,
            "leave_type": new_leave_type,
            "transaction_type": "Leave Application",
            "transaction_name": leave_app.name,
            "leaves": -1 * abs(days),  # Negative = deduct from balance
            "from_date": leave_app.from_date,
            "to_date": leave_app.to_date,
            "is_carry_forward": 0,
            "is_expired": 0,
            "is_lwp": 0
        })
        new_entry.insert(ignore_permissions=True)
        new_entry.submit()
        
        frappe.msgprint(
            _("{0} days deducted from {1} balance").format(days, new_leave_type),
            indicator="blue",
            alert=True
        )
    
    def notify_employee(self, action):
        """Send notification (only if email configured)"""
        try:
            if not frappe.db.exists("Email Account", {"default_outgoing": 1}):
                return
            
            user_id = frappe.db.get_value("Employee", self.employee, "user_id")
            if not user_id:
                return
            
            frappe.sendmail(
                recipients=[user_id],
                subject=f"Leave Type Conversion {action.title()}: {self.name}",
                message=f"""
                    <p>Dear {self.employee_name},</p>
                    <p>Your leave type conversion request <b>{self.name}</b> has been <b>{action.upper()}</b>.</p>
                    <p>Leave Application: {self.leave_application}</p>
                    <p>From: {self.current_leave_type} (4 days returned)</p>
                    <p>To: {self.new_leave_type} (4 days deducted)</p>
                """
            )
        except Exception as e:
            frappe.log_error(title="Conversion Email Failed", message=f"{self.name}: {str(e)}")