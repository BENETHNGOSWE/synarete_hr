import frappe
import frappe.share

from hrms.hr.doctype.leave_application.leave_application import (
    LeaveApplication as HRMSLeaveApplication,
)


def share_doc_with_approver_safely(doc, user):
    if not user:
        return

    if not frappe.has_permission(
        doc=doc,
        ptype="submit",
        user=user,
        throw=False,
    ):
        frappe.share.add_docshare(
            doc.doctype,
            doc.name,
            user,
            submit=1,
            flags={
                "ignore_share_permission": True,
            },
        )

    previous = doc.get_doc_before_save()

    if not previous:
        return

    old_approver = previous.get("leave_approver")
    new_approver = doc.get("leave_approver")

    if old_approver and old_approver != new_approver:
        frappe.share.remove(
            doc.doctype,
            doc.name,
            old_approver,
            flags={
                "ignore_permissions": True,
            },
        )


class LeaveApplication(HRMSLeaveApplication):
    def on_update(self):
        if self.status == "Open" and self.docstatus < 1:
            if frappe.db.get_single_value(
                "HR Settings",
                "send_leave_notification",
            ):
                self.notify_leave_approver()

        share_doc_with_approver_safely(
            self,
            self.leave_approver,
        )

        self.publish_update()
        self.notify_approval_status()
