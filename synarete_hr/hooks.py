app_name = "synarete_hr"
app_title = "Synarate HR"
app_publisher = "Synarate LTD"
app_description = "Custom Hr module for synarate leave management"
app_email = "benethemmanueli1701@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "synarete_hr",
# 		"logo": "/assets/synarete_hr/logo.png",
# 		"title": "Synarate HR",
# 		"route": "/synarete_hr",
# 		"has_permission": "synarete_hr.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/synarete_hr/css/synarete_hr.css"
# app_include_js = "/assets/synarete_hr/js/synarete_hr.js"

# include js, css files in header of web template
# web_include_css = "/assets/synarete_hr/css/synarete_hr.css"
# web_include_js = "/assets/synarete_hr/js/synarete_hr.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "synarete_hr/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "synarete_hr/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "synarete_hr.utils.jinja_methods",
# 	"filters": "synarete_hr.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "synarete_hr.install.before_install"
# after_install = "synarete_hr.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "synarete_hr.uninstall.before_uninstall"
# after_uninstall = "synarete_hr.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "synarete_hr.utils.before_app_install"
# after_app_install = "synarete_hr.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "synarete_hr.utils.before_app_uninstall"
# after_app_uninstall = "synarete_hr.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "synarete_hr.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"synarete_hr.tasks.all"
# 	],
# 	"daily": [
# 		"synarete_hr.tasks.daily"
# 	],
# 	"hourly": [
# 		"synarete_hr.tasks.hourly"
# 	],
# 	"weekly": [
# 		"synarete_hr.tasks.weekly"
# 	],
# 	"monthly": [
# 		"synarete_hr.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "synarete_hr.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
    "hrms.hr.doctype.leave_application.leave_application.get_leave_details":
        "synarete_hr.synarate_hr.api.leave_application.get_leave_details",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "synarete_hr.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["synarete_hr.utils.before_request"]
# after_request = ["synarete_hr.utils.after_request"]

# Job Events
# ----------
# before_job = ["synarete_hr.utils.before_job"]
# after_job = ["synarete_hr.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"synarete_hr.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

# Fixtures - Auto-exported to JSON and imported on `bench migrate` in production
# This is how UI-created configurations travel to production
# Fixtures - All customizations that travel to production
fixtures = [
    # ===== CUSTOM FIELDS =====
    # AUTO-DETECT: Any field starting with "custom_" on our target DocTypes
    # New fields automatically included in future exports
    {
        "dt": "Custom Field",
        "filters": [
            ["dt", "in", [
                "Employee",
                "Leave Application",
                "Leave Allocation",
                "Leave Extension Request",
                "Leave Type Conversion Request"
            ]],
            ["fieldname", "like", "custom_%"]
        ]
    },
    
    # ===== PROPERTY SETTERS =====
    # For section renames, hidden fields, etc.
    {
        "dt": "Property Setter",
        "filters": [
            ["doc_type", "in", [
                "Employee",
                "Leave Application",
                "Leave Allocation",
                "Leave Extension Request",
                "Leave Type Conversion Request"
            ]]
        ]
    },
    
    # ===== CUSTOM ROLES =====
    {
        "dt": "Role",
        "filters": [
            ["name", "in", [
                "Supervisor",
                "Operations Manager",
                "General Manager",
                "Department Manager",
                "Ops Leads",
                "Ops Manager",
                "MD"
            ]]
        ]
    },
    
    # ===== LEAVE TYPES (only our new ones) =====
    {
        "dt": "Leave Type",
        "filters": [
            ["name", "in", [
                "Bereavement Leave",
                "Compassionate Leave"
            ]]
        ]
    },
    
    # ===== WORKFLOWS =====
    # AUTO-DETECT: All workflows for our DocTypes
    {
        "dt": "Workflow",
        "filters": [
            ["document_type", "in", [
                "Leave Application",
                "Leave Extension Request",
                "Leave Type Conversion Request"
            ]]
        ]
    },
    
    # ===== WORKFLOW STATES =====
    # Include all states our workflows use
    {
        "dt": "Workflow State",
        "filters": [
            ["name", "in", [
                "Draft",
                "Pending Supervisor",
                "Pending Operations Manager",
                "Pending Department Manager",
                "Pending Ops Leads",
                "Pending Ops Manager",
                "Pending GM",
                "Pending HR",
                "Approved",
                "Rejected"
            ]]
        ]
    },
    
    # ===== WORKFLOW ACTIONS =====
    {
        "dt": "Workflow Action Master",
        "filters": [
            ["name", "in", [
                "Submit",
                "Approve",
                "Reject",
                "Forward",
                "Forward to Ops Manager",
                "Approve (Skip GM)",
                "Escalate to GM/MD"
            ]]
        ]
    },
    
    # ===== SERVER SCRIPTS =====
    # AUTO-DETECT: All scripts from our module
    {
        "dt": "Server Script",
        "filters": [
            ["module", "=", "Synarate HR"]
        ]
    },
    
    # ===== CLIENT SCRIPTS =====
    # AUTO-DETECT: All client scripts on our target DocTypes
    {
        "dt": "Client Script",
        "filters": [
            ["dt", "in", [
                "Employee",
                "Leave Application",
                "Leave Extension Request",
                "Leave Type Conversion Request",
                "Leave Handover Suggestion"
            ]]
        ]
    },
    
    # ===== CUSTOM DOCPERMS =====
    {
        "dt": "Custom DocPerm",
        "filters": [
            ["parent", "in", [
                "Leave Application",
                "Leave Allocation",
                "Leave Extension Request",
                "Leave Type Conversion Request"
            ]]
        ]
    },
    
    # ===== NUMBER CARDS =====
    # AUTO-DETECT: All cards on our DocTypes
    {
        "dt": "Number Card",
        "filters": [
            ["document_type", "in", ["Leave Application", "Employee"]]
        ]
    },
    
    # ===== DASHBOARD CHARTS =====
    # AUTO-DETECT: All charts from our module
    {
        "dt": "Dashboard Chart",
        "filters": [
            ["module", "=", "Synarate HR"]
        ]
    },
    
    # ===== WORKSPACES =====
    # AUTO-DETECT: All workspaces from our module
    {
        "dt": "Workspace",
        "filters": [
            ["module", "=", "Synarate HR"]
        ]
    },
    
    # ===== REPORTS =====
    # AUTO-DETECT: All reports from our module
    {
        "dt": "Report",
        "filters": [
            ["module", "=", "Synarate HR"]
        ]
    }
]
# Override Leave Application to handle DocShare safely during workflow
override_doctype_class = {
    "Leave Application": "synarete_hr.synarate_hr.overrides.leave_application.LeaveApplication",
}
