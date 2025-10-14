# KSA Accruals

**Developed by ANZAR AHMAD**

The **KSA Accruals App** is a custom ERPNext module designed to automate all HR and finance accrual processes based on Saudi Arabian labor and accounting regulations.  
It eliminates manual calculations by automatically computing, posting, and reconciling monthly accruals directly into the ERPNext General Ledger.

---

## **Overview**

This app provides a structured and automated way to calculate and manage provisions such as:
- End of Service Benefit (EOSB)
- Vacation Accrual
- Air Ticket Accrual
- GOSI (Social Insurance)
- Iqama Renewal Accrual
- Bonus, Rebate, and Audit Fees
- Utility and Rent Accruals

Each accrual type can be configured and posted automatically with proper accounting entries linked to cost centers and employee details.

---

## **Key Features**

- **Auto Calculation of Accruals** (No manual entry required)  
- **Accrual Entry and Recurring Accrual Entry Doctypes**  
- **Monthly and Year-End Accrual Processing**  
- **GOSI and EOSB Integration for Saudi HR**  
- **Custom Dashboard Reports for Accrual Summary and Ledger Tracking**  
- **Automatic Journal Entry Creation (Accrual Entry type)**  
- **After-Install Hook** adds “Accrual Entry” voucher type automatically  
- **Smart Ledger View** directly from Recurring Accrual Entry form  
- **ERPNext v15+ Compatible**

---

## **Installation**

1. Navigate to your Frappe Bench directory:
   cd /home/frappe/frappe-bench
2. Get the app from GitHub:
   bench get-app https://github.com/anzarahmad52/ksa_accruals.git
3. Install the app on your desired site:
   bench --site yoursite.com install-app ksa_accruals
4. Run migrations and restart:
   bench --site yoursite.com migrate
   bench restart


Usage
After installation:
Open Recurring Accrual Entry.
Define your accrual configuration and posting schedule.
Use the Post Accrual Now or Generate Schedule buttons to automate accrual postings.
View related ledger entries instantly using the View Ledger button.

Technical Details

Framework: Frappe / ERPNext v15
Language: Python, JavaScript
License: MIT

Support
For support, customization, or implementation services, contact:

Email: anzarahmad52@gmail.com

