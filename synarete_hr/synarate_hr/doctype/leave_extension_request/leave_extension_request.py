# Copyright (c) 2026, Synarete Tanzania Ltd
# License: MIT

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import date_diff, getdate, add_days


class LeaveExtensionRequest(Document):
    def validate(self):
        self.validate_leave_application()
        self.validate_dates()
        self.calculate_additional_days()
        self.check_leave_balance()
    
    def validate_leave_application(self):
        """Ensure original leave application is valid for extension"""
        if not self.leave_application:
            return
        
        leave_app = frappe.get_doc("Leave Application", self.leave_application)
        
        if leave_app.status != "Approved":
            frappe.throw(
                _("Original Leave Application must be Approved. Current status: {0}").format(leave_app.status)
            )
        
        if leave_app.employee != self.employee:
            frappe.throw(_("The leave application does not belong to this employee."))
        
        today = getdate()
        if getdate(leave_app.to_date) < add_days(today, -7):
            frappe.throw(_("Cannot extend a leave that ended more than 7 days ago."))
    
    def validate_dates(self):
        if not self.new_to_date or not self.original_to_date:
            return
        
        if getdate(self.new_to_date) <= getdate(self.original_to_date):
            frappe.throw(
                _("New To Date ({0}) must be after Original To Date ({1})").format(
                    self.new_to_date, self.original_to_date
                )
            )
    
    def calculate_additional_days(self):
        if self.new_to_date and self.original_to_date:
            self.additional_days = date_diff(self.new_to_date, self.original_to_date)
    
    def check_leave_balance(self):
        if not self.additional_days or self.additional_days <= 0:
            return
        
        try:
            from hrms.hr.doctype.leave_application.leave_application import get_leave_balance_on
            
            balance = get_leave_balance_on(
                employee=self.employee,
                leave_type=self.leave_type,
                date=self.original_to_date
            )
            
            self.available_balance = balance
            
            if self.additional_days > balance:
                frappe.throw(
                    _("Insufficient {0} balance. Available: {1} days, Requested: {2} days").format(
                        self.leave_type, balance, self.additional_days
                    )
                )
        except ImportError:
            self.available_balance = 0
    
    def on_submit(self):
        """Called when document is submitted (docstatus 0 → 1)"""
        # If using workflow, only extend when state is Approved
        # If not using workflow, extend immediately on submit
        workflow_state = getattr(self, 'workflow_state', None)
        
        if workflow_state == "Approved" or not workflow_state:
            self.extend_original_leave()
            self.notify_employee("approved")
    
    def on_cancel(self):
        workflow_state = getattr(self, 'workflow_state', None)
        if workflow_state == "Rejected":
            self.notify_employee("rejected")
    
    def extend_original_leave(self):
        """Update the original leave application with the new to_date"""
        try:
            leave_app = frappe.get_doc("Leave Application", self.leave_application)
            old_to_date = leave_app.to_date
            
            leave_app.flags.ignore_validate_update_after_submit = True
            leave_app.flags.ignore_permissions = True
            
            leave_app.to_date = self.new_to_date
            leave_app.total_leave_days = (leave_app.total_leave_days or 0) + self.additional_days
            leave_app.save()
            
            leave_app.add_comment(
                "Comment",
                f"Leave extended via {self.name}: To Date changed from {old_to_date} to {self.new_to_date} (+{self.additional_days} days)"
            )
            
            frappe.msgprint(
                _("Leave Application {0} extended to {1}").format(self.leave_application, self.new_to_date),
                indicator="green",
                alert=True
            )
        except Exception as e:
            frappe.log_error(title="Leave Extension Failed", message=f"{self.name}: {str(e)}")
            frappe.throw(_("Failed to update original Leave Application. Contact HR."))
    
    def notify_employee(self, action):
        """Send notification to employee about extension status"""
        try:
            # Check if any email account is configured before attempting to send
            if not frappe.db.exists("Email Account", {"default_outgoing": 1}):
                # Silently skip if no email account configured (e.g., local dev)
                return
            
            user_id = frappe.db.get_value("Employee", self.employee, "user_id")
            if not user_id:
                return
            
            frappe.sendmail(
                recipients=[user_id],
                subject=f"Leave Extension {action.title()}: {self.name}",
                message=f"""
                    <p>Dear {self.employee_name},</p>
                    <p>Your leave extension request <b>{self.name}</b> has been <b>{action.upper()}</b>.</p>
                    <p>Original Leave: {self.leave_application}</p>
                    <p>Extension Days: {self.additional_days}</p>
                    <p>New To Date: {self.new_to_date}</p>
                """
            )
        except Exception as e:
            # Log but don't fail
            frappe.log_error(
                title="Leave Extension Email Failed",
                message=f"{self.name}: {str(e)}"
            )