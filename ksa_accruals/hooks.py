app_name = "ksa_accruals"
app_title = "Ksa Accruals"
app_publisher = "Ksa Accruals"
app_description = "Ksa Accruals"
app_email = "anzarahmad404@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "ksa_accruals",
# 		"logo": "/assets/ksa_accruals/logo.png",
# 		"title": "Ksa Accruals",
# 		"route": "/ksa_accruals",
# 		"has_permission": "ksa_accruals.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ksa_accruals/css/ksa_accruals.css"
# app_include_js = "/assets/ksa_accruals/js/ksa_accruals.js"

# include js, css files in header of web template
# web_include_css = "/assets/ksa_accruals/css/ksa_accruals.css"
# web_include_js = "/assets/ksa_accruals/js/ksa_accruals.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ksa_accruals/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {
#     "Accrual Entry": "public/js/accrual_entry_list.js"
# }
doctype_js = {
    "Accrual Entry": "public/js/accrual_entry.js",
}
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "ksa_accruals/public/icons.svg"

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
# 	"methods": "ksa_accruals.utils.jinja_methods",
# 	"filters": "ksa_accruals.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ksa_accruals.install.before_install"
# after_install = "ksa_accruals.install.after_install"
# Automatically ensure "Accrual Entry" exists in Journal Entry types
after_install = "ksa_accruals.setup.after_install.after_install"


# Uninstallation
# ------------

# before_uninstall = "ksa_accruals.uninstall.before_uninstall"
# after_uninstall = "ksa_accruals.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ksa_accruals.utils.before_app_install"
# after_app_install = "ksa_accruals.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ksa_accruals.utils.before_app_uninstall"
# after_app_uninstall = "ksa_accruals.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ksa_accruals.notifications.get_notification_config"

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
scheduler_events = {
    "daily": [
        "ksa_accruals.api.recurring.generate_recurring_accruals",
        "ksa_accruals.ksa_accruals.doctype.recurring_accrual_entry.recurring_accrual_entry.auto_post_due_accruals"
    ],
    "monthly": [
        "ksa_accruals.api.accrual.process_monthly_accruals"
    ]
}


# ---------------

# scheduler_events = {
# 	"all": [
# 		"ksa_accruals.tasks.all"
# 	],
# 	"daily": [
# 		"ksa_accruals.tasks.daily"
# 	],
# 	"hourly": [
# 		"ksa_accruals.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ksa_accruals.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ksa_accruals.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ksa_accruals.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ksa_accruals.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ksa_accruals.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ksa_accruals.utils.before_request"]
# after_request = ["ksa_accruals.utils.after_request"]

# Job Events
# ----------
# before_job = ["ksa_accruals.utils.before_job"]
# after_job = ["ksa_accruals.utils.after_job"]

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
# 	"ksa_accruals.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
fixtures = [
    {
        "doctype": "Accrual Type",
        "filters": {
            "accrual_type_name": ["like", "Accrued%"]
        }
    },
    {
        "doctype": "Monthly Accrual Estimate"
    },
    {
        "doctype": "Accrual Configuration"
    }
]


