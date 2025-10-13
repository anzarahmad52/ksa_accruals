ksa_accruals – KSA HR & Finance Accruals Automation App

ksa_accruals is a custom ERPNext application developed for Saudi Arabia (KSA) compliance, designed to automate monthly accrual entries for HR and financial provisions such as EOSB, Vacation, Ticket, GOSI, and other liability accounts.
It ensures accurate financial reporting, automatic Journal Entry posting, and compliance with Saudi labor and accounting standards.

Key Features
1. Automated Accrual Posting

Automatically creates Journal Entries for all active accrual schedules.

Supports month-end auto-posting via scheduler.

Manual posting option for next or specific accrual period.

2. Contract-Based Recurring Accruals

Generate accrual schedules between start and end dates.

Supports both Fixed and Pro-rated accrual calculations.

Handles partial months accurately with daily ratio logic.

3. Dynamic Journal Entry Generation

Automatically links Recurring Accrual Entries to Journal Entries.

Adds reference_doctype and reference_name to maintain traceability.

Creates descriptive JE remarks with month and accrual type.

4. Integration with Accounting Reports

“View Ledger” button directly opens filtered General Ledger view.

Shows linked Journal Entries for the selected accrual.

Multi-selection supported from list view (auto-run General Ledger).

5. Scheduler & Automation

Auto-posts due accruals on month-end via background job.

Disables completed entries automatically after all periods posted.

6. Smart Frontend Tools

Custom Frappe Client Scripts for Recurring Accrual Entry:

Generate schedule button

Post accrual now

View ledger (auto-report integration)

Inline row-based JE posting

Supported Accrual Types
Category	Description
EOSB	End of Service Benefits
Vacation Accrual	Leave salary provisions
Ticket Accrual	Annual air ticket allowance
GOSI Accrual	Saudi social insurance
Iqama & Visa Accrual	Residency/work permit provisions
General Ledger Accruals	Rent, Utilities, Audit, Rebate, Interest, etc.
System Workflow

Create Recurring Accrual Entry
→ define type, start & end date, accounts, and total amount.

Click “Generate Schedule”
→ system builds monthly (or yearly) accrual log with pro-rata split.

Post Accrual Now / Auto Month-End Posting
→ Journal Entries created automatically and linked to parent.

View Ledger
→ instantly open ERPNext General Ledger with related vouchers.

Technical Highlights

Built on Frappe Framework & ERPNext v15+

Uses:

frappe.model.document.Document

frappe.call(), frappe.client.get_list()

Background jobs & Scheduler Events

Custom patches ensure old Journal Entries are back-linked.

Modular design: /api/, /doctype/, /patches/, /dashboard/

Installation
cd frappe-bench/apps
git clone https://github.com/anzarahmad52/ksa_accruals.git
bench --site yoursite install-app ksa_accruals
bench migrate
bench build
bench clear-cache

Folder Structure
ksa_accruals/
├── ksa_accruals/
│   ├── doctype/
│   │   └── recurring_accrual_entry/
│   │       ├── recurring_accrual_entry.py
│   │       ├── recurring_accrual_entry.js
│   │       ├── recurring_accrual_entry.json
│   ├── patches/
│   │   └── fix_reference_link.py
│   ├── hooks.py
│   ├── __init__.py
├── setup.py
├── MANIFEST.in
└── README.md

Developed by

Bitvera Technologies
ERPNext Implementation Partner – Saudi Arabia
Lead Developer: Anzar Ahmad

License

This project is licensed under the MIT License – free for commercial and open-source use.
