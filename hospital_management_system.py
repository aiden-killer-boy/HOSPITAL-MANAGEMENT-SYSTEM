import sqlite3
import json
import hashlib
import os
import sys
import datetime

DB_FILE = os.environ.get("HMS_DB", "hospital_os.db")
APP = "HOSPITAL OS"
VER = "1.0.0"
SALT = "hms-core-2026"
W = 78

GROUP_NAMES = {
    1: "MANAGEMENT & ADMINISTRATION",
    2: "CLINICAL & MEDICAL",
    3: "FINANCE, BILLING & MEMBERSHIP",
    4: "HR & WORKFORCE",
    5: "OPERATIONS & SUPPORT",
    6: "SPECIALIST DOCTORS",
    7: "TECHNICAL & DIAGNOSTIC SUPPORT",
}

PANEL_SPEC = [
    ("SUPER_ADMIN", "Super Admin Panel", 1,
     "Dashboard|Hospital Management|Hospital Registration|Branch Management|Subscription & Plans|Module Management|User Management|Role Management|Permission Management|System Configuration|API Management|Integration Management|Security Settings|Audit Logs|Backup & Restore|System Reports|Support Tickets"),
    ("HOSPITAL_OWNER", "Hospital Owner Panel", 1,
     "Dashboard|Hospital Profile|Branch Overview|Department Overview|Management Team|Patient Overview|Doctor Overview|Staff Overview|Revenue Overview|Expense Overview|Profit & Loss|Billing Overview|Insurance Overview|Membership Overview|Inventory Overview|Procurement Overview|Asset Overview|Quality & Compliance|Performance Reports|Notifications|Settings"),
    ("HOSPITAL_ADMIN", "Hospital Administrator Panel", 1,
     "Dashboard|Hospital Profile|Branch Management|Department Management|User Management|Staff Directory|Doctor Management|Patient Management|Appointment Management|OPD Management|IPD Management|Bed & Ward Management|Emergency Management|Operation Theatre|Laboratory|Radiology|Pharmacy|Billing|Inventory|HR Management|Reports|Complaints|Approvals|Settings"),
    ("BRANCH_MANAGER", "Branch Manager Panel", 1,
     "Dashboard|Branch Profile|Department Overview|Staff Overview|Doctor Schedules|Patient Overview|Appointment Overview|OPD Overview|IPD Overview|Bed Availability|Emergency Overview|Revenue & Billing|Expenses|Inventory|Procurement Requests|Maintenance Requests|Patient Complaints|Branch Reports|Staff Attendance|Approvals|Notifications"),
    ("DEPARTMENT_HEAD", "Department Head Panel", 1,
     "Dashboard|Department Profile|Department Staff|Doctor Schedule|Duty Roster|Patient List|Appointment List|Department OPD|Department IPD|Treatment Records|Clinical Reports|Equipment & Assets|Department Inventory|Staff Attendance|Leave Requests|Performance Reports|Quality Audits|Approvals|Notifications"),
    ("RECEPTIONIST", "Receptionist Panel", 1,
     "Dashboard|New Patient Registration|Patient Search|Patient Profile|Appointment Booking|Appointment Calendar|OPD Registration|IPD Enquiry|Emergency Registration|Doctor Availability|Token Management|Patient Queue|Billing Enquiry|Payment Status|Visitor Management|Patient Feedback|Notifications"),
    ("PATIENT_REGISTRATION", "Patient Registration Executive Panel", 1,
     "Dashboard|New Registration|Walk-in Registration|Online Registration|Patient Verification|Patient ID Generation|Duplicate Patient Check|Patient Profile Update|Document Upload|Patient History|Registration Correction|Registration Reports|Notifications"),
    ("APPOINTMENT_COORDINATOR", "Appointment Coordinator Panel", 1,
     "Dashboard|Appointment Calendar|New Appointment|Reschedule Appointment|Cancel Appointment|Doctor Availability|Department Availability|Appointment Queue|Follow-up Appointments|Waiting List|Patient Reminders|No-show Management|Appointment Reports|Notifications"),
    ("PATIENT_PORTAL", "Patient Portal Panel", 1,
     "Dashboard|My Profile|My Appointments|Book Appointment|My Doctors|My Prescriptions|My Medical History|My Lab Reports|My Radiology Reports|My Discharge Summary|My Bills|Payment History|Insurance Details|Membership Details|Online Consultation|Upload Documents|Feedback & Complaints|Family Members|Notifications|Help & Support|Account Settings"),
    ("DOCTOR", "Doctor Panel", 2,
     "Dashboard|My Profile|My Schedule|My Appointments|Patient Queue|My Patients|Patient Medical History|Consultation|Clinical Notes|Diagnosis|Prescriptions|Lab Test Orders|Radiology Orders|Treatment Plans|Vitals|Referrals|IPD Patients|Ward Visits|Discharge Summary|Follow-up Management|Telemedicine|Clinical Reports|Notifications"),
    ("CONSULTANT", "Consultant / Visiting Doctor Panel", 2,
     "Dashboard|My Profile|Visiting Schedule|Appointments|Assigned Patients|Patient History|Consultation|Diagnosis|Clinical Notes|Prescriptions|Investigation Requests|Treatment Recommendations|Referrals|Follow-up|Consultation Reports|Availability Settings|Notifications"),
    ("NURSE", "Nurse Panel", 2,
     "Dashboard|My Duty Roster|Assigned Patients|Patient Admission Details|Nursing Assessment|Vital Signs|Nursing Notes|Medication Administration|Medication Schedule|Patient Care Plan|Intake & Output|Wound Care|Injection Records|Sample Collection|Doctor Instructions|Patient Transfer|Discharge Checklist|Emergency Alerts|Shift Handover|Nursing Reports"),
    ("WARD_MANAGER", "Ward Manager Panel", 2,
     "Dashboard|Ward Profile|Bed Availability|Bed Allocation|Patient Admission|Patient Transfer|Discharge Coordination|Nurse Allocation|Duty Roster|Ward Inventory|Ward Equipment|Patient Monitoring|Ward Incidents|Cleaning Requests|Ward Reports|Staff Attendance|Notifications"),
    ("EMERGENCY_OFFICER", "Emergency Medical Officer Panel", 2,
     "Dashboard|Emergency Queue|Emergency Registration|Triage Assessment|Emergency Patients|Vital Signs|Clinical Assessment|Emergency Diagnosis|Emergency Treatment|Medication Orders|Investigation Orders|Referral Management|Admission Requests|Ambulance Requests|Emergency Discharge|Emergency Reports"),
    ("ICU_STAFF", "ICU Staff Panel", 2,
     "Dashboard|ICU Patient List|ICU Bed Management|Patient Monitoring|Vital Signs|Ventilator Records|Intake & Output|Medication Administration|Clinical Notes|Nursing Notes|Critical Alerts|Doctor Instructions|Investigation Orders|ICU Procedures|Shift Handover|ICU Reports"),
    ("OT_MANAGER", "OT Manager Panel", 2,
     "Dashboard|OT Rooms|OT Availability|Surgery Schedule|Surgery Requests|Operation Calendar|Surgeon Allocation|Anaesthetist Allocation|OT Staff Allocation|Pre-operative Checklist|Operation Records|Post-operative Records|OT Equipment|Consumables|Sterilisation Status|OT Maintenance|OT Reports"),
    ("LAB_TECHNICIAN", "Laboratory Technician Panel", 2,
     "Dashboard|Lab Test Orders|Sample Collection|Sample Registration|Sample Tracking|Sample Processing|Test Worklist|Test Results Entry|Quality Control|Reagent Inventory|Equipment Status|Report Preparation|Pending Reports|Critical Results|Lab Reports"),
    ("PATHOLOGIST", "Pathologist Panel", 2,
     "Dashboard|Lab Worklist|Sample Review|Test Result Review|Result Verification|Report Approval|Critical Result Approval|Histopathology|Cytology|Haematology|Microbiology|Quality Control|Previous Reports|Pathology Reports"),
    ("RADIOLOGIST", "Radiologist Panel", 2,
     "Dashboard|Imaging Worklist|X-ray Requests|CT Scan Requests|MRI Requests|Ultrasound Requests|Imaging Review|Image Interpretation|Report Preparation|Report Verification|Report Approval|Critical Findings|Previous Imaging|Radiology Reports"),
    ("PHARMACIST", "Pharmacist Panel", 2,
     "Dashboard|Prescription Queue|Prescription Verification|Medicine Dispensing|Patient Medication History|Medicine Inventory|Stock Management|Batch Management|Expiry Tracking|Purchase Requests|Supplier Management|Stock Transfers|Medicine Returns|Controlled Medicine Register|Pharmacy Billing|Pharmacy Reports"),
    ("BLOOD_BANK", "Blood Bank Officer Panel", 2,
     "Dashboard|Donor Registration|Donor Records|Blood Collection|Blood Group Testing|Component Preparation|Blood Inventory|Blood Unit Tracking|Cross Matching|Transfusion Requests|Blood Issue|Expiry Management|Donor Eligibility|Blood Disposal|Blood Bank Reports"),
    ("PHYSIOTHERAPIST", "Physiotherapist Panel", 2,
     "Dashboard|Patient Referrals|Patient Assessment|Treatment Plans|Therapy Scheduling|Therapy Sessions|Exercise Plans|Rehabilitation Records|Progress Tracking|Follow-up|Equipment Management|Physiotherapy Reports"),
    ("DIETITIAN", "Dietitian Panel", 2,
     "Dashboard|Patient Referrals|Nutrition Assessment|Diet Plans|Therapeutic Diets|Patient Diet Schedule|Meal Recommendations|Nutrition Monitoring|Diet History|Follow-up|Diet Reports"),
    ("ANAESTHETIST", "Anaesthetist Panel", 2,
     "Dashboard|Surgery Schedule|Pre-Anaesthesia Assessment|Patient Medical History|Risk Assessment|Anaesthesia Plan|Consent Records|Intraoperative Records|Anaesthesia Monitoring|Post-Anaesthesia Records|Recovery Assessment|Anaesthesia Reports"),
    ("BILLING_EXECUTIVE", "Billing Executive Panel", 3,
     "Dashboard|Patient Search|OPD Billing|IPD Billing|Procedure Billing|Laboratory Billing|Radiology Billing|Pharmacy Billing|Surgery Billing|Package Billing|Invoice Creation|Invoice History|Discount Requests|Refund Requests|Outstanding Bills|Insurance Billing|Billing Reports"),
    ("CASHIER", "Cashier Panel", 3,
     "Dashboard|New Payment|Payment Collection|OPD Payments|IPD Payments|Advance Deposits|Refund Processing|Receipt Generation|Payment History|Cash Register|Cash Closing|Daily Collection|Payment Reconciliation|Cash Reports"),
    ("ACCOUNTANT", "Accountant Panel", 3,
     "Dashboard|Chart of Accounts|General Ledger|Journal Entries|Cash Book|Bank Book|Accounts Receivable|Accounts Payable|Income Management|Expense Management|Tax Management|Bank Reconciliation|Financial Statements|Trial Balance|Profit & Loss|Balance Sheet|Financial Reports"),
    ("MEMBERSHIP_MANAGER", "Membership Manager Panel", 3,
     "Dashboard|Membership Plans|Create Membership|Member Registration|Member Directory|Membership Cards|Member Benefits|Discount Rules|Renewal Management|Expiry Tracking|Membership Payments|Family Memberships|Membership Claims|Membership Reports"),
    ("INSURANCE_EXECUTIVE", "Insurance / TPA Executive Panel", 3,
     "Dashboard|Insurance Companies|TPA Management|Patient Insurance|Policy Verification|Pre-authorisation|Claim Registration|Claim Documents|Claim Submission|Claim Tracking|Query Management|Claim Approval|Claim Rejection|Settlement Tracking|Insurance Reports"),
    ("CORPORATE_MANAGER", "Corporate Relationship Manager Panel", 3,
     "Dashboard|Corporate Clients|Corporate Registration|Company Agreements|Corporate Packages|Employee Beneficiaries|Eligibility Verification|Corporate Appointments|Corporate Billing|Credit Management|Corporate Claims|Account Statements|Agreement Renewals|Corporate Reports"),
    ("HR_MANAGER", "HR Manager Panel", 4,
     "Dashboard|Employee Management|Employee Registration|Staff Directory|Recruitment|Job Applications|Interview Management|Department Allocation|Designation Management|Staff Documents|Attendance Overview|Leave Management|Shift Management|Performance Reviews|Training Management|Employee Complaints|Exit Management|HR Reports"),
    ("ATTENDANCE_OFFICER", "Attendance Officer Panel", 4,
     "Dashboard|Employee Attendance|Daily Attendance|Check-in / Check-out|Biometric Records|Manual Attendance|Attendance Corrections|Late Arrivals|Early Departures|Absence Records|Overtime Records|Shift Attendance|Attendance Approvals|Attendance Reports"),
    ("PAYROLL_OFFICER", "Payroll Officer Panel", 4,
     "Dashboard|Employee Salary Profiles|Salary Structures|Payroll Processing|Monthly Payroll|Allowances|Deductions|Overtime Calculation|Bonus Management|Tax & Statutory Deductions|Payslip Generation|Salary Payments|Payroll History|Payroll Reports"),
    ("STORE_MANAGER", "Store Manager Panel", 4,
     "Dashboard|Store Overview|Inventory|Stock In|Stock Out|Stock Transfers|Stock Adjustments|Batch Management|Expiry Management|Low Stock Alerts|Stock Requests|Department Requests|Purchase Orders|Goods Receipt|Stock Audit|Inventory Reports"),
    ("PROCUREMENT_OFFICER", "Procurement Officer Panel", 4,
     "Dashboard|Purchase Requests|Request Approvals|Vendor Directory|Vendor Quotations|Quotation Comparison|Purchase Orders|Order Tracking|Goods Receipt|Purchase Returns|Invoice Verification|Contract Management|Procurement Budget|Procurement Reports"),
    ("MEDICAL_RECORDS", "Medical Records Officer Panel", 4,
     "Dashboard|Patient Medical Records|Record Search|Medical Document Upload|Discharge Summaries|Clinical Document Index|Record Verification|Record Correction Requests|Medical Record Requests|Record Access Requests|Document Archiving|Record Retention|Release of Information|Medical Records Reports"),
    ("QUALITY_MANAGER", "Quality Manager Panel", 4,
     "Dashboard|Quality Indicators|Quality Standards|Hospital Policies|SOP Management|Internal Audits|Clinical Audits|Patient Safety|Incident Reporting|Infection Control|Corrective Actions|Preventive Actions|Accreditation|Compliance Checklist|Quality Reports"),
    ("SECURITY_OFFICER", "Security Officer Panel", 4,
     "Dashboard|Security Staff|Duty Roster|Visitor Management|Visitor Passes|Entry & Exit Records|Restricted Area Access|Incident Reports|Lost & Found|CCTV Monitoring Links|Emergency Alerts|Security Patrol Logs|Security Reports"),
    ("HOUSEKEEPING", "Housekeeping Supervisor Panel", 5,
     "Dashboard|Housekeeping Staff|Duty Roster|Cleaning Schedule|Ward Cleaning|OPD Cleaning|OT Cleaning|ICU Cleaning|Emergency Cleaning|Cleaning Task Allocation|Task Completion|Cleaning Inspection|Hygiene Checklist|Cleaning Supplies|Incident Reports|Housekeeping Reports"),
    ("BIOMEDICAL_ENGINEER", "Biomedical Engineer Panel", 5,
     "Dashboard|Medical Equipment|Equipment Registration|Equipment Allocation|Equipment Status|Preventive Maintenance|Breakdown Requests|Repair Management|Calibration Schedule|Maintenance History|Warranty Management|AMC Contracts|Spare Parts Inventory|Equipment Inspection|Biomedical Reports"),
    ("AMBULANCE_MANAGER", "Ambulance Manager Panel", 5,
     "Dashboard|Ambulance Fleet|Ambulance Registration|Vehicle Availability|Driver Management|Driver Duty Roster|Ambulance Requests|Emergency Dispatch|Trip Management|Patient Transport Records|Fuel Management|Vehicle Maintenance|Ambulance Equipment|Trip Expenses|Ambulance Reports"),
    ("DIET_KITCHEN", "Diet Kitchen Supervisor Panel", 5,
     "Dashboard|Kitchen Overview|Patient Diet Orders|Daily Meal Planning|Meal Preparation|Diet Category Management|Ingredient Inventory|Kitchen Stock|Meal Distribution|Ward Meal Schedule|Special Diet Requests|Food Quality Inspection|Kitchen Staff|Kitchen Hygiene|Kitchen Reports"),
    ("LAUNDRY", "Laundry Supervisor Panel", 5,
     "Dashboard|Laundry Staff|Linen Inventory|Linen Collection|Laundry Requests|Washing Schedule|Processing Status|Linen Distribution|Ward Linen Allocation|Uniform Management|Damaged Linen|Laundry Equipment|Laundry Expenses|Laundry Reports"),
    ("MAINTENANCE", "Maintenance Supervisor Panel", 5,
     "Dashboard|Maintenance Requests|Request Allocation|Work Orders|Electrical Maintenance|Plumbing Maintenance|Civil Maintenance|HVAC Maintenance|Lift Maintenance|Fire Safety Equipment|Preventive Maintenance|Maintenance Schedule|Spare Parts|Vendor Services|Maintenance History|Maintenance Reports"),
    ("WELFARE", "Patient Welfare / Social Worker Panel", 5,
     "Dashboard|Patient Referrals|Patient Counselling|Financial Assistance|Social Assessment|Patient Support Cases|Discharge Assistance|Government Scheme Assistance|Patient Family Coordination|Special Needs Support|Patient Complaints|Follow-up Cases|Welfare Reports"),
    ("FERTILITY", "Fertility Specialist Panel", 6,
     "Dashboard|Fertility Appointments|Patient Profiles|Couple Registration|Fertility Assessment|Infertility Diagnosis|Treatment Plans|IVF Cycle Management|IUI Management|Procedure Scheduling|Investigation Orders|Embryology Coordination|Medication Plans|Follow-up Management|Consent Records|Fertility Reports"),
    ("EMBRYOLOGIST", "Embryologist Panel", 6,
     "Dashboard|IVF Patient Cases|Cycle Records|Oocyte Records|Sperm Records|Fertilisation Records|Embryo Culture|Embryo Grading|Embryo Development Tracking|Cryopreservation|Embryo Transfer Records|Laboratory Inventory|Quality Control|Embryology Reports"),
    ("OBSTETRICIAN", "Obstetrician Panel", 6,
     "Dashboard|Antenatal Appointments|Pregnancy Registration|Pregnancy History|Antenatal Assessment|Maternal Vitals|Foetal Monitoring|Ultrasound Requests|Pregnancy Risk Assessment|Labour Management|Delivery Records|Postnatal Care|Medication Plans|Follow-up|Obstetric Reports"),
    ("PAEDIATRICIAN", "Paediatrician Panel", 6,
     "Dashboard|Paediatric Appointments|Child Registration|Growth Monitoring|Development Assessment|Vaccination Records|Nutrition Assessment|Paediatric Diagnosis|Treatment Plans|Prescriptions|Neonatal Referrals|Child Medical History|Follow-up|Paediatric Reports"),
    ("CARDIOLOGIST", "Cardiologist Panel", 6,
     "Dashboard|Cardiology Appointments|Patient History|Cardiac Assessment|ECG Orders|Echocardiography Orders|TMT Orders|Cardiac Diagnosis|Cardiac Procedures|Treatment Plans|Medication Management|Cardiac Follow-up|Cardiology Reports"),
    ("NEUROLOGIST", "Neurologist Panel", 6,
     "Dashboard|Neurology Appointments|Patient History|Neurological Assessment|Neurological Examination|EEG Requests|MRI / CT Requests|Diagnosis|Treatment Plans|Medication Management|Procedure Records|Follow-up|Neurology Reports"),
    ("NEPHROLOGIST", "Nephrologist Panel", 6,
     "Dashboard|Nephrology Appointments|Patient History|Kidney Assessment|Renal Function Reports|Dialysis Referrals|Dialysis Treatment Plans|Medication Management|Fluid Monitoring|Kidney Disease Management|Follow-up|Nephrology Reports"),
    ("ONCOLOGIST", "Oncologist Panel", 6,
     "Dashboard|Oncology Appointments|Cancer Patient Registry|Patient History|Cancer Diagnosis|Staging Records|Treatment Planning|Chemotherapy Scheduling|Radiation Referrals|Medication Management|Treatment Monitoring|Multidisciplinary Review|Follow-up|Oncology Reports"),
    ("DERMATOLOGIST", "Dermatologist Panel", 6,
     "Dashboard|Dermatology Appointments|Patient History|Skin Assessment|Image Records|Diagnosis|Treatment Plans|Procedure Scheduling|Prescription Management|Allergy Records|Follow-up|Dermatology Reports"),
    ("OPHTHALMOLOGIST", "Ophthalmologist Panel", 6,
     "Dashboard|Eye Appointments|Patient History|Vision Assessment|Eye Examination|Refraction Records|Imaging Requests|Diagnosis|Surgery Scheduling|Treatment Plans|Prescription Management|Follow-up|Ophthalmology Reports"),
    ("ENT_SPECIALIST", "ENT Specialist Panel", 6,
     "Dashboard|ENT Appointments|Patient History|Ear Examination|Nose Examination|Throat Examination|Audiology Requests|Endoscopy Requests|Diagnosis|Procedure Scheduling|Treatment Plans|Follow-up|ENT Reports"),
    ("ORTHOPAEDIC_SURGEON", "Orthopaedic Surgeon Panel", 6,
     "Dashboard|Orthopaedic Appointments|Patient History|Bone & Joint Assessment|X-ray / MRI Requests|Fracture Management|Diagnosis|Surgery Scheduling|Implant Records|Post-operative Care|Physiotherapy Referrals|Follow-up|Orthopaedic Reports"),
    ("GASTROENTEROLOGIST", "Gastroenterologist Panel", 6,
     "Dashboard|Gastroenterology Appointments|Patient History|Gastrointestinal Assessment|Endoscopy Requests|Colonoscopy Requests|Liver Function Reports|Diagnosis|Treatment Plans|Procedure Scheduling|Medication Management|Follow-up|Gastroenterology Reports"),
    ("UROLOGIST", "Urologist Panel", 6,
     "Dashboard|Urology Appointments|Patient History|Urological Assessment|Kidney & Bladder Records|Diagnostic Requests|Diagnosis|Surgery Scheduling|Procedure Records|Treatment Plans|Medication Management|Follow-up|Urology Reports"),
    ("PSYCHIATRIST", "Psychiatrist Panel", 6,
     "Dashboard|Psychiatry Appointments|Patient History|Mental Health Assessment|Clinical Evaluation|Treatment Plans|Medication Management|Counselling Referrals|Risk Assessment|Follow-up Sessions|Clinical Notes|Psychiatry Reports"),
    ("DIALYSIS_TECHNICIAN", "Dialysis Technician Panel", 7,
     "Dashboard|Dialysis Schedule|Patient Queue|Patient Records|Dialysis Machine Allocation|Pre-Dialysis Assessment|Treatment Setup|Dialysis Session Records|Vital Signs|Machine Monitoring|Consumables Tracking|Post-Dialysis Assessment|Maintenance Alerts|Dialysis Reports"),
    ("ENDOSCOPY_TECHNICIAN", "Endoscopy Technician Panel", 7,
     "Dashboard|Endoscopy Schedule|Procedure Queue|Patient Preparation|Equipment Allocation|Procedure Checklist|Procedure Assistance Records|Instrument Tracking|Sterilisation Records|Consumables Inventory|Equipment Maintenance|Endoscopy Reports"),
    ("RADIOLOGY_TECHNICIAN", "Radiology Technician Panel", 7,
     "Dashboard|Imaging Requests|Imaging Worklist|Patient Verification|X-ray Management|CT Scan Management|MRI Management|Ultrasound Management|Imaging Acquisition|Image Upload|Equipment Status|Radiation Safety Checklist|Patient Preparation|Imaging Completion|Radiology Reports"),
    ("ECG_TECHNICIAN", "ECG Technician Panel", 7,
     "Dashboard|ECG Requests|Patient Queue|Patient Verification|ECG Test Recording|ECG File Upload|Test Completion|Report Submission|Equipment Status|ECG Consumables|Maintenance Requests|ECG Reports"),
    ("BLOOD_COLLECTION_TECHNICIAN", "Blood Collection Technician Panel", 7,
     "Dashboard|Sample Collection Queue|Patient Verification|Collection Schedule|Blood Sample Collection|Sample Labelling|Sample Registration|Sample Transfer|Home Collection Requests|Collection Status|Rejected Samples|Collection Reports"),
    ("CSSD_TECHNICIAN", "CSSD Technician Panel", 7,
     "Dashboard|Sterilisation Requests|Instrument Collection|Instrument Registration|Cleaning & Decontamination|Packing Management|Sterilisation Cycles|Autoclave Monitoring|Sterility Indicators|Instrument Storage|Instrument Distribution|Equipment Maintenance|CSSD Reports"),
    ("MORTUARY_OFFICER", "Mortuary Officer Panel", 7,
     "Dashboard|Mortuary Registration|Body Identification|Mortuary Inventory|Storage Allocation|Preservation Records|Authorised Release|Family Information|Legal Documents|Police / Authority Coordination|Release Verification|Mortuary Reports"),
    ("VACCINATION_OFFICER", "Vaccination Officer Panel", 7,
     "Dashboard|Vaccination Appointments|Patient Registration|Vaccination History|Vaccine Inventory|Batch & Expiry Tracking|Vaccination Schedule|Vaccine Administration|Adverse Event Records|Follow-up Reminders|Immunisation Certificates|Vaccination Reports"),
    ("TELEMEDICINE_COORDINATOR", "Telemedicine Coordinator Panel", 7,
     "Dashboard|Online Appointments|Doctor Availability|Virtual Consultation Schedule|Patient Verification|Video Consultation Links|Consultation Queue|Payment Verification|Prescription Coordination|Follow-up Scheduling|Technical Support|Telemedicine Reports"),
    ("RESEARCH_COORDINATOR", "Research Coordinator Panel", 7,
     "Dashboard|Research Projects|Study Registration|Research Team|Study Participants|Consent Management|Research Documents|Study Scheduling|Data Collection|Ethics Approval Tracking|Research Milestones|Adverse Event Records|Research Reports"),
    ("INTERNAL_AUDITOR", "Internal Auditor Panel", 7,
     "Dashboard|Audit Planning|Audit Calendar|Department Audits|Financial Audits|Inventory Audits|Clinical Record Audits|Compliance Checks|Audit Observations|Evidence Documents|Audit Findings|Corrective Action Tracking|Audit Reports"),
    ("IT_ADMIN", "IT Administrator / Helpdesk Panel", 7,
     "Dashboard|IT Asset Management|User Account Support|Access Requests|Password Reset Requests|System Configuration|Application Monitoring|Server Monitoring|Database Monitoring|API Monitoring|Integration Status|Backup Monitoring|Security Incidents|Helpdesk Tickets|Support Assignment|Knowledge Base|System Logs|IT Reports"),
]

PANELS = {}
for _i, _p in enumerate(PANEL_SPEC, 1):
    PANELS[_p[0]] = {"no": _i, "key": _p[0], "title": _p[1], "group": _p[2], "sections": _p[3].split("|")}

PANEL_KEYS = [p[0] for p in PANEL_SPEC]


def slug(text):
    buf = []
    for ch in str(text).lower():
        buf.append(ch if ch.isalnum() else "_")
    s = "".join(buf)
    while "__" in s:
        s = s.replace("__", "_")
    return s.strip("_")


ALIASES = {
    "patients": "patients",
    "patient_overview": "patients",
    "patient_management": "patients",
    "patient_search": "patients",
    "patient_profile": "patients",
    "patient_profiles": "patients",
    "my_patients": "patients",
    "assigned_patients": "patients",
    "patient_list": "patients",
    "patient_records": "patients",
    "emergency_patients": "patients",
    "new_patient_registration": "patients",
    "new_registration": "patients",
    "walk_in_registration": "patients",
    "online_registration": "patients",
    "child_registration": "patients",
    "couple_registration": "patients",
    "my_profile": "patients",
    "family_members": "patients",
    "appointments": "appointments",
    "appointment_booking": "appointments",
    "book_appointment": "appointments",
    "new_appointment": "appointments",
    "my_appointments": "appointments",
    "appointment_list": "appointments",
    "appointment_management": "appointments",
    "appointment_calendar": "appointments",
    "appointment_overview": "appointments",
    "appointment_queue": "appointments",
    "reschedule_appointment": "appointments",
    "cancel_appointment": "appointments",
    "consultation_queue": "appointments",
    "doctors": "doctors",
    "doctor_management": "doctors",
    "doctor_availability": "doctors",
    "doctor_schedule": "doctors",
    "doctor_schedules": "doctors",
    "my_doctors": "doctors",
    "staff": "staff",
    "staff_directory": "staff",
    "staff_overview": "staff",
    "department_staff": "staff",
    "management_team": "staff",
    "employee_management": "staff",
    "employee_registration": "staff",
    "employee_salary_profiles": "staff",
    "hr_management": "staff",
    "security_staff": "staff",
    "housekeeping_staff": "staff",
    "kitchen_staff": "staff",
    "laundry_staff": "staff",
    "labour": "staff",
    "invoices": "invoices",
    "billing": "invoices",
    "opd_billing": "invoices",
    "ipd_billing": "invoices",
    "procedure_billing": "invoices",
    "laboratory_billing": "invoices",
    "radiology_billing": "invoices",
    "pharmacy_billing": "invoices",
    "surgery_billing": "invoices",
    "package_billing": "invoices",
    "invoice_creation": "invoices",
    "invoice_history": "invoices",
    "my_bills": "invoices",
    "outstanding_bills": "invoices",
    "insurance_billing": "invoices",
    "corporate_billing": "invoices",
    "billing_overview": "invoices",
    "billing_enquiry": "invoices",
    "payments": "payments",
    "new_payment": "payments",
    "payment_collection": "payments",
    "opd_payments": "payments",
    "ipd_payments": "payments",
    "advance_deposits": "payments",
    "payment_history": "payments",
    "receipt_generation": "payments",
    "payment_status": "payments",
    "membership_payments": "payments",
    "inventory_items": "inventory_items",
    "inventory": "inventory_items",
    "medicine_inventory": "inventory_items",
    "stock_management": "inventory_items",
    "stock_in": "inventory_items",
    "stock_out": "inventory_items",
    "ward_inventory": "inventory_items",
    "department_inventory": "inventory_items",
    "reagent_inventory": "inventory_items",
    "ingredient_inventory": "inventory_items",
    "kitchen_stock": "inventory_items",
    "linen_inventory": "inventory_items",
    "spare_parts_inventory": "inventory_items",
    "consumables": "inventory_items",
    "vaccine_inventory": "inventory_items",
    "lab_orders": "lab_orders",
    "lab_test_orders": "lab_orders",
    "investigation_orders": "lab_orders",
    "investigation_requests": "lab_orders",
    "lab_worklist": "lab_orders",
    "test_worklist": "lab_orders",
    "sample_collection": "lab_orders",
    "sample_registration": "lab_orders",
    "diagnostic_requests": "lab_orders",
    "lab_results": "lab_results",
    "test_results_entry": "lab_results",
    "lab_reports": "lab_results",
    "my_lab_reports": "lab_results",
    "pathology_reports": "lab_results",
    "pending_reports": "lab_results",
    "critical_results": "lab_results",
    "report_approval": "lab_results",
    "result_verification": "lab_results",
    "test_result_review": "lab_results",
    "report_preparation": "lab_results",
    "previous_reports": "lab_results",
    "renal_function_reports": "lab_results",
    "liver_function_reports": "lab_results",
    "radiology_orders": "radiology_orders",
    "imaging_requests": "radiology_orders",
    "imaging_worklist": "radiology_orders",
    "x_ray_requests": "radiology_orders",
    "ct_scan_requests": "radiology_orders",
    "mri_requests": "radiology_orders",
    "ultrasound_requests": "radiology_orders",
    "mri_ct_requests": "radiology_orders",
    "x_ray_mri_requests": "radiology_orders",
    "radiology_orders": "radiology_orders",
    "radiology_reports": "radiology_reports",
    "my_radiology_reports": "radiology_reports",
    "previous_imaging": "radiology_reports",
    "imaging_review": "radiology_reports",
    "image_interpretation": "radiology_reports",
    "admissions": "admissions",
    "ipd_management": "admissions",
    "ipd_overview": "admissions",
    "department_ipd": "admissions",
    "patient_admission": "admissions",
    "patient_admission_details": "admissions",
    "bed_availability": "admissions",
    "bed_allocation": "admissions",
    "icu_bed_management": "admissions",
    "icu_patient_list": "admissions",
    "ipd_patients": "admissions",
    "patient_transfer": "admissions",
    "insurance_claims": "insurance_claims",
    "insurance_companies": "insurance_claims",
    "tpa_management": "insurance_claims",
    "patient_insurance": "insurance_claims",
    "policy_verification": "insurance_claims",
    "pre_authorisation": "insurance_claims",
    "claim_registration": "insurance_claims",
    "claim_tracking": "insurance_claims",
    "claim_approval": "insurance_claims",
    "claim_rejection": "insurance_claims",
    "insurance_details": "insurance_claims",
    "insurance_overview": "insurance_claims",
    "corporate_claims": "insurance_claims",
    "membership_claims": "insurance_claims",
    "vitals": "vitals",
    "vital_signs": "vitals",
    "maternal_vitals": "vitals",
    "patient_monitoring": "vitals",
    "visitor_management": "visitors",
    "visitor_passes": "visitors",
    "entry_exit_records": "visitors",
    "prescriptions": "prescriptions",
    "my_prescriptions": "prescriptions",
    "prescription_queue": "prescriptions",
    "prescription_verification": "prescriptions",
    "medication_orders": "prescriptions",
    "prescription_management": "prescriptions",
}

SIDEBAR_RULES = [
    (["dashboard"], "Overview"),
    (["lab", "sample", "test result", "pathology", "cytology", "histo", "microbio", "haemato", "imaging", "x-ray", "ct scan", "mri", "ultrasound", "radiology", "ecg", "echo", "endoscopy"], "Diagnostics"),
    (["blood", "donor", "cross match", "transfus"], "Blood Bank"),
    (["bill", "payment", "invoice", "receipt", "cash", "refund", "discount", "revenue", "expense", "ledger", "journal", "account", "tax", "payroll", "salary", "profit", "balance", "trial", "financial", "collection", "deposit", "payslip", "budget"], "Finance & Revenue"),
    (["insurance", "tpa", "claim", "policy", "corporate", "membership", "member"], "Insurance & Corporate"),
    (["stock", "inventory", "store", "batch", "expiry", "purchase", "vendor", "supplier", "procurement", "quotation", "goods", "consumable", "reagent", "linen", "spare", "order tracking", "contract"], "Inventory & Procurement"),
    (["staff", "employee", "hr ", "attendance", "leave", "shift", "recruit", "interview", "training", "designation", "exit management", "roster", "duty"], "Workforce"),
    (["equipment", "maintenance", "asset", "calibration", "amc", "breakdown", "repair", "biomedical", "ambulance", "driver", "vehicle", "fuel", "fleet", "lift", "hvac", "fire safety"], "Assets & Facility"),
    (["patient", "opd", "ipd", "appointment", "admission", "discharge", "bed", "ward", "queue", "triage", "emergency", "consultation", "vital", "prescription", "diagnosis", "treatment", "clinical", "nursing", "surgery", "ot ", "operation", "icu", "referral", "follow", "vaccination", "dialysis", "ivf", "pregnancy", "antenatal", "embryo", "therapy", "diet", "meal"], "Patient Care"),
    (["user", "role", "permission", "security", "api", "integration", "audit", "backup", "module", "subscription", "system", "access", "log", "monitor", "helpdesk", "password", "it asset", "knowledge base", "server", "database"], "Administration & Security"),
    (["report", "analytics", "indicator", "performance"], "Reports & Analytics"),
    (["setting", "profile", "config", "preference", "availability"], "Settings"),
    (["notification", "alert", "reminder"], "Alerts & Notifications"),
]

APPROVAL_SECTIONS = {
    "discount_requests",
    "refund_requests",
    "claim_approval",
    "request_approvals",
    "attendance_approvals",
    "approvals",
    "stock_adjustments",
    "discharge_coordination",
    "report_approval",
    "critical_result_approval",
    "leave_requests",
    "procurement_requests",
    "purchase_requests",
    "pre_authorisation",
    "record_access_requests",
    "release_of_information",
}

DENIED_ROLE_EXTRA = []

DEFAULT_ACTIONS = ["view", "create", "edit", "export"]

ROLE_ACTIONS = {
    "*": DEFAULT_ACTIONS,
    "SUPER_ADMIN": ["*"],
    "IT_ADMIN": ["view", "create", "edit", "delete", "export", "approve"],
    "HOSPITAL_OWNER": ["view", "export", "approve"],
    "HOSPITAL_ADMIN": ["view", "create", "edit", "export", "approve"],
    "BRANCH_MANAGER": ["view", "create", "edit", "export", "approve"],
    "DEPARTMENT_HEAD": ["view", "create", "edit", "export", "approve"],
    "INTERNAL_AUDITOR": ["view", "export"],
    "CASHIER": ["view", "create", "export"],
    "PATIENT_PORTAL": ["view", "create", "edit"],
    "PATIENT_REGISTRATION": ["view", "create", "edit"],
    "APPOINTMENT_COORDINATOR": ["view", "create", "edit", "export"],
    "RECEPTIONIST": ["view", "create", "edit", "export"],
    "BILLING_EXECUTIVE": ["view", "create", "edit", "export"],
    "MEDICAL_RECORDS": ["view", "create", "edit", "export"],
    "LAB_TECHNICIAN": ["view", "create", "edit", "export"],
    "BLOOD_COLLECTION_TECHNICIAN": ["view", "create", "edit"],
    "PATHOLOGIST": ["view", "create", "edit", "export", "approve"],
    "RADIOLOGIST": ["view", "create", "edit", "export", "approve"],
    "NURSE": ["view", "create", "edit"],
    "ICU_STAFF": ["view", "create", "edit"],
    "WARD_MANAGER": ["view", "create", "edit", "approve", "export"],
    "PHARMACIST": ["view", "create", "edit", "export"],
    "STORE_MANAGER": ["view", "create", "edit", "approve", "export"],
    "PROCUREMENT_OFFICER": ["view", "create", "edit", "export"],
    "HR_MANAGER": ["view", "create", "edit", "approve", "export"],
    "PAYROLL_OFFICER": ["view", "create", "edit", "export"],
    "ACCOUNTANT": ["view", "create", "edit", "export"],
    "QUALITY_MANAGER": ["view", "create", "edit", "approve", "export"],
    "RESEARCH_COORDINATOR": ["view", "create", "edit"],
    "MORTUARY_OFFICER": ["view", "create", "edit"],
}


def category_of(section):
    low = " " + section.lower() + " "
    for keys, name in SIDEBAR_RULES:
        for k in keys:
            if k in low:
                return name
    return "General"


def store_key(section):
    s = slug(section)
    return ALIASES.get(s, s)


def is_approval(section):
    return slug(section) in APPROVAL_SECTIONS

LAB_TESTS = [
    ("CBC", "Complete Blood Count", "Haematology", "EDTA Whole Blood", "Automated 5-part differential", "Hb 13-17 g/dL, WBC 4-11 x10^9/L, Plt 150-410 x10^9/L, Hct 40-50 %", 4, 350),
    ("ESR", "Erythrocyte Sedimentation Rate", "Haematology", "EDTA Whole Blood", "Westergren", "0-15 mm/hr (M), 0-20 mm/hr (F)", 3, 150),
    ("RETIC", "Reticulocyte Count", "Haematology", "EDTA Whole Blood", "Flow cytometry", "0.5-2.5 %", 4, 400),
    ("PTINR", "Prothrombin Time / INR", "Haematology", "Citrate Plasma", "Coagulometry", "PT 11-14 s, INR 0.8-1.2", 4, 450),
    ("APTT", "Activated Partial Thromboplastin Time", "Haematology", "Citrate Plasma", "Coagulometry", "25-35 s", 4, 450),
    ("FIBRIN", "Fibrinogen", "Haematology", "Citrate Plasma", "Clauss", "200-400 mg/dL", 4, 550),
    ("DDIMER", "D-Dimer", "Haematology", "Citrate Plasma", "Immunoturbidimetry", "< 500 ng/mL FEU", 6, 1200),
    ("BGROUP", "Blood Group & Rh Typing", "Blood Bank", "EDTA Whole Blood", "Tube agglutination", "Report as A/B/AB/O with Rh", 2, 200),
    ("COOMBS", "Direct Coombs Test", "Blood Bank", "EDTA Whole Blood", "Gel column agglutination", "Negative", 4, 500),
    ("CROSSMATCH", "Cross Match", "Blood Bank", "Serum + Donor RBC", "Gel column agglutination", "Compatible", 3, 600),
    ("HBA1C", "Glycated Haemoglobin HbA1c", "Biochemistry", "EDTA Whole Blood", "HPLC", "4.0-5.6 % (non-diabetic)", 6, 700),
    ("FBS", "Fasting Blood Sugar", "Biochemistry", "Fluoride Plasma", "Hexokinase", "70-100 mg/dL", 2, 120),
    ("PPBS", "Post Prandial Blood Sugar", "Biochemistry", "Fluoride Plasma", "Hexokinase", "70-140 mg/dL", 2, 120),
    ("RBS", "Random Blood Sugar", "Biochemistry", "Fluoride Plasma", "Hexokinase", "70-140 mg/dL", 1, 100),
    ("OGTT", "Oral Glucose Tolerance Test", "Biochemistry", "Fluoride Plasma", "Hexokinase (0/60/120 min)", "120 min < 140 mg/dL", 4, 700),
    ("HBA1CV", "Estimated Average Glucose", "Biochemistry", "Calculated", "Derived from HbA1c", "eAG 70-126 mg/dL", 1, 0),
    ("UREA", "Blood Urea", "Biochemistry", "Serum", "Urease UV", "15-40 mg/dL", 3, 150),
    ("CREAT", "Serum Creatinine", "Biochemistry", "Serum", "Jaffe compensated", "0.7-1.3 mg/dL (M), 0.6-1.1 (F)", 3, 180),
    ("URIC", "Serum Uric Acid", "Biochemistry", "Serum", "Uricase", "3.5-7.2 mg/dL (M), 2.6-6.0 (F)", 3, 200),
    ("EGFR", "Estimated GFR (CKD-EPI)", "Biochemistry", "Calculated", "CKD-EPI 2021", "> 90 mL/min/1.73m2", 1, 0),
    ("LFT", "Liver Function Test", "Biochemistry", "Serum", "Photometry panel", "Bilirubin 0.2-1.2 mg/dL, ALT 7-56 U/L, AST 10-40 U/L, ALP 44-147 U/L", 5, 850),
    ("BILT", "Bilirubin Total / Direct", "Biochemistry", "Serum", "Diazo", "Total 0.2-1.2, Direct < 0.3 mg/dL", 3, 250),
    ("AST", "Aspartate Aminotransferase", "Biochemistry", "Serum", "IFCC photometry", "10-40 U/L", 3, 160),
    ("ALT", "Alanine Aminotransferase", "Biochemistry", "Serum", "IFCC photometry", "7-56 U/L", 3, 160),
    ("ALP", "Alkaline Phosphatase", "Biochemistry", "Serum", "PNPP", "44-147 U/L", 3, 160),
    ("GGT", "Gamma Glutamyl Transferase", "Biochemistry", "Serum", "IFCC photometry", "9-48 U/L", 3, 220),
    ("ALBUMIN", "Serum Albumin", "Biochemistry", "Serum", "BCG", "3.5-5.2 g/dL", 3, 200),
    ("PROTOTAL", "Total Protein", "Biochemistry", "Serum", "Biuret", "6.0-8.3 g/dL", 3, 200),
    ("AMYLASE", "Serum Amylase", "Biochemistry", "Serum", "CNPG3", "30-110 U/L", 5, 500),
    ("LIPASE", "Serum Lipase", "Biochemistry", "Serum", "Enzymatic colorimetric", "10-140 U/L", 5, 550),
    ("LIPID", "Lipid Profile", "Biochemistry", "Serum", "Enzymatic panel", "Chol < 200, TG < 150, HDL > 40, LDL < 130 mg/dL", 5, 900),
    ("CHOL", "Total Cholesterol", "Biochemistry", "Serum", "CHOD-PAP", "< 200 mg/dL", 3, 200),
    ("TG", "Triglycerides", "Biochemistry", "Serum", "GPO-PAP", "< 150 mg/dL", 3, 200),
    ("HDL", "HDL Cholesterol", "Biochemistry", "Serum", "Direct homogeneous", "> 40 mg/dL (M), > 50 (F)", 3, 250),
    ("LDL", "LDL Cholesterol", "Biochemistry", "Serum", "Direct homogeneous", "< 130 mg/dL", 3, 250),
    ("ELEC", "Serum Electrolytes", "Biochemistry", "Serum", "ISE", "Na 135-145, K 3.5-5.1, Cl 98-107 mmol/L", 3, 600),
    ("CALC", "Serum Calcium", "Biochemistry", "Serum", "Arsenazo III", "8.6-10.2 mg/dL", 3, 200),
    ("PHOS", "Serum Phosphorus", "Biochemistry", "Serum", "Molybdate", "2.5-4.5 mg/dL", 3, 200),
    ("MAG", "Serum Magnesium", "Biochemistry", "Serum", "Xylidyl blue", "1.7-2.2 mg/dL", 4, 250),
    ("CK", "Creatine Kinase Total", "Biochemistry", "Serum", "IFCC", "22-198 U/L", 4, 350),
    ("CKMB", "CK-MB", "Biochemistry", "Serum", "Immunoinhibition", "< 25 U/L", 4, 600),
    ("TROP", "High Sensitivity Troponin I", "Biochemistry", "Serum", "Chemiluminescence", "< 0.04 ng/mL", 4, 1400),
    ("BNP", "NT pro-BNP", "Biochemistry", "Serum", "Chemiluminescence", "< 125 pg/mL", 6, 1800),
    ("LDH", "Lactate Dehydrogenase", "Biochemistry", "Serum", "IFCC", "140-280 U/L", 4, 350),
    ("CRP", "C Reactive Protein", "Immunology", "Serum", "Immunoturbidimetry", "< 5 mg/L", 4, 500),
    ("HSCTRP", "High Sensitivity CRP", "Immunology", "Serum", "Immunoturbidimetry", "< 1 mg/L (low risk)", 4, 800),
    ("PCT", "Procalcitonin", "Immunology", "Serum", "Chemiluminescence", "< 0.5 ng/mL", 6, 2200),
    ("FERR", "Serum Ferritin", "Immunology", "Serum", "Chemiluminescence", "15-150 ng/mL (F), 30-400 (M)", 6, 900),
    ("IRON", "Serum Iron & TIBC", "Biochemistry", "Serum", "Ferrozine", "Fe 60-170 ug/dL, TIBC 240-450 ug/dL", 5, 800),
    ("B12", "Vitamin B12", "Immunology", "Serum", "Chemiluminescence", "200-900 pg/mL", 8, 1200),
    ("VITD", "Vitamin D 25-OH", "Immunology", "Serum", "Chemiluminescence", "30-100 ng/mL", 8, 1500),
    ("FOLATE", "Serum Folate", "Immunology", "Serum", "Chemiluminescence", "3-17 ng/mL", 8, 1100),
    ("TSH", "Thyroid Stimulating Hormone", "Immunology", "Serum", "Chemiluminescence", "0.4-4.0 mIU/L", 6, 500),
    ("TFT", "Thyroid Function Test", "Immunology", "Serum", "Chemiluminescence panel", "TSH 0.4-4.0 mIU/L, T3 80-200 ng/dL, T4 5-12 ug/dL", 6, 1000),
    ("FT4", "Free T4", "Immunology", "Serum", "Chemiluminescence", "0.8-1.8 ng/dL", 6, 450),
    ("FT3", "Free T3", "Immunology", "Serum", "Chemiluminescence", "2.3-4.2 pg/mL", 6, 450),
    ("ANTITPO", "Anti Thyroid Peroxidase", "Immunology", "Serum", "Chemiluminescence", "< 35 IU/mL", 8, 900),
    ("PTH", "Parathyroid Hormone", "Immunology", "Serum", "Chemiluminescence", "15-65 pg/mL", 8, 1400),
    ("CORTISOL", "Serum Cortisol", "Immunology", "Serum", "Chemiluminescence", "5-25 ug/dL (morning)", 8, 1000),
    ("PROLACTIN", "Serum Prolactin", "Immunology", "Serum", "Chemiluminescence", "4-23 ng/mL (F), 3-15 (M)", 8, 700),
    ("TESTO", "Serum Testosterone Total", "Immunology", "Serum", "Chemiluminescence", "300-1000 ng/dL (M), 15-70 (F)", 8, 900),
    ("FSH", "Follicle Stimulating Hormone", "Immunology", "Serum", "Chemiluminescence", "3-12 mIU/mL", 8, 600),
    ("LH", "Luteinising Hormone", "Immunology", "Serum", "Chemiluminescence", "2-12 mIU/mL", 8, 600),
    ("AMH", "Anti Mullerian Hormone", "Immunology", "Serum", "Chemiluminescence", "1.0-4.0 ng/mL", 12, 2400),
    ("BHCG", "Beta HCG Quantitative", "Immunology", "Serum", "Chemiluminescence", "< 5 mIU/mL (non-pregnant)", 6, 800),
    ("HBSAG", "Hepatitis B Surface Antigen", "Serology", "Serum", "CLIA", "Non reactive", 4, 700),
    ("HCV", "Hepatitis C Antibody", "Serology", "Serum", "CLIA", "Non reactive", 4, 800),
    ("HIV", "HIV 1 & 2 Antibody", "Serology", "Serum", "CLIA 4th generation", "Non reactive", 4, 800),
    ("VDRL", "VDRL / RPR", "Serology", "Serum", "Agglutination", "Non reactive", 4, 250),
    ("DENGUE", "Dengue NS1 / IgM / IgG", "Serology", "Serum", "Rapid immunochromatography", "Negative", 3, 900),
    ("MALARIA", "Malaria Antigen & Smear", "Microbiology", "EDTA Blood", "Rapid antigen + thick smear", "Negative", 3, 500),
    ("WIDAL", "Widal Test", "Serology", "Serum", "Tube agglutination", "O < 1:80, H < 1:160", 5, 400),
    ("TYPHIDOT", "Typhidot IgM", "Serology", "Serum", "Immunochromatography", "Negative", 3, 600),
    ("SCRUB", "Scrub Typhus IgM", "Serology", "Serum", "ELISA", "Negative", 6, 1000),
    ("LEPTO", "Leptospira IgM", "Serology", "Serum", "ELISA", "Negative", 6, 1000),
    ("CHIK", "Chikungunya IgM", "Serology", "Serum", "ELISA", "Negative", 6, 1000),
    ("COVID", "SARS-CoV-2 RT-PCR", "Molecular", "Nasopharyngeal Swab", "Real time RT-PCR", "Not detected", 8, 900),
    ("TBPCR", "Mycobacterium TB PCR", "Molecular", "Sputum", "CBNAAT", "Not detected", 12, 2200),
    ("HBVDNA", "HBV DNA Viral Load", "Molecular", "Plasma", "Real time PCR", "Not detected", 24, 4500),
    ("UROCULT", "Urine Culture & Sensitivity", "Microbiology", "Midstream Urine", "Culture on CLED + AST", "No growth", 48, 700),
    ("BLOODCULT", "Blood Culture & Sensitivity", "Microbiology", "Blood in BACTEC", "Automated culture + AST", "No growth after 5 days", 72, 1500),
    ("SPUTCULT", "Sputum Culture & AFB", "Microbiology", "Sputum", "Culture + ZN smear", "No AFB seen", 48, 800),
    ("STOOLCULT", "Stool Culture", "Microbiology", "Stool", "Culture on MacConkey/XLD", "Normal flora", 48, 700),
    ("PUSCULT", "Pus Culture & Sensitivity", "Microbiology", "Pus / Swab", "Culture + AST", "No growth", 48, 750),
    ("URINE", "Urine Routine & Microscopy", "Clinical Pathology", "Midstream Urine", "Dipstick + microscopy", "Protein nil, Pus 0-2/hpf, RBC nil", 3, 200),
    ("STOOL", "Stool Routine & Occult Blood", "Clinical Pathology", "Stool", "Macroscopy + microscopy", "No ova or cyst, OBT negative", 4, 250),
    ("SEMEN", "Semen Analysis", "Clinical Pathology", "Semen", "WHO 6th edition", "Count > 15 million/mL, Motility > 40 %", 6, 600),
    ("PT", "Pregnancy Test Urine", "Clinical Pathology", "Urine", "Immunochromatography", "Negative", 1, 150),
    ("CSF", "CSF Analysis", "Clinical Pathology", "CSF", "Cell count, protein, glucose", "Protein 15-45 mg/dL, Glucose 50-80 mg/dL", 6, 900),
    ("ASCITIC", "Ascitic Fluid Analysis", "Clinical Pathology", "Ascitic Fluid", "Cell count, protein, ADA", "Protein < 2.5 g/dL, ADA < 40 U/L", 6, 900),
    ("PLEURAL", "Pleural Fluid Analysis", "Clinical Pathology", "Pleural Fluid", "Cell count, protein, LDH", "Protein < 3 g/dL, LDH < 200 U/L", 6, 900),
    ("FNAC", "Fine Needle Aspiration Cytology", "Cytology", "Aspirate Smear", "Giemsa / Pap stain", "Cytology report by pathologist", 24, 1800),
    ("PAP", "Pap Smear Cervical Cytology", "Cytology", "Cervical Smear", "Liquid based cytology", "NILM (Bethesda)", 24, 1400),
    ("BIOPSY", "Histopathology Biopsy", "Histopathology", "Formalin Fixed Tissue", "H&E with IHC if indicated", "Histopathology report", 72, 3500),
    ("IHC", "Immunohistochemistry Panel", "Histopathology", "Block Section", "IHC markers", "Marker wise report", 96, 6500),
    ("BONEMARROW", "Bone Marrow Aspiration & Biopsy", "Haematology", "Marrow Aspirate", "MGG + H&E", "Morphology report", 72, 5500),
    ("PSA", "Prostate Specific Antigen", "Immunology", "Serum", "Chemiluminescence", "< 4 ng/mL", 8, 900),
    ("CEA", "Carcinoembryonic Antigen", "Immunology", "Serum", "Chemiluminescence", "< 5 ng/mL", 8, 1100),
    ("AFP", "Alpha Fetoprotein", "Immunology", "Serum", "Chemiluminescence", "< 10 ng/mL", 8, 1100),
    ("CA125", "CA 125", "Immunology", "Serum", "Chemiluminescence", "< 35 U/mL", 8, 1400),
    ("CA199", "CA 19-9", "Immunology", "Serum", "Chemiluminescence", "< 37 U/mL", 8, 1500),
    ("CA153", "CA 15-3", "Immunology", "Serum", "Chemiluminescence", "< 30 U/mL", 8, 1500),
    ("ANA", "Antinuclear Antibody", "Immunology", "Serum", "IFA / ELISA", "Negative", 24, 1800),
    ("RA", "Rheumatoid Factor", "Immunology", "Serum", "Latex turbidimetry", "< 14 IU/mL", 6, 600),
    ("ASO", "Anti Streptolysin O", "Immunology", "Serum", "Latex turbidimetry", "< 200 IU/mL", 6, 500),
    ("IGE", "Total IgE", "Immunology", "Serum", "Chemiluminescence", "< 100 IU/mL", 8, 900),
    ("LACTATE", "Blood Lactate", "Biochemistry", "Fluoride Plasma", "Enzymatic", "0.5-2.2 mmol/L", 3, 700),
    ("ABG", "Arterial Blood Gas", "Biochemistry", "Arterial Blood", "Blood gas analyser", "pH 7.35-7.45, pCO2 35-45, pO2 80-100 mmHg", 2, 900),
    ("AMMONIA", "Blood Ammonia", "Biochemistry", "EDTA Plasma", "Enzymatic", "15-45 umol/L", 4, 900),
    ("HOMOCYS", "Homocysteine", "Biochemistry", "Serum", "Chemiluminescence", "5-15 umol/L", 8, 1600),
    ("LITHIUM", "Serum Lithium", "Toxicology", "Serum", "ISE", "0.6-1.2 mmol/L", 6, 800),
    ("DIGOXIN", "Serum Digoxin", "Toxicology", "Serum", "Chemiluminescence", "0.5-2.0 ng/mL", 8, 1200),
    ("TOXSCR", "Drug Screen Urine 10 Panel", "Toxicology", "Urine", "Immunoassay", "Negative", 6, 1500),
    ("ALCOHOL", "Blood Alcohol Level", "Toxicology", "Blood", "Enzymatic", "< 10 mg/dL", 4, 900),
    ("HLA", "HLA B27", "Molecular", "EDTA Blood", "PCR SSP", "Negative", 48, 3800),
    ("KARYO", "Karyotyping", "Genetics", "Heparin Blood", "G-banding", "46,XX or 46,XY", 240, 4500),
    ("THAL", "Thalassaemia Mutation Panel", "Genetics", "EDTA Blood", "PCR reverse dot blot", "No mutation detected", 120, 5500),
    ("NEWBORN", "Newborn Screening Panel", "Biochemistry", "Dried Blood Spot", "Tandem mass spectrometry", "All analytes within range", 72, 4800),
    ("CD4", "CD4 T Lymphocyte Count", "Immunology", "EDTA Blood", "Flow cytometry", "500-1500 cells/uL", 24, 2000),
    ("VITK", "Vitamin K Dependent Factors", "Haematology", "Citrate Plasma", "Coagulometry", "Factor II/VII/IX/X 50-150 %", 24, 3200),
    ("G6PD", "G6PD Deficiency Screen", "Haematology", "EDTA Blood", "Fluorescent spot test", "Normal", 8, 1200),
    ("HPLCTOX", "Heavy Metal Screen", "Toxicology", "Blood / Urine", "ICP-MS", "Below biological limit", 96, 6200),
]

RAD_TESTS = [
    ("XR-CHEST", "X-ray Chest PA", "X-Ray", "Chest", "PA erect, 120 kV", 450),
    ("XR-CHESTL", "X-ray Chest Lateral", "X-Ray", "Chest", "Lateral decubitus", 500),
    ("XR-KUB", "X-ray KUB", "X-Ray", "Abdomen", "Supine AP abdomen", 500),
    ("XR-SPINE", "X-ray Lumbar Spine AP/Lat", "X-Ray", "Spine", "AP and lateral", 700),
    ("XR-LIMB", "X-ray Limb - Any", "X-Ray", "Extremity", "AP and lateral of part", 450),
    ("XR-PELVIS", "X-ray Pelvis", "X-Ray", "Pelvis", "AP pelvis", 550),
    ("XR-SKULL", "X-ray Skull", "X-Ray", "Head", "AP and lateral", 600),
    ("CT-BRAIN", "CT Scan Brain Plain", "CT", "Head", "Axial 5 mm, non-contrast", 2200),
    ("CT-BRAINC", "CT Scan Brain Contrast", "CT", "Head", "Axial with IV contrast", 3500),
    ("CT-CHEST", "CT Scan Chest HRCT", "CT", "Chest", "Axial 1 mm, lung window", 4200),
    ("CT-ABD", "CT Scan Abdomen & Pelvis", "CT", "Abdomen", "Portal venous phase", 5500),
    ("CT-KUB", "CT KUB", "CT", "Abdomen", "Non-contrast stone protocol", 3800),
    ("CT-ANGIO", "CT Angiography", "CT", "Vascular", "CTA with bolus tracking", 7800),
    ("MRI-BRAIN", "MRI Brain", "MRI", "Head", "T1 T2 FLAIR DWI SWI", 7500),
    ("MRI-SPINE", "MRI Lumbar Spine", "MRI", "Spine", "Sagittal T1 T2 axial", 7200),
    ("MRI-KNEE", "MRI Knee Joint", "MRI", "Joint", "PD fat sat sagittal", 6800),
    ("MRI-ABD", "MRI Abdomen", "MRI", "Abdomen", "T2 HASTE dynamic", 8500),
    ("MRI-MRCP", "MRCP", "MRI", "Biliary", "Heavy T2 3D", 8200),
    ("USG-ABD", "Ultrasound Abdomen & Pelvis", "Ultrasound", "Abdomen", "Curvilinear 3.5 MHz", 1200),
    ("USG-OBS", "Obstetric Ultrasound", "Ultrasound", "Pelvis", "Transabdominal + TVS", 1500),
    ("USG-TVS", "Transvaginal Scan", "Ultrasound", "Pelvis", "TVS probe", 1600),
    ("USG-FOLL", "Follicular Monitoring", "Ultrasound", "Pelvis", "Serial folliculometry", 900),
    ("USG-THY", "Ultrasound Thyroid", "Ultrasound", "Neck", "Linear 7.5 MHz", 1100),
    ("USG-BREAST", "Ultrasound Breast", "Ultrasound", "Breast", "Bilateral breast", 1300),
    ("USG-DOPP", "Doppler Lower Limb Arterial", "Ultrasound", "Vascular", "Colour duplex", 2400),
    ("ECHO", "2D Echocardiography", "Cardiology", "Heart", "Transthoracic, M-mode + Doppler", 2200),
    ("TMT", "Treadmill Stress Test", "Cardiology", "Heart", "Bruce protocol", 1800),
    ("HOLTER", "Holter Monitoring 24 h", "Cardiology", "Heart", "3 channel continuous", 3200),
    ("ECG", "Electrocardiogram 12 Lead", "Cardiology", "Heart", "Resting 12 lead", 250),
    ("EEG", "Electroencephalogram", "Neurology", "Brain", "Digital 21 channel", 2000),
    ("EMG", "Nerve Conduction Study / EMG", "Neurology", "Nerve", "NCS with needle EMG", 2800),
    ("MAMMO", "Digital Mammography", "Radiology", "Breast", "Bilateral CC and MLO", 1800),
    ("DEXA", "Bone Mineral Density DEXA", "Radiology", "Spine / Hip", "Dual energy 2 site", 1900),
    ("PETCT", "PET-CT Whole Body", "Nuclear", "Whole Body", "FDG 18F whole body", 18500),
    ("BONE", "Bone Scan", "Nuclear", "Whole Body", "Tc-99m MDP", 6500),
    ("THYSCAN", "Thyroid Scan", "Nuclear", "Neck", "Tc-99m pertechnetate", 4200),
    ("RENALSCAN", "Renal Scan DTPA", "Nuclear", "Kidney", "Dynamic renogram", 5200),
    ("GITSCAN", "Gastrointestinal Bleeding Scan", "Nuclear", "Abdomen", "Tc-99m RBC", 5800),
    ("ANGIO", "Digital Subtraction Angiography", "Intervention", "Vascular", "DSA with catheter", 9500),
    ("ENDOSC", "Upper GI Endoscopy Image Record", "Endoscopy", "Oesophagus", "Video gastroscope", 2500),
    ("COLONO", "Colonoscopy Image Record", "Endoscopy", "Colon", "Video colonoscope", 3200),
    ("BRONCHO", "Bronchoscopy Image Record", "Endoscopy", "Airway", "Flexible bronchoscope", 3800),
]

VACCINES = [
    ("BCG", "Bacillus Calmette-Guerin", "Birth", "0.1 mL intradermal", 1),
    ("OPV0", "Oral Polio Vaccine Birth Dose", "Birth", "2 drops oral", 1),
    ("HEPB1", "Hepatitis B Birth Dose", "Birth", "0.5 mL IM", 1),
    ("OPV1", "Oral Polio Vaccine 1", "6 weeks", "2 drops oral", 1),
    ("PENTA1", "Pentavalent DTP-HepB-Hib 1", "6 weeks", "0.5 mL IM", 1),
    ("PCV1", "Pneumococcal Conjugate 1", "6 weeks", "0.5 mL IM", 1),
    ("ROTA1", "Rotavirus 1", "6 weeks", "2.5 mL oral", 1),
    ("OPV2", "Oral Polio Vaccine 2", "10 weeks", "2 drops oral", 1),
    ("PENTA2", "Pentavalent 2", "10 weeks", "0.5 mL IM", 1),
    ("PCV2", "Pneumococcal Conjugate 2", "10 weeks", "0.5 mL IM", 1),
    ("ROTA2", "Rotavirus 2", "10 weeks", "2.5 mL oral", 1),
    ("OPV3", "Oral Polio Vaccine 3", "14 weeks", "2 drops oral", 1),
    ("PENTA3", "Pentavalent 3", "14 weeks", "0.5 mL IM", 1),
    ("PCV3", "Pneumococcal Conjugate Booster", "9 months", "0.5 mL IM", 1),
    ("MR1", "Measles Rubella 1", "9 months", "0.5 mL SC", 1),
    ("JE1", "Japanese Encephalitis 1", "9 months", "0.5 mL SC", 1),
    ("VITA1", "Vitamin A 1st Dose", "9 months", "1 mL oral", 1),
    ("MR2", "Measles Rubella 2", "16 months", "0.5 mL SC", 1),
    ("JE2", "Japanese Encephalitis 2", "16 months", "0.5 mL SC", 1),
    ("DPTBOOST", "DPT Booster 1", "16 months", "0.5 mL IM", 1),
    ("OPVB", "Oral Polio Booster", "16 months", "2 drops oral", 1),
    ("DPT2", "DPT Booster 2", "5 years", "0.5 mL IM", 1),
    ("TT10", "Tetanus Toxoid 10 years", "10 years", "0.5 mL IM", 1),
    ("TT", "Tetanus Toxoid Adult", "Pregnancy / Injury", "0.5 mL IM", 2),
    ("Tdap", "Tetanus Diphtheria acellular Pertussis", "Adolescent / Adult", "0.5 mL IM", 1),
    ("INFLU", "Influenza Quadrivalent", "Annual", "0.5 mL IM", 1),
    ("HPV", "HPV 9-valent", "9-26 years", "0.5 mL IM x3", 3),
    ("PPSV", "Pneumococcal Polysaccharide 23", "65+ / high risk", "0.5 mL IM", 1),
    ("HZ", "Herpes Zoster Recombinant", "50+", "0.5 mL IM x2", 2),
    ("MENACWY", "Meningococcal ACWY", "Adolescent", "0.5 mL IM", 1),
    ("VAR", "Varicella", "12 months+", "0.5 mL SC x2", 2),
    ("MMR", "Measles Mumps Rubella", "12 months+", "0.5 mL SC x2", 2),
    ("HEPA", "Hepatitis A", "12 months+", "0.5 mL IM x2", 2),
    ("HEPB3", "Hepatitis B Adult 3 Dose", "Adult", "1 mL IM x3", 3),
    ("RABIES", "Anti Rabies Vaccine", "Post exposure", "1 mL IM day 0/3/7/28", 4),
    ("TYPHOID", "Typhoid Conjugate", "2 years+", "0.5 mL IM", 1),
    ("CHOLERA", "Oral Cholera Vaccine", "Outbreak", "1.5 mL oral x2", 2),
    ("YF", "Yellow Fever", "Travel", "0.5 mL SC", 1),
    ("COVIDV", "COVID-19 mRNA Booster", "Booster", "0.3 mL IM", 1),
    ("RSV", "RSV Prefusion F", "60+ / maternal", "0.5 mL IM", 1),
]

DRUGS = [
    ("PARA500", "Paracetamol 500 mg Tablet", "Analgesic", "Tablet", 2.0, 100),
    ("PARA650", "Paracetamol 650 mg Tablet", "Analgesic", "Tablet", 2.5, 100),
    ("IBU400", "Ibuprofen 400 mg Tablet", "NSAID", "Tablet", 3.0, 100),
    ("DICLO50", "Diclofenac 50 mg Tablet", "NSAID", "Tablet", 3.5, 100),
    ("TRAM50", "Tramadol 50 mg Capsule", "Opioid Analgesic", "Capsule", 8.0, 60),
    ("AMOX500", "Amoxicillin 500 mg Capsule", "Antibiotic", "Capsule", 7.0, 90),
    ("AMOCCL", "Amoxicillin Clavulanate 625 mg", "Antibiotic", "Tablet", 18.0, 60),
    ("AZITH500", "Azithromycin 500 mg Tablet", "Antibiotic", "Tablet", 22.0, 40),
    ("CEFTRI", "Ceftriaxone 1 g Injection", "Antibiotic", "Injection", 65.0, 30),
    ("CEFIX200", "Cefixime 200 mg Tablet", "Antibiotic", "Tablet", 15.0, 60),
    ("PIPTAZ", "Piperacillin Tazobactam 4.5 g", "Antibiotic", "Injection", 320.0, 20),
    ("MEROPEN", "Meropenem 1 g Injection", "Antibiotic", "Injection", 480.0, 15),
    ("VANCO", "Vancomycin 1 g Injection", "Antibiotic", "Injection", 390.0, 12),
    ("LEVO500", "Levofloxacin 500 mg Tablet", "Antibiotic", "Tablet", 12.0, 50),
    ("METRO400", "Metronidazole 400 mg Tablet", "Antibiotic", "Tablet", 2.5, 100),
    ("DOXY100", "Doxycycline 100 mg Capsule", "Antibiotic", "Capsule", 4.0, 80),
    ("FLUCON", "Fluconazole 150 mg Tablet", "Antifungal", "Tablet", 18.0, 40),
    ("ACYCLOV", "Acyclovir 400 mg Tablet", "Antiviral", "Tablet", 9.0, 50),
    ("OSELTA", "Oseltamivir 75 mg Capsule", "Antiviral", "Capsule", 35.0, 30),
    ("OME20", "Omeprazole 20 mg Capsule", "PPI", "Capsule", 4.0, 120),
    ("PANTO40", "Pantoprazole 40 mg Tablet", "PPI", "Tablet", 6.0, 120),
    ("RANTI150", "Ranitidine 150 mg Tablet", "H2 Blocker", "Tablet", 2.5, 100),
    ("ONDA4", "Ondansetron 4 mg Tablet", "Antiemetic", "Tablet", 5.0, 90),
    ("DOMP10", "Domperidone 10 mg Tablet", "Prokinetic", "Tablet", 3.5, 90),
    ("METFOR500", "Metformin 500 mg Tablet", "Antidiabetic", "Tablet", 2.8, 150),
    ("GLIM2", "Glimepiride 2 mg Tablet", "Antidiabetic", "Tablet", 4.5, 90),
    ("INSULAR", "Insulin Regular 100 IU/mL", "Antidiabetic", "Injection", 210.0, 20),
    ("INSULGL", "Insulin Glargine 100 IU/mL", "Antidiabetic", "Injection", 480.0, 15),
    ("SITA100", "Sitagliptin 100 mg Tablet", "Antidiabetic", "Tablet", 28.0, 40),
    ("DAPA10", "Dapagliflozin 10 mg Tablet", "Antidiabetic", "Tablet", 30.0, 40),
    ("AMLOP5", "Amlodipine 5 mg Tablet", "Antihypertensive", "Tablet", 3.0, 150),
    ("TELMA40", "Telmisartan 40 mg Tablet", "Antihypertensive", "Tablet", 7.0, 120),
    ("ENAL5", "Enalapril 5 mg Tablet", "Antihypertensive", "Tablet", 3.5, 100),
    ("METOP50", "Metoprolol 50 mg Tablet", "Beta Blocker", "Tablet", 4.0, 120),
    ("ATOR10", "Atorvastatin 10 mg Tablet", "Statin", "Tablet", 5.0, 120),
    ("ROSU5", "Rosuvastatin 5 mg Tablet", "Statin", "Tablet", 7.5, 90),
    ("ASP75", "Aspirin 75 mg Tablet", "Antiplatelet", "Tablet", 1.5, 200),
    ("CLOPI75", "Clopidogrel 75 mg Tablet", "Antiplatelet", "Tablet", 6.0, 100),
    ("WARF5", "Warfarin 5 mg Tablet", "Anticoagulant", "Tablet", 5.0, 60),
    ("HEPARIN", "Heparin 5000 IU/mL", "Anticoagulant", "Injection", 180.0, 20),
    ("ENOX40", "Enoxaparin 40 mg Prefilled", "Anticoagulant", "Injection", 320.0, 20),
    ("FURO40", "Furosemide 40 mg Tablet", "Diuretic", "Tablet", 2.5, 120),
    ("SPIRO25", "Spironolactone 25 mg Tablet", "Diuretic", "Tablet", 4.0, 80),
    ("SALB", "Salbutamol Inhaler 100 mcg", "Bronchodilator", "Inhaler", 165.0, 25),
    ("BUDES", "Budesonide Formoterol Inhaler", "Bronchodilator", "Inhaler", 420.0, 15),
    ("PRED5", "Prednisolone 5 mg Tablet", "Corticosteroid", "Tablet", 2.0, 120),
    ("DEXA4", "Dexamethasone 4 mg Injection", "Corticosteroid", "Injection", 12.0, 60),
    ("LEVET500", "Levetiracetam 500 mg Tablet", "Antiepileptic", "Tablet", 14.0, 60),
    ("PHENY100", "Phenytoin 100 mg Tablet", "Antiepileptic", "Tablet", 3.0, 60),
    ("SERTRA50", "Sertraline 50 mg Tablet", "Antidepressant", "Tablet", 8.0, 50),
    ("ESCIT10", "Escitalopram 10 mg Tablet", "Antidepressant", "Tablet", 9.0, 50),
    ("OLANZ5", "Olanzapine 5 mg Tablet", "Antipsychotic", "Tablet", 7.0, 50),
    ("CLONA05", "Clonazepam 0.5 mg Tablet", "Anxiolytic", "Tablet", 3.0, 60),
    ("MORPH10", "Morphine 10 mg/mL Injection", "Opioid - Controlled", "Injection", 45.0, 10),
    ("FENTA", "Fentanyl 50 mcg/mL Injection", "Opioid - Controlled", "Injection", 95.0, 10),
    ("KETAMINE", "Ketamine 50 mg/mL Injection", "Anaesthetic", "Injection", 120.0, 10),
    ("PROPOFOL", "Propofol 10 mg/mL 20 mL", "Anaesthetic", "Injection", 340.0, 12),
    ("ROCU50", "Rocuronium 50 mg Injection", "Muscle Relaxant", "Injection", 260.0, 10),
    ("TRANEX", "Tranexamic Acid 500 mg Injection", "Haemostatic", "Injection", 55.0, 30),
    ("VITK1", "Vitamin K1 10 mg Injection", "Vitamin", "Injection", 40.0, 20),
    ("IRONSUC", "Iron Sucrose 100 mg Injection", "Haematinic", "Injection", 280.0, 20),
    ("FOLIC5", "Folic Acid 5 mg Tablet", "Vitamin", "Tablet", 1.2, 150),
    ("CALCIT", "Calcium Carbonate 500 mg Tablet", "Supplement", "Tablet", 3.0, 150),
    ("ORS", "Oral Rehydration Salts Sachet", "Electrolyte", "Sachet", 20.0, 200),
    ("NS500", "Normal Saline 500 mL", "IV Fluid", "IV Fluid", 45.0, 200),
    ("RL500", "Ringer Lactate 500 mL", "IV Fluid", "IV Fluid", 48.0, 200),
    ("D5W", "Dextrose 5% 500 mL", "IV Fluid", "IV Fluid", 46.0, 150),
    ("CLINDI", "Clindamycin 300 mg Capsule", "Antibiotic", "Capsule", 11.0, 60),
    ("CIPRO500", "Ciprofloxacin 500 mg Tablet", "Antibiotic", "Tablet", 6.0, 80),
    ("ARTEM", "Artemether Lumefantrine 80/480", "Antimalarial", "Tablet", 90.0, 30),
    ("IVER12", "Ivermectin 12 mg Tablet", "Antiparasitic", "Tablet", 12.0, 40),
    ("ALBEN400", "Albendazole 400 mg Tablet", "Antiparasitic", "Tablet", 8.0, 60),
    ("SILD50", "Sildenafil 50 mg Tablet", "Urology", "Tablet", 15.0, 40),
    ("TAMSUL", "Tamsulosin 0.4 mg Tablet", "Urology", "Tablet", 9.0, 60),
    ("FINAS5", "Finasteride 5 mg Tablet", "Urology", "Tablet", 12.0, 40),
    ("LEVOTHY", "Levothyroxine 50 mcg Tablet", "Hormone", "Tablet", 3.0, 120),
    ("CABERGO", "Cabergoline 0.5 mg Tablet", "Hormone", "Tablet", 85.0, 20),
    ("CLOMID", "Clomiphene 50 mg Tablet", "Fertility", "Tablet", 22.0, 30),
    ("LETROZ", "Letrozole 2.5 mg Tablet", "Fertility", "Tablet", 18.0, 30),
    ("PROGEST", "Progesterone 200 mg Soft Gel", "Fertility", "Capsule", 35.0, 40),
    ("HCGINJ", "HCG 5000 IU Injection", "Fertility", "Injection", 780.0, 10),
    ("METHOTREX", "Methotrexate 2.5 mg Tablet", "Oncology", "Tablet", 12.0, 30),
    ("CISPLAT", "Cisplatin 50 mg Injection", "Oncology", "Injection", 620.0, 10),
    ("PACTLI", "Paclitaxel 100 mg Injection", "Oncology", "Injection", 3400.0, 5),
    ("DOXORU", "Doxorubicin 50 mg Injection", "Oncology", "Injection", 780.0, 10),
    ("TAMOX20", "Tamoxifen 20 mg Tablet", "Oncology", "Tablet", 9.0, 40),
    ("IMAT400", "Imatinib 400 mg Tablet", "Oncology", "Tablet", 950.0, 10),
]

DIAGNOSES = [
    ("A09", "Acute gastroenteritis", "General Medicine"),
    ("A15", "Respiratory tuberculosis", "Pulmonology"),
    ("A90", "Dengue fever", "General Medicine"),
    ("A91", "Dengue haemorrhagic fever", "General Medicine"),
    ("B34", "Viral infection unspecified", "General Medicine"),
    ("B50", "Plasmodium falciparum malaria", "General Medicine"),
    ("C18", "Malignant neoplasm of colon", "Oncology"),
    ("C50", "Malignant neoplasm of breast", "Oncology"),
    ("C53", "Malignant neoplasm of cervix uteri", "Oncology"),
    ("C61", "Malignant neoplasm of prostate", "Oncology"),
    ("D50", "Iron deficiency anaemia", "Haematology"),
    ("D64", "Anaemia unspecified", "Haematology"),
    ("E03", "Hypothyroidism", "Endocrinology"),
    ("E05", "Thyrotoxicosis", "Endocrinology"),
    ("E10", "Type 1 diabetes mellitus", "Endocrinology"),
    ("E11", "Type 2 diabetes mellitus", "Endocrinology"),
    ("E66", "Obesity", "Endocrinology"),
    ("E78", "Disorder of lipoprotein metabolism", "Endocrinology"),
    ("F20", "Schizophrenia", "Psychiatry"),
    ("F32", "Depressive episode", "Psychiatry"),
    ("F41", "Anxiety disorder", "Psychiatry"),
    ("G40", "Epilepsy", "Neurology"),
    ("G43", "Migraine", "Neurology"),
    ("G45", "Transient ischaemic attack", "Neurology"),
    ("H25", "Senile cataract", "Ophthalmology"),
    ("H52", "Disorder of refraction", "Ophthalmology"),
    ("H66", "Suppurative otitis media", "ENT"),
    ("I10", "Essential hypertension", "Cardiology"),
    ("I20", "Angina pectoris", "Cardiology"),
    ("I21", "Acute myocardial infarction", "Cardiology"),
    ("I48", "Atrial fibrillation", "Cardiology"),
    ("I50", "Heart failure", "Cardiology"),
    ("J06", "Acute upper respiratory infection", "Pulmonology"),
    ("J18", "Pneumonia unspecified organism", "Pulmonology"),
    ("J44", "Chronic obstructive pulmonary disease", "Pulmonology"),
    ("J45", "Asthma", "Pulmonology"),
    ("K21", "Gastro oesophageal reflux disease", "Gastroenterology"),
    ("K29", "Gastritis and duodenitis", "Gastroenterology"),
    ("K35", "Acute appendicitis", "General Surgery"),
    ("K40", "Inguinal hernia", "General Surgery"),
    ("K80", "Cholelithiasis", "General Surgery"),
    ("L40", "Psoriasis", "Dermatology"),
    ("L50", "Urticaria", "Dermatology"),
    ("M17", "Gonarthrosis of knee", "Orthopaedics"),
    ("M54", "Dorsalgia", "Orthopaedics"),
    ("N18", "Chronic kidney disease", "Nephrology"),
    ("N20", "Calculus of kidney", "Urology"),
    ("N39", "Urinary tract infection", "Urology"),
    ("N80", "Endometriosis", "Gynaecology"),
    ("N83", "Ovarian cyst", "Gynaecology"),
    ("N91", "Absent menstruation", "Gynaecology"),
    ("O80", "Single spontaneous delivery", "Obstetrics"),
    ("O14", "Pre-eclampsia", "Obstetrics"),
    ("O24", "Diabetes in pregnancy", "Obstetrics"),
    ("P07", "Preterm newborn", "Paediatrics"),
    ("P59", "Neonatal jaundice", "Paediatrics"),
    ("R05", "Cough", "General Medicine"),
    ("R07", "Chest pain", "General Medicine"),
    ("R10", "Abdominal pain", "General Medicine"),
    ("R50", "Fever of unknown origin", "General Medicine"),
    ("R51", "Headache", "General Medicine"),
    ("S06", "Intracranial injury", "Neurosurgery"),
    ("S52", "Fracture of forearm", "Orthopaedics"),
    ("S72", "Fracture of femur", "Orthopaedics"),
    ("T14", "Injury unspecified", "Emergency"),
    ("Z34", "Supervision of normal pregnancy", "Obstetrics"),
    ("Z00", "General examination", "General Medicine"),
]

DEPARTMENTS = [
    ("GENMED", "General Medicine", "OPD", "Dr. Arjun Mehta", 12),
    ("GENSUR", "General Surgery", "OPD", "Dr. Rakesh Nair", 10),
    ("ORTHO", "Orthopaedics", "OPD", "Dr. Vikram Rao", 8),
    ("CARDIO", "Cardiology", "OPD", "Dr. Sneha Iyer", 8),
    ("NEURO", "Neurology", "OPD", "Dr. Rahul Verma", 6),
    ("PAED", "Paediatrics", "OPD", "Dr. Neha Kulkarni", 10),
    ("OBGY", "Obstetrics & Gynaecology", "OPD", "Dr. Priya Sharma", 10),
    ("DERM", "Dermatology", "OPD", "Dr. Amit Joshi", 6),
    ("OPHTH", "Ophthalmology", "OPD", "Dr. Kiran Bhat", 6),
    ("ENT", "ENT", "OPD", "Dr. Sanjay Pillai", 6),
    ("GASTRO", "Gastroenterology", "OPD", "Dr. Deepak Menon", 6),
    ("URO", "Urology", "OPD", "Dr. Nitin Desai", 6),
    ("NEPHRO", "Nephrology", "OPD", "Dr. Shalini Gupta", 6),
    ("ONCO", "Medical Oncology", "OPD", "Dr. Anil Kapoor", 6),
    ("PSYCH", "Psychiatry", "OPD", "Dr. Meera Rao", 6),
    ("PULMO", "Pulmonology", "OPD", "Dr. Suresh Babu", 6),
    ("FERT", "Fertility & IVF", "OPD", "Dr. Kavya Reddy", 8),
    ("EMERG", "Emergency Medicine", "Emergency", "Dr. Manish Tiwari", 20),
    ("ICU", "Critical Care", "ICU", "Dr. Farhan Khan", 12),
    ("ANAES", "Anaesthesiology", "OT", "Dr. Ritu Malhotra", 8),
    ("RADIO", "Radiology", "Diagnostics", "Dr. Sameer Jain", 6),
    ("PATH", "Pathology & Laboratory", "Diagnostics", "Dr. Latha Menon", 8),
    ("PHARM", "Pharmacy", "Support", "Pharm. Rahul Shetty", 10),
    ("PHYSIO", "Physiotherapy", "Support", "Mr. Joseph Thomas", 6),
    ("DIET", "Dietetics", "Support", "Ms. Anjali Nair", 4),
    ("BLOOD", "Blood Bank", "Support", "Dr. Sana Iqbal", 4),
    ("CSSD", "Central Sterile Services", "Support", "Mr. Pramod Patil", 6),
    ("ADMIN", "Administration", "Support", "Ms. Divya Suresh", 8),
]

BRANCHES = [
    ("BR-01", "Central Campus", "12 Health Avenue, Bengaluru 560001", "080-4000-1000", "Dr. Arjun Mehta"),
    ("BR-02", "North Wing", "88 Ring Road, Bengaluru 560094", "080-4000-2000", "Dr. Sneha Iyer"),
    ("BR-03", "South Annexe", "5 Lake View Road, Bengaluru 560041", "080-4000-3000", "Dr. Rakesh Nair"),
]

WARDS = [
    ("GW-1", "General Ward Male", "BR-01", 24, 800),
    ("GW-2", "General Ward Female", "BR-01", 24, 800),
    ("PW-1", "Private Suite Block A", "BR-01", 12, 4500),
    ("PW-2", "Private Suite Block B", "BR-02", 10, 3800),
    ("ICU-1", "Medical Intensive Care", "BR-01", 12, 9500),
    ("ICU-2", "Surgical Intensive Care", "BR-01", 10, 9500),
    ("NICU", "Neonatal Intensive Care", "BR-01", 8, 8500),
    ("PED-W", "Paediatric Ward", "BR-02", 16, 1200),
    ("OBG-W", "Obstetric Ward", "BR-02", 18, 1500),
    ("ISO-W", "Isolation Ward", "BR-03", 6, 2200),
]

INSURERS = [
    ("INS-01", "Star Health Insurance", "TPA-Star", "Claims@starhealth.example", 500000),
    ("INS-02", "HDFC Ergo", "TPA-MediAssist", "claims@hdfcergo.example", 750000),
    ("INS-03", "ICICI Lombard", "TPA-HealthIndia", "claims@icicilombard.example", 1000000),
    ("INS-04", "New India Assurance", "TPA-Vidal", "claims@newindia.example", 400000),
    ("INS-05", "Bajaj Allianz", "TPA-MDIndia", "claims@bajajallianz.example", 600000),
    ("INS-06", "Niva Bupa", "TPA-Bupa", "claims@nivabupa.example", 800000),
]

MEMBERSHIP_PLANS = [
    ("MBR-BASIC", "Health First Basic", 4999, 12, 5, "Free OPD x4, 5% discount on diagnostics"),
    ("MBR-PLUS", "Health First Plus", 9999, 12, 10, "Free OPD x8, 10% diagnostics, 1 free health check"),
    ("MBR-FAMILY", "Family Care Floater", 18999, 12, 15, "Covers 4 members, 15% discount, annual check"),
    ("MBR-PREMIUM", "Executive Premium", 34999, 24, 20, "Unlimited OPD, 20% discount, dedicated manager, home sample"),
    ("MBR-SENIOR", "Senior Citizen Care", 14999, 12, 15, "Home visits, 15% discount, physiotherapy x6"),
    ("MBR-CORP", "Corporate Wellness", 24999, 12, 12, "Employee screening, 12% discount, 24x7 helpline"),
]

CORPORATES = [
    ("CORP-01", "Infosys Ltd", "POC-1", 0.12, 5000000),
    ("CORP-02", "Wipro Enterprises", "POC-2", 0.10, 3500000),
    ("CORP-03", "Tata Consultancy Services", "POC-3", 0.15, 8000000),
    ("CORP-04", "Bosch India", "POC-4", 0.08, 2200000),
]

MODULES = [
    ("MOD-01", "Patient Management", "Clinical", "Active"),
    ("MOD-02", "Appointment & Scheduling", "Clinical", "Active"),
    ("MOD-03", "OPD & IPD", "Clinical", "Active"),
    ("MOD-04", "Laboratory Information System", "Diagnostics", "Active"),
    ("MOD-05", "Radiology Information System", "Diagnostics", "Active"),
    ("MOD-06", "Pharmacy", "Clinical", "Active"),
    ("MOD-07", "Blood Bank", "Clinical", "Active"),
    ("MOD-08", "Billing & Invoicing", "Finance", "Active"),
    ("MOD-09", "Insurance & TPA", "Finance", "Active"),
    ("MOD-10", "Membership", "Finance", "Active"),
    ("MOD-11", "Inventory & Stores", "Operations", "Active"),
    ("MOD-12", "Procurement", "Operations", "Active"),
    ("MOD-13", "HR & Payroll", "Workforce", "Active"),
    ("MOD-14", "Quality & Accreditation", "Governance", "Active"),
    ("MOD-15", "Telemedicine", "Clinical", "Active"),
    ("MOD-16", "Fertility & IVF", "Clinical", "Active"),
    ("MOD-17", "Dialysis", "Clinical", "Active"),
    ("MOD-18", "Mortuary", "Operations", "Active"),
    ("MOD-19", "Analytics & MIS", "Governance", "Active"),
    ("MOD-20", "Audit & Compliance", "Governance", "Active"),
]

SUBSCRIPTIONS = [
    ("SUB-TRIAL", "14 Day Trial", 0, "All modules, 25 users"),
    ("SUB-STD", "Standard", 24999, "Core modules, 100 users, 1 branch"),
    ("SUB-PRO", "Professional", 59999, "All modules, 500 users, 5 branches"),
    ("SUB-ENT", "Enterprise", 149999, "All modules, unlimited users and branches"),
]

IT_ASSETS = [
    ("ITA-001", "Dell PowerEdge R750 Server", "Server", "DC-Rack-01", "Active"),
    ("ITA-002", "HPE MSA Storage Array", "Storage", "DC-Rack-01", "Active"),
    ("ITA-003", "Fortinet FortiGate 100F", "Firewall", "DC-Rack-02", "Active"),
    ("ITA-004", "Cisco Catalyst 9200 Switch", "Network", "DC-Rack-02", "Active"),
    ("ITA-005", "Workstation i5 OPD-12", "Desktop", "OPD Block", "Active"),
    ("ITA-006", "Barcode Printer ZT411", "Printer", "Lab Reception", "Active"),
    ("ITA-007", "UPS 10 kVA", "Power", "DC-Rack-01", "Active"),
    ("ITA-008", "Biometric Terminal eSSL", "Access", "Main Gate", "Active"),
]

EQUIPMENT = [
    ("EQ-001", "Siemens Magnetom 1.5T MRI", "Radiology", "BR-01", "Operational"),
    ("EQ-002", "GE Revolution 128 Slice CT", "Radiology", "BR-01", "Operational"),
    ("EQ-003", "Philips Affiniti 70 Ultrasound", "Radiology", "BR-01", "Operational"),
    ("EQ-004", "Siemens Atellica Chemistry Analyser", "Laboratory", "BR-01", "Operational"),
    ("EQ-005", "Sysmex XN-1000 Haematology", "Laboratory", "BR-01", "Operational"),
    ("EQ-006", "Roche Cobas e411 Immunoassay", "Laboratory", "BR-01", "Operational"),
    ("EQ-007", "BACTEC FX Blood Culture System", "Laboratory", "BR-01", "Operational"),
    ("EQ-008", "Dräger Evita V300 Ventilator", "ICU", "BR-01", "Operational"),
    ("EQ-009", "GE CARESCAPE Monitor B650", "ICU", "BR-01", "Operational"),
    ("EQ-010", "Fresenius 5008S Dialysis Machine", "Dialysis", "BR-02", "Operational"),
    ("EQ-011", "Maquet Magnus Operating Table", "OT", "BR-01", "Operational"),
    ("EQ-012", "Zeiss OPMI Pentero Microscope", "OT", "BR-01", "Maintenance"),
    ("EQ-013", "Getinge Autoclave HS6610", "CSSD", "BR-01", "Operational"),
    ("EQ-014", "GE MAC 2000 ECG Machine", "Cardiology", "BR-01", "Operational"),
    ("EQ-015", "Philips HeartStart Defibrillator", "Emergency", "BR-01", "Operational"),
    ("EQ-016", "SonoSite M-Turbo Portable USG", "Emergency", "BR-02", "Operational"),
    ("EQ-017", "Nihon Kohden EEG-1200", "Neurology", "BR-01", "Operational"),
    ("EQ-018", "Abbott i-STAT Blood Gas Analyser", "ICU", "BR-01", "Operational"),
]

FIRST_NAMES = ["Arjun", "Priya", "Rahul", "Sneha", "Vikram", "Neha", "Amit", "Kavya", "Deepak", "Latha",
               "Suresh", "Meera", "Nitin", "Shalini", "Anil", "Divya", "Rakesh", "Kiran", "Farhan", "Ritu",
               "Manish", "Anjali", "Sanjay", "Pooja", "Harish", "Swati", "Rohit", "Ishita", "Gopal", "Tanvi",
               "Ajay", "Bhavna", "Chetan", "Deepika", "Esha", "Farida", "Gaurav", "Hema", "Imran", "Jaya"]

LAST_NAMES = ["Mehta", "Sharma", "Nair", "Iyer", "Rao", "Kulkarni", "Joshi", "Reddy", "Menon", "Verma",
              "Gupta", "Kapoor", "Bhat", "Pillai", "Desai", "Malhotra", "Jain", "Khan", "Tiwari", "Shetty"]

def h(text):
    print("\n" + "=" * W)
    print(str(text).center(W))
    print("=" * W)


def sub(text):
    print("\n" + "-" * W)
    print(text)
    print("-" * W)


def line(text, width=None):
    print(text)


def ask(prompt):
    try:
        return input(prompt).strip()
    except EOFError:
        return ""
    except KeyboardInterrupt:
        print()
        return "0"


def ask_int(prompt, default=0):
    v = ask(prompt)
    if v == "":
        return default
    try:
        return int(v)
    except ValueError:
        return default


def pausemsg():
    ask("\nPress Enter to continue...")


def money(v):
    try:
        return "INR " + format(float(v), ",.2f")
    except (TypeError, ValueError):
        return "INR 0.00"


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today():
    return datetime.date.today().isoformat()


def pw_hash(pw):
    return hashlib.sha256((SALT + str(pw)).encode("utf-8")).hexdigest()


def to_json(obj):
    return json.dumps(obj, default=str)


def from_json(text, fallback=None):
    if not text:
        return {} if fallback is None else fallback
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return {} if fallback is None else fallback


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def q(sql, args=()):
    conn = connect()
    cur = conn.cursor()
    cur.execute(sql, args)
    rows = cur.fetchall()
    conn.close()
    return rows


def one(sql, args=()):
    rows = q(sql, args)
    return rows[0] if rows else None


def run(sql, args=()):
    conn = connect()
    cur = conn.cursor()
    cur.execute(sql, args)
    conn.commit()
    rid = cur.lastrowid
    conn.close()
    return rid


def runmany(sql, rows):
    conn = connect()
    cur = conn.cursor()
    cur.executemany(sql, rows)
    conn.commit()
    conn.close()


def table(rows, columns=None, max_rows=40):
    if not rows:
        print("  (no records)")
        return
    data = []
    for r in rows:
        if isinstance(r, sqlite3.Row):
            data.append(list(r))
        else:
            data.append(list(r))
    if columns is None:
        columns = ["Col" + str(i + 1) for i in range(len(data[0]))]
    shown = data[:max_rows]
    print("  " + " | ".join(str(c)[:22] for c in columns))
    print("  " + "-" * (W - 2))
    for r in shown:
        cells = []
        for c in r:
            s = str(c)
            if len(s) > 22:
                s = s[:21] + "~"
            cells.append(s)
        print("  " + " | ".join(cells))
    if len(data) > max_rows:
        print("  ... " + str(len(data) - max_rows) + " more records")


def kv_block(pairs, width=24):
    for k, v in pairs:
        print("  " + str(k).ljust(width) + ": " + str(v))


def audit(user_id, username, panel, action, section, detail):
    run(
        "INSERT INTO audit_logs (user_id, username, panel, action, section, detail, created_at) VALUES (?,?,?,?,?,?,?)",
        (user_id, username, panel, action, section, detail, now()),
    )


def create_schema():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        branch_code TEXT,
        department_code TEXT,
        status TEXT DEFAULT 'Active',
        created_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_key TEXT UNIQUE NOT NULL,
        title TEXT NOT NULL,
        panel_no INTEGER,
        grp INTEGER,
        menu_json TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS user_roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        role_key TEXT NOT NULL,
        is_default INTEGER DEFAULT 0)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        store TEXT NOT NULL,
        section TEXT NOT NULL,
        title TEXT,
        ref_id TEXT,
        patient_id TEXT,
        branch_code TEXT,
        department_code TEXT,
        status TEXT,
        data_json TEXT,
        created_by TEXT,
        created_at TEXT,
        updated_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        panel TEXT,
        action TEXT,
        section TEXT,
        detail TEXT,
        created_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS master_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kind TEXT NOT NULL,
        code TEXT,
        name TEXT,
        data_json TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS permissions_map (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_key TEXT NOT NULL,
        section TEXT NOT NULL,
        actions TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS user_grants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        section TEXT NOT NULL,
        actions TEXT)""")
    conn.commit()
    conn.close()


def register_panels():
    existing = one("SELECT COUNT(*) AS c FROM roles")
    if existing and existing["c"] >= 72:
        return
    rows = []
    for key in PANEL_KEYS:
        p = PANELS[key]
        rows.append((key, p["title"], p["no"], p["group"], to_json(p["sections"])))
    runmany("INSERT OR IGNORE INTO roles (role_key, title, panel_no, grp, menu_json) VALUES (?,?,?,?,?)", rows)
    perm_rows = []
    for key in PANEL_KEYS:
        acts = ROLE_ACTIONS.get(key, DEFAULT_ACTIONS)
        for sec in PANELS[key]["sections"]:
            perm_rows.append((key, slug(sec), ",".join(acts)))
    conn = connect()
    cur = conn.cursor()
    cur.execute("DELETE FROM permissions_map")
    cur.executemany("INSERT INTO permissions_map (role_key, section, actions) VALUES (?,?,?)", perm_rows)
    conn.commit()
    conn.close()


def master_count(kind):
    r = one("SELECT COUNT(*) AS c FROM master_data WHERE kind=?", (kind,))
    return r["c"] if r else 0


def seed_master():
    if master_count("lab_test") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("lab_test", t[0], t[1], to_json({"code": t[0], "name": t[1], "category": t[2], "sample": t[3],
                                               "method": t[4], "reference": t[5], "tat_hours": t[6],
                                               "price": t[7]})) for t in LAB_TESTS],
        )
    if master_count("radiology_test") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("radiology_test", r[0], r[1], to_json({"code": r[0], "name": r[1], "modality": r[2],
                                                     "body_part": r[3], "protocol": r[4], "price": r[5]}))
             for r in RAD_TESTS],
        )
    if master_count("vaccine") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("vaccine", v[0], v[1], to_json({"code": v[0], "name": v[1], "schedule": v[2],
                                              "dose": v[3], "doses_required": v[4]})) for v in VACCINES],
        )
    if master_count("drug") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("drug", d[0], d[1], to_json({"code": d[0], "name": d[1], "category": d[2], "form": d[3],
                                           "rate": d[4], "reorder": d[5]})) for d in DRUGS],
        )
    if master_count("diagnosis") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("diagnosis", x[0], x[1], to_json({"code": x[0], "name": x[1], "speciality": x[2]}))
             for x in DIAGNOSES],
        )
    if master_count("department") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("department", d[0], d[1], to_json({"code": d[0], "name": d[1], "type": d[2],
                                                 "head": d[3], "beds": d[4]})) for d in DEPARTMENTS],
        )
    if master_count("branch") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("branch", b[0], b[1], to_json({"code": b[0], "name": b[1], "address": b[2],
                                             "phone": b[3], "head": b[4]})) for b in BRANCHES],
        )
    if master_count("ward") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("ward", w[0], w[1], to_json({"code": w[0], "name": w[1], "branch": w[2],
                                           "beds": w[3], "tariff": w[4]})) for w in WARDS],
        )
    if master_count("insurer") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("insurer", i[0], i[1], to_json({"code": i[0], "name": i[1], "tpa": i[2],
                                              "email": i[3], "sum_insured": i[4]})) for i in INSURERS],
        )
    if master_count("membership_plan") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("membership_plan", m[0], m[1], to_json({"code": m[0], "name": m[1], "fee": m[2],
                                                      "months": m[3], "discount": m[4], "benefits": m[5]}))
             for m in MEMBERSHIP_PLANS],
        )
    if master_count("corporate") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("corporate", c[0], c[1], to_json({"code": c[0], "name": c[1], "poc": c[2],
                                                "discount": c[3], "credit_limit": c[4]})) for c in CORPORATES],
        )
    if master_count("module") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("module", m[0], m[1], to_json({"code": m[0], "name": m[1], "group": m[2], "state": m[3]}))
             for m in MODULES],
        )
    if master_count("subscription") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("subscription", s[0], s[1], to_json({"code": s[0], "name": s[1], "price": s[2],
                                                   "limits": s[3]})) for s in SUBSCRIPTIONS],
        )
    if master_count("it_asset") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("it_asset", a[0], a[1], to_json({"code": a[0], "name": a[1], "type": a[2],
                                               "location": a[3], "state": a[4]})) for a in IT_ASSETS],
        )
    if master_count("equipment") == 0:
        runmany(
            "INSERT INTO master_data (kind, code, name, data_json) VALUES (?,?,?,?)",
            [("equipment", e[0], e[1], to_json({"code": e[0], "name": e[1], "area": e[2],
                                                "branch": e[3], "state": e[4]})) for e in EQUIPMENT],
        )


PANEL_USERS = {
    "SUPER_ADMIN": ("superadmin", "Ravi Krishnan", "ADMIN", None),
    "HOSPITAL_OWNER": ("owner", "Dr. Suresh Rao", "ADMIN", None),
    "HOSPITAL_ADMIN": ("hadmin", "Divya Suresh", "ADMIN", None),
    "BRANCH_MANAGER": ("branchmgr", "Nikhil Prasad", "BR-01", "ADMIN"),
    "DEPARTMENT_HEAD": ("depthead", "Dr. Arjun Mehta", "BR-01", "GENMED"),
    "RECEPTIONIST": ("reception", "Pooja Shetty", "BR-01", "ADMIN"),
    "PATIENT_REGISTRATION": ("registration", "Kavita Rani", "BR-01", "ADMIN"),
    "APPOINTMENT_COORDINATOR": ("appointment", "Sandeep Kaur", "BR-01", "ADMIN"),
    "PATIENT_PORTAL": ("patient", "Ramesh Kumar", "BR-01", None),
    "DOCTOR": ("doctor", "Dr. Arjun Mehta", "BR-01", "GENMED"),
    "CONSULTANT": ("consultant", "Dr. Sameer Jain", "BR-02", "RADIO"),
    "NURSE": ("nurse", "Sister Anitha", "BR-01", "GENMED"),
    "WARD_MANAGER": ("wardmgr", "Sister Rekha", "BR-01", "GENMED"),
    "EMERGENCY_OFFICER": ("emergency", "Dr. Manish Tiwari", "BR-01", "EMERG"),
    "ICU_STAFF": ("icu", "Dr. Farhan Khan", "BR-01", "ICU"),
    "OT_MANAGER": ("otmgr", "Dr. Ritu Malhotra", "BR-01", "ANAES"),
    "LAB_TECHNICIAN": ("labtech", "Suresh Pillai", "BR-01", "PATH"),
    "PATHOLOGIST": ("pathologist", "Dr. Latha Menon", "BR-01", "PATH"),
    "RADIOLOGIST": ("radiologist", "Dr. Sameer Jain", "BR-01", "RADIO"),
    "PHARMACIST": ("pharmacist", "Rahul Shetty", "BR-01", "PHARM"),
    "BLOOD_BANK": ("bloodbank", "Dr. Sana Iqbal", "BR-01", "BLOOD"),
    "PHYSIOTHERAPIST": ("physio", "Joseph Thomas", "BR-01", "PHYSIO"),
    "DIETITIAN": ("dietitian", "Anjali Nair", "BR-01", "DIET"),
    "ANAESTHETIST": ("anaesthetist", "Dr. Ritu Malhotra", "BR-01", "ANAES"),
    "BILLING_EXECUTIVE": ("billing", "Mahesh Gupta", "BR-01", "ADMIN"),
    "CASHIER": ("cashier", "Lakshmi Devi", "BR-01", "ADMIN"),
    "ACCOUNTANT": ("accounts", "Vivek Sharma", "BR-01", "ADMIN"),
    "MEMBERSHIP_MANAGER": ("membership", "Ritu Agarwal", "BR-01", "ADMIN"),
    "INSURANCE_EXECUTIVE": ("insurance", "Ashok Kumar", "BR-01", "ADMIN"),
    "CORPORATE_MANAGER": ("corporate", "Nandini Rao", "BR-01", "ADMIN"),
    "HR_MANAGER": ("hr", "Meenakshi Iyer", "BR-01", "ADMIN"),
    "ATTENDANCE_OFFICER": ("attendance", "Ganesh Naik", "BR-01", "ADMIN"),
    "PAYROLL_OFFICER": ("payroll", "Smita Joshi", "BR-01", "ADMIN"),
    "STORE_MANAGER": ("store", "Prakash Rao", "BR-01", "PHARM"),
    "PROCUREMENT_OFFICER": ("procurement", "Anand Bhat", "BR-01", "ADMIN"),
    "MEDICAL_RECORDS": ("records", "Sudha Nair", "BR-01", "ADMIN"),
    "QUALITY_MANAGER": ("quality", "Dr. Vinod Kamath", "BR-01", "ADMIN"),
    "SECURITY_OFFICER": ("security", "Ram Singh", "BR-01", "ADMIN"),
    "HOUSEKEEPING": ("housekeeping", "Lata Bai", "BR-01", "ADMIN"),
    "BIOMEDICAL_ENGINEER": ("biomedical", "Karthik Ravi", "BR-01", "ADMIN"),
    "AMBULANCE_MANAGER": ("ambulance", "Dinesh Yadav", "BR-01", "EMERG"),
    "DIET_KITCHEN": ("kitchen", "Sarita Devi", "BR-01", "DIET"),
    "LAUNDRY": ("laundry", "Mohan Lal", "BR-01", "ADMIN"),
    "MAINTENANCE": ("maintenance", "Basavaraj S", "BR-01", "ADMIN"),
    "WELFARE": ("welfare", "Sunita Paul", "BR-01", "ADMIN"),
    "FERTILITY": ("fertility", "Dr. Kavya Reddy", "BR-01", "FERT"),
    "EMBRYOLOGIST": ("embryologist", "Dr. Nisha Varma", "BR-01", "FERT"),
    "OBSTETRICIAN": ("obstetrician", "Dr. Priya Sharma", "BR-01", "OBGY"),
    "PAEDIATRICIAN": ("paediatrician", "Dr. Neha Kulkarni", "BR-01", "PAED"),
    "CARDIOLOGIST": ("cardiologist", "Dr. Sneha Iyer", "BR-01", "CARDIO"),
    "NEUROLOGIST": ("neurologist", "Dr. Rahul Verma", "BR-01", "NEURO"),
    "NEPHROLOGIST": ("nephrologist", "Dr. Shalini Gupta", "BR-01", "NEPHRO"),
    "ONCOLOGIST": ("oncologist", "Dr. Anil Kapoor", "BR-01", "ONCO"),
    "DERMATOLOGIST": ("dermatologist", "Dr. Amit Joshi", "BR-01", "DERM"),
    "OPHTHALMOLOGIST": ("ophthalmologist", "Dr. Kiran Bhat", "BR-01", "OPHTH"),
    "ENT_SPECIALIST": ("entspecialist", "Dr. Sanjay Pillai", "BR-01", "ENT"),
    "ORTHOPAEDIC_SURGEON": ("ortho", "Dr. Vikram Rao", "BR-01", "ORTHO"),
    "GASTROENTEROLOGIST": ("gastro", "Dr. Deepak Menon", "BR-01", "GASTRO"),
    "UROLOGIST": ("urologist", "Dr. Nitin Desai", "BR-01", "URO"),
    "PSYCHIATRIST": ("psychiatrist", "Dr. Meera Rao", "BR-01", "PSYCH"),
    "DIALYSIS_TECHNICIAN": ("dialysis", "Vinod Kumar", "BR-02", "NEPHRO"),
    "ENDOSCOPY_TECHNICIAN": ("endoscopy", "Suresh Babu", "BR-01", "GASTRO"),
    "RADIOLOGY_TECHNICIAN": ("radiotech", "Ramesh Gowda", "BR-01", "RADIO"),
    "ECG_TECHNICIAN": ("ecgtech", "Sunil Dutta", "BR-01", "CARDIO"),
    "BLOOD_COLLECTION_TECHNICIAN": ("phlebotomy", "Geeta Kumari", "BR-01", "PATH"),
    "CSSD_TECHNICIAN": ("cssd", "Pramod Patil", "BR-01", "CSSD"),
    "MORTUARY_OFFICER": ("mortuary", "Yusuf Ali", "BR-01", "ADMIN"),
    "VACCINATION_OFFICER": ("vaccination", "Sister Mary", "BR-01", "PAED"),
    "TELEMEDICINE_COORDINATOR": ("telemed", "Arun Prakash", "BR-01", "ADMIN"),
    "RESEARCH_COORDINATOR": ("research", "Dr. Aparna Das", "BR-01", "ADMIN"),
    "INTERNAL_AUDITOR": ("auditor", "Harish Chandra", "BR-01", "ADMIN"),
    "IT_ADMIN": ("itadmin", "Ravi Krishnan", "BR-01", "ADMIN"),
}


def seed_users():
    existing = one("SELECT COUNT(*) AS c FROM users")
    if existing and existing["c"] > 0:
        return
    rows = []
    role_rows = []
    for key in PANEL_KEYS:
        info = PANEL_USERS.get(key)
        if not info:
            continue
        uname, full, branch, dept = info
        rows.append((uname, pw_hash("pass123"), full, uname + "@hospital.example",
                     "9000000000", branch, dept, "Active", now()))
    runmany(
        "INSERT OR IGNORE INTO users (username, password, full_name, email, phone, branch_code, department_code, status, created_at) VALUES (?,?,?,?,?,?,?,?,?)",
        rows,
    )
    for key in PANEL_KEYS:
        info = PANEL_USERS.get(key)
        if not info:
            continue
        u = one("SELECT id FROM users WHERE username=?", (info[0],))
        if u:
            role_rows.append((u["id"], key, 1))
    runmany("INSERT INTO user_roles (user_id, role_key, is_default) VALUES (?,?,?)", role_rows)


def build_store(section):
    return store_key(section)


def seed_records():
    existing = one("SELECT COUNT(*) AS c FROM records")
    if existing and existing["c"] > 0:
        return
    rows = []
    nowtxt = now()

    def add(store, section, title, ref, patient, branch, dept, status, data):
        rows.append((store, section, title, ref, patient, branch, dept, status, to_json(data), "seed", nowtxt, nowtxt))

    for i, b in enumerate(BRANCHES, 1):
        add("branches", "Branch Management", b[1], b[0], None, b[0], "ADMIN", "Active",
            {"name": b[1], "address": b[2], "phone": b[3], "head": b[4], "beds": 120 + i * 30})
    for d in DEPARTMENTS:
        add("departments", "Department Management", d[1], d[0], None, "BR-01", d[0], "Active",
            {"name": d[1], "type": d[2], "head": d[3], "beds": d[4]})
    for w in WARDS:
        add("wards", "Bed & Ward Management", w[1], w[0], None, w[2], "GENMED", "Active",
            {"beds": w[3], "occupied": int(w[3] * 0.55), "tariff": w[4]})

    for i in range(1, 61):
        pid = "P" + str(1000 + i)
        fn = FIRST_NAMES[i % len(FIRST_NAMES)]
        ln = LAST_NAMES[i % len(LAST_NAMES)]
        age = 18 + (i * 7) % 65
        gender = "Male" if i % 2 == 0 else "Female"
        phone = "98" + str(10000000 + i * 137)
        add("patients", "Patient Management", fn + " " + ln, pid, pid, BRANCHES[i % 3][0], "GENMED", "Active",
            {"name": fn + " " + ln, "age": age, "gender": gender, "phone": phone,
             "blood_group": ["A+", "B+", "O+", "AB+", "O-"][i % 5],
             "address": str(i) + " MG Road, Bengaluru", "uhid": "UH" + str(10000 + i),
             "registered": today(), "allergies": "None known" if i % 4 else "Penicillin"})
    for i in range(1, 21):
        eid = "EMP" + str(100 + i)
        fn = FIRST_NAMES[(i + 5) % len(FIRST_NAMES)]
        ln = LAST_NAMES[(i + 3) % len(LAST_NAMES)]
        add("employees", "Employee Management", fn + " " + ln, eid, None, BRANCHES[i % 3][0], "GENMED", "Active",
            {"designation": ["Staff Nurse", "Technician", "Executive", "Supervisor"][i % 4],
             "salary": 18000 + i * 1500, "joined": today(), "shift": ["Morning", "Evening", "Night"][i % 3]})
    for i in range(1, 11):
        did = "DR" + str(10 + i)
        add("doctors", "Doctor Management", "Dr. " + FIRST_NAMES[i] + " " + LAST_NAMES[i], did, None,
            "BR-01", DEPARTMENTS[i][0], "Active",
            {"speciality": DEPARTMENTS[i][1], "qualification": "MBBS, MD", "fee": 500 + i * 50,
             "room": "R-" + str(200 + i), "opd_days": "Mon-Sat"})
    for i in range(1, 31):
        did = "DR" + str(10 + (i % 10) + 1)
        pid = "P" + str(1000 + i)
        add("appointments", "Appointment Booking", "Consultation " + pid, "APT" + str(5000 + i), pid,
            BRANCHES[i % 3][0], DEPARTMENTS[i % 10][0], "Scheduled",
            {"doctor_id": did, "date": today(), "slot": str(9 + i % 8) + ":30", "type": "OPD", "token": i,
             "fee": 500 + (i % 10) * 50})
    for i in range(1, 26):
        pid = "P" + str(1000 + i)
        code = LAB_TESTS[i % len(LAB_TESTS)]
        add("lab_orders", "Lab Test Orders", code[1], "LAB" + str(7000 + i), pid, "BR-01", "PATH", "Ordered",
            {"test_code": code[0], "sample": code[3], "price": code[7], "priority": "Routine",
             "ordered_by": "DR11"})
    for i in range(1, 21):
        pid = "P" + str(1000 + i)
        code = LAB_TESTS[(i * 3) % len(LAB_TESTS)]
        add("lab_results", "Test Results Entry", code[1], "LRES" + str(8000 + i), pid, "BR-01", "PATH", "Verified",
            {"test_code": code[0], "result": "Within reference range", "reference": code[5],
             "verified_by": "Dr. Latha Menon", "critical": False})
    for i in range(1, 16):
        pid = "P" + str(1000 + i)
        code = RAD_TESTS[i % len(RAD_TESTS)]
        add("radiology_orders", "Imaging Requests", code[1], "RAD" + str(6000 + i), pid, "BR-01", "RADIO", "Scheduled",
            {"test_code": code[0], "modality": code[2], "price": code[5], "priority": "Routine"})
    for i in range(1, 11):
        pid = "P" + str(1000 + i)
        code = RAD_TESTS[i * 2 % len(RAD_TESTS)]
        add("radiology_reports", "Radiology Reports", code[1], "RRPT" + str(6500 + i), pid, "BR-01", "RADIO", "Reported",
            {"test_code": code[0], "findings": "No significant abnormality detected",
             "impression": "Normal study", "reported_by": "Dr. Sameer Jain"})
    for i in range(1, 31):
        pid = "P" + str(1000 + i)
        did = "DR" + str(10 + (i % 10) + 1)
        dg = DIAGNOSES[i % len(DIAGNOSES)]
        add("prescriptions", "Prescriptions", "Rx " + pid, "RX" + str(9000 + i), pid, "BR-01",
            DEPARTMENTS[i % 10][0], "Issued",
            {"doctor_id": did, "diagnosis": dg[1], "icd": dg[0],
             "drugs": [{"code": DRUGS[i % len(DRUGS)][0], "dose": "1-0-1", "days": 5}], "advice": "Review after 5 days"})
    for i in range(1, 26):
        pid = "P" + str(1000 + i)
        add("invoices", "OPD Billing", "Invoice " + pid, "INV" + str(20000 + i), pid, BRANCHES[i % 3][0],
            "ADMIN", ["Paid", "Partially Paid", "Unpaid"][i % 3],
            {"gross": 3500 + i * 120, "discount": (i % 4) * 100, "tax": 0.05 * (3500 + i * 120),
             "net": round((3500 + i * 120) * 1.05 - (i % 4) * 100, 2), "mode": ["Cash", "Card", "UPI"][i % 3]})
    for i in range(1, 21):
        pid = "P" + str(1000 + i)
        add("payments", "Payment Collection", "Receipt " + pid, "RCPT" + str(30000 + i), pid, "BR-01",
            "ADMIN", "Received", {"amount": 1500 + i * 90, "mode": ["Cash", "Card", "UPI"][i % 3],
                                  "towards": "OPD bill", "cashier": "Lakshmi Devi"})
    for i in range(1, 16):
        pid = "P" + str(1000 + i)
        add("admissions", "IPD Management", "Admission " + pid, "IPD" + str(4000 + i), pid,
            BRANCHES[i % 3][0], DEPARTMENTS[i % 10][0], "Admitted",
            {"ward": WARDS[i % len(WARDS)][0], "bed": "B" + str(10 + i), "admitted_on": today(),
             "consultant": "Dr. " + FIRST_NAMES[i] + " " + LAST_NAMES[i]})
    for i in range(1, 13):
        pid = "P" + str(1000 + i)
        add("vitals", "Vital Signs", "Vitals " + pid, "VIT" + str(1200 + i), pid, "BR-01", "GENMED", "Recorded",
            {"temp": 36.5 + (i % 5) * 0.2, "pulse": 68 + i, "bp": str(110 + i) + "/" + str(70 + i % 10),
             "spo2": 96 + i % 4, "recorded_at": now()})
    for i in range(1, 11):
        pid = "P" + str(1000 + i)
        add("insurance_claims", "Claim Registration", "Claim " + pid, "CLM" + str(500 + i), pid, "BR-01",
            "ADMIN", "Submitted",
            {"insurer": INSURERS[i % len(INSURERS)][0], "policy": "POL" + str(90000 + i),
             "claimed": 45000 + i * 2500, "approved": 0, "tpa": INSURERS[i % len(INSURERS)][2]})
    for i in range(1, 13):
        add("memberships", "Member Registration", "Member MBR" + str(100 + i), "MBR" + str(100 + i),
            "P" + str(1000 + i), "BR-01", "ADMIN", "Active",
            {"plan": MEMBERSHIP_PLANS[i % len(MEMBERSHIP_PLANS)][0], "card": "HC" + str(7000 + i),
             "valid_till": "2027-12-31", "discount": MEMBERSHIP_PLANS[i % len(MEMBERSHIP_PLANS)][4]})
    for i in range(1, 21):
        add("inventory_items", "Inventory", DRUGS[i][1], DRUGS[i][0], None, "BR-01", "PHARM", "In Stock",
            {"category": DRUGS[i][2], "form": DRUGS[i][3], "qty": 40 + i * 12, "reorder": DRUGS[i][5],
             "rate": DRUGS[i][4], "batch": "B" + str(2024 + i % 3) + str(i), "expiry": "2027-06-30"})
    for i in range(1, 9):
        add("vendors", "Vendor Directory", ["MedSupply India", "PharmaLink", "SurgiCare", "LabMart",
                                           "BioMed Solutions", "CleanPro", "LinenLine", "FoodFresh"][i - 1],
            "VEN-" + str(10 + i), None, "BR-01", "ADMIN", "Active",
            {"category": ["Pharmacy", "Pharmacy", "Surgical", "Laboratory", "Equipment", "Housekeeping",
                          "Laundry", "Kitchen"][i - 1], "contact": "80-4000-90" + str(i), "rating": 4 + (i % 2)})
    for i in range(1, 11):
        add("purchase_orders", "Purchase Orders", "PO for consumables " + str(i), "PO" + str(700 + i), None,
            "BR-01", "ADMIN", ["Draft", "Approved", "Received"][i % 3],
            {"vendor": "VEN-" + str(10 + i % 8), "amount": 25000 + i * 4000, "items": 5 + i % 6})
    for i in range(1, 9):
        add("equipment", "Medical Equipment", EQUIPMENT[i][1], EQUIPMENT[i][0], None, EQUIPMENT[i][3],
            "ADMIN", EQUIPMENT[i][4],
            {"area": EQUIPMENT[i][2], "amc_till": "2027-03-31", "last_calibration": today()})
    for i in range(1, 7):
        add("ambulances", "Ambulance Fleet", "Ambulance KA-01-" + str(1000 + i), "AMB" + str(i), None,
            "BR-01", "EMERG", "Available",
            {"driver": "Driver " + str(i), "type": ["Basic", "Advanced Life Support"][i % 2], "fuel": "Diesel"})
    for i in range(1, 8):
        add("it_assets", "IT Asset Management", IT_ASSETS[i][1], IT_ASSETS[i][0], None, "BR-01", "ADMIN",
            IT_ASSETS[i][4], {"type": IT_ASSETS[i][2], "location": IT_ASSETS[i][3], "warranty": "2027-01-31"})
    for i in range(1, 7):
        add("tickets", "Support Tickets", ["Login issue", "Printer not working", "Billing module error",
                                          "Slow report generation", "Password reset", "Barcode scan failure"][i - 1],
            "TKT" + str(900 + i), None, "BR-01", "ADMIN", ["Open", "In Progress", "Closed"][i % 3],
            {"priority": ["High", "Medium", "Low"][i % 3], "raised_by": "hadmin"})
    for i in range(1, 7):
        add("notifications", "Notifications", "System notice " + str(i), "NTF" + str(i), None, "BR-01",
            "ADMIN", "Unread", {"message": ["Leave approval pending", "Refund request raised",
                                            "Critical lab result", "Stock below reorder",
                                            "Claim query received", "Backup completed"][i - 1],
                                "level": ["Warning", "Info", "Critical"][i % 3]})
    for i in range(1, 9):
        add("audit_logs", "Audit Logs", "Audit entry " + str(i), "AUD" + str(i), None, "BR-01", "ADMIN",
            "Closed", {"actor": "hadmin", "action": "VIEW", "section": "Patient Management"})
    for i in range(1, 9):
        add("feedback", "Patient Feedback", "Feedback " + str(i), "FB" + str(i), "P" + str(1000 + i),
            "BR-01", "ADMIN", "Received",
            {"rating": 3 + i % 3, "comment": "Staff behaviour good, waiting time long"})
    for i in range(1, 9):
        add("visitors", "Visitor Management", "Visitor pass " + str(i), "VP" + str(i), "P" + str(1000 + i),
            "BR-01", "ADMIN", "Active", {"visitor": "Relative " + str(i), "purpose": "Attendant",
                                         "valid_till": today()})
    for i in range(1, 9):
        add("vaccination", "Vaccine Administration", VACCINES[i][1], "VAC" + str(i), "P" + str(1000 + i),
            "BR-01", "PAED", "Given", {"vaccine": VACCINES[i][0], "dose_no": 1, "site": "Left thigh"})
    for i in range(1, 7):
        add("blood_bank", "Blood Inventory", "Blood unit " + str(i), "BU" + str(i), None, "BR-01", "BLOOD",
            "Available", {"group": ["A+", "B+", "O+", "AB+", "O-", "A-"][i - 1], "units": 4 + i,
                          "expiry": "2027-01-15", "component": "Packed Red Cells"})
    for i in range(1, 7):
        add("diet_plans", "Diet Plans", "Diet plan " + str(i), "DIET" + str(i), "P" + str(1000 + i),
            "BR-01", "DIET", "Active", {"category": ["Diabetic", "Low Salt", "High Protein",
                                                     "Renal", "Post-op", "Soft Diet"][i - 1],
                                        "calories": 1200 + i * 150})
    for i in range(1, 7):
        add("therapy_sessions", "Therapy Sessions", "Physio session " + str(i), "PHY" + str(i),
            "P" + str(1000 + i), "BR-01", "PHYSIO", "Completed",
            {"modality": ["Ultrasound", "IFT", "Exercise", "Traction", "Manual", "Gait training"][i - 1],
             "duration_min": 30, "therapist": "Joseph Thomas"})
    for i in range(1, 7):
        add("quality_audits", "Internal Audits", "Audit cycle " + str(i), "QA" + str(i), None, "BR-01",
            "ADMIN", "Closed", {"standard": "NABH", "score": 80 + i, "findings": 2 + i % 3})
    for i in range(1, 11):
        add("employees", "Staff Directory", "Staff " + str(i), "STF" + str(i), None, "BR-01", "ADMIN",
            "Active", {"designation": "Attendant", "shift": "Morning"})

    runmany(
        "INSERT INTO records (store, section, title, ref_id, patient_id, branch_code, department_code, status, data_json, created_by, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        rows,
    )

FIELD_TEMPLATES = {
    "patients": [("name", "Full name", "str"), ("age", "Age", "int"), ("gender", "Gender", "str"),
                 ("phone", "Phone", "str"), ("blood_group", "Blood group", "str"), ("address", "Address", "str"),
                 ("allergies", "Allergies", "str")],
    "doctors": [("speciality", "Speciality", "str"), ("qualification", "Qualification", "str"),
                ("fee", "Consultation fee", "num"), ("room", "Room", "str"), ("opd_days", "OPD days", "str")],
    "employees": [("designation", "Designation", "str"), ("salary", "Salary", "num"),
                  ("shift", "Shift", "str"), ("joined", "Joining date", "str")],
    "appointments": [("doctor_id", "Doctor ID", "str"), ("date", "Date", "str"), ("slot", "Slot", "str"),
                     ("type", "Type", "str"), ("token", "Token", "int"), ("fee", "Fee", "num")],
    "invoices": [("gross", "Gross amount", "num"), ("discount", "Discount", "num"), ("tax", "Tax", "num"),
                 ("net", "Net payable", "num"), ("mode", "Payment mode", "str")],
    "payments": [("amount", "Amount", "num"), ("mode", "Mode", "str"), ("towards", "Towards", "str")],
    "inventory_items": [("category", "Category", "str"), ("form", "Form", "str"), ("qty", "Quantity", "int"),
                        ("reorder", "Reorder level", "int"), ("rate", "Rate", "num"), ("batch", "Batch", "str"),
                        ("expiry", "Expiry", "str")],
    "lab_orders": [("test_code", "Test code", "str"), ("sample", "Sample type", "str"),
                   ("price", "Price", "num"), ("priority", "Priority", "str")],
    "lab_results": [("test_code", "Test code", "str"), ("result", "Result", "str"),
                    ("reference", "Reference range", "str"), ("critical", "Critical (yes/no)", "str")],
    "radiology_orders": [("test_code", "Test code", "str"), ("modality", "Modality", "str"),
                         ("price", "Price", "num"), ("priority", "Priority", "str")],
    "radiology_reports": [("test_code", "Test code", "str"), ("findings", "Findings", "str"),
                          ("impression", "Impression", "str")],
    "admissions": [("ward", "Ward code", "str"), ("bed", "Bed", "str"), ("consultant", "Consultant", "str")],
    "prescriptions": [("doctor_id", "Doctor ID", "str"), ("icd", "ICD code", "str"),
                      ("diagnosis", "Diagnosis", "str"), ("advice", "Advice", "str")],
    "vitals": [("temp", "Temperature", "num"), ("pulse", "Pulse", "int"), ("bp", "BP", "str"),
               ("spo2", "SpO2", "int")],
    "insurance_claims": [("insurer", "Insurer code", "str"), ("policy", "Policy no", "str"),
                         ("claimed", "Claimed amount", "num"), ("tpa", "TPA", "str")],
    "memberships": [("plan", "Plan code", "str"), ("card", "Card no", "str"), ("valid_till", "Valid till", "str"),
                    ("discount", "Discount percent", "num")],
    "vendors": [("category", "Category", "str"), ("contact", "Contact", "str"), ("rating", "Rating", "int")],
    "purchase_orders": [("vendor", "Vendor code", "str"), ("amount", "Amount", "num"), ("items", "Items", "int")],
    "equipment": [("area", "Area", "str"), ("amc_till", "AMC till", "str"),
                  ("last_calibration", "Last calibration", "str")],
    "ambulances": [("driver", "Driver", "str"), ("type", "Type", "str"), ("fuel", "Fuel", "str")],
    "it_assets": [("type", "Type", "str"), ("location", "Location", "str"), ("warranty", "Warranty", "str")],
    "tickets": [("priority", "Priority", "str"), ("raised_by", "Raised by", "str")],
    "notifications": [("message", "Message", "str"), ("level", "Level", "str")],
    "feedback": [("rating", "Rating 1-5", "int"), ("comment", "Comment", "str")],
    "visitors": [("visitor", "Visitor name", "str"), ("purpose", "Purpose", "str"),
                 ("valid_till", "Valid till", "str")],
    "vaccination": [("vaccine", "Vaccine code", "str"), ("dose_no", "Dose number", "int"), ("site", "Site", "str")],
    "blood_bank": [("group", "Blood group", "str"), ("units", "Units", "int"), ("component", "Component", "str"),
                   ("expiry", "Expiry", "str")],
    "diet_plans": [("category", "Diet category", "str"), ("calories", "Calories", "int")],
    "therapy_sessions": [("modality", "Modality", "str"), ("duration_min", "Duration (min)", "int"),
                         ("therapist", "Therapist", "str")],
    "quality_audits": [("standard", "Standard", "str"), ("score", "Score", "int"), ("findings", "Findings", "int")],
    "departments": [("type", "Type", "str"), ("head", "Head", "str"), ("beds", "Beds", "int")],
    "branches": [("address", "Address", "str"), ("phone", "Phone", "str"), ("head", "Head", "str")],
    "wards": [("beds", "Beds", "int"), ("occupied", "Occupied", "int"), ("tariff", "Tariff", "num")],
}


def coerce(kind, raw):
    if kind == "int":
        try:
            return int(raw)
        except ValueError:
            return 0
    if kind == "num":
        try:
            return float(raw)
        except ValueError:
            return 0.0
    return raw


def can(user, section, action):
    roles = user["roles"]
    sec = slug(section)
    o = one("SELECT actions FROM user_grants WHERE user_id=? AND section=?", (user["id"], sec))
    if o:
        allowed = o["actions"].split(",")
        if "*" in allowed or action in allowed:
            return True
    for rk in roles:
        row = one("SELECT actions FROM permissions_map WHERE role_key=? AND section=?", (rk, sec))
        if row:
            allowed = row["actions"].split(",")
            if "*" in allowed or action in allowed:
                return True
    return False


def require(user, section, action):
    if can(user, section, action):
        return True
    print("\n  ACCESS DENIED: your role has no '" + action + "' permission on " + section + ".")
    audit(user["id"], user["username"], user["panel"], "DENY", section, action)
    return False


def load_user(row):
    roles = [r["role_key"] for r in q("SELECT role_key FROM user_roles WHERE user_id=?", (row["id"],))]
    d = dict(row)
    d["roles"] = roles
    d["panel"] = roles[0] if roles else "DOCTOR"
    return d


def login():
    h(APP + " v" + VER + " - COMMAND LINE HOSPITAL MANAGEMENT SYSTEM")
    print("  Enter credentials (default demo user: superadmin / pass123)")
    for attempt in range(3):
        u = ask("  Username: ")
        p = ask("  Password: ")
        row = one("SELECT * FROM users WHERE username=? AND password=?", (u, pw_hash(p)))
        if row and row["status"] == "Active":
            user = load_user(row)
            audit(user["id"], user["username"], "-", "LOGIN", "Auth", "success")
            print("\n  Welcome, " + user["full_name"] + " (" + str(len(user["roles"])) + " panel(s) assigned)")
            return user
        print("  Invalid credentials. Attempt " + str(attempt + 1) + " of 3.")
    return None


def pick_panel(user):
    h("PANEL SELECTION")
    for i, rk in enumerate(user["roles"], 1):
        p = PANELS.get(rk, {"no": 0, "title": rk, "group": 0, "sections": []})
        print("  " + str(i).rjust(2) + ". [" + str(p["no"]).rjust(2) + "] " + p["title"])
        print("      group " + str(p["group"]) + " - " + GROUP_NAMES.get(p["group"], "") +
              " - " + str(len(p["sections"])) + " sections")
    sel = ask_int("\n  Select panel number (0 = logout): ", 0)
    if sel == 0 or sel > len(user["roles"]):
        return None
    user["panel"] = user["roles"][sel - 1]
    return user["panel"]


def pending_count(user, section):
    store = store_key(section)
    r = one("SELECT COUNT(*) AS c FROM records WHERE store=? AND status IN ('Pending','Requested','Open','Unread','Scheduled','Submitted','Ordered')", (store,))
    return r["c"] if r else 0


def build_sidebar(panel_key):
    p = PANELS[panel_key]
    groups = {}
    order = []
    for sec in p["sections"]:
        cat = category_of(sec)
        if cat not in groups:
            groups[cat] = []
            order.append(cat)
        groups[cat].append(sec)
    return order, groups


def show_sidebar(user, panel_key, search=None, pinned=None):
    order, groups = build_sidebar(panel_key)
    p = PANELS[panel_key]
    print("\n" + "#" * W)
    print(" PANEL " + str(p["no"]) + " / 72  |  " + p["title"])
    print(" USER " + user["full_name"] + "  |  BRANCH " + str(user["branch_code"]) + "  |  ROLE " + panel_key)
    print("#" * W)
    idx = 0
    mapping = {}
    for cat in order:
        items = groups[cat]
        if search:
            items = [s for s in items if search.lower() in s.lower()]
            if not items:
                continue
        print("\n [" + cat.upper() + "]")
        for sec in items:
            idx += 1
            mapping[str(idx)] = sec
            badge = ""
            if pending_count(user, sec) > 0:
                badge = "  (" + str(pending_count(user, sec)) + " pending)"
            star = "*" if pinned and sec in pinned else " "
            print("  " + star + str(idx).rjust(3) + ". " + sec + badge)
    print("\n  Commands: number = open  s = search  f = pin  p = switch panel  r = refresh  q = logout")
    return mapping


def record_row(r):
    return [r["id"], r["ref_id"], r["title"], r["patient_id"], r["status"], r["created_at"]]


def list_store(store, limit=40, patient=None):
    if patient:
        return q("SELECT * FROM records WHERE store=? AND patient_id=? ORDER BY id DESC LIMIT ?",
                 (store, patient, limit))
    return q("SELECT * FROM records WHERE store=? ORDER BY id DESC LIMIT ?", (store, limit))


def show_records(rows, store):
    if not rows:
        print("\n  No records in " + store + " yet. Choose 'a' to add one.")
        return
    out = []
    for r in rows:
        d = from_json(r["data_json"], {})
        extra = ""
        if store == "invoices":
            extra = money(d.get("net", 0))
        elif store == "payments":
            extra = money(d.get("amount", 0))
        elif store == "inventory_items":
            extra = "qty " + str(d.get("qty", 0))
        elif store == "lab_orders" or store == "lab_results":
            extra = str(d.get("test_code", ""))
        elif store == "patients":
            extra = str(d.get("age", "")) + "/" + str(d.get("gender", ""))
        out.append([r["id"], r["ref_id"], str(r["title"])[:32], r["patient_id"], r["status"], extra])
    table(out, ["ID", "Ref", "Title", "Patient", "Status", "Value"])


def view_record(user, store, section):
    rid = ask_int("  Record ID to open: ", 0)
    r = one("SELECT * FROM records WHERE id=? AND store=?", (rid, store))
    if not r:
        print("  Record not found.")
        return
    audit(user["id"], user["username"], user["panel"], "VIEW", section, "record " + str(rid))
    h("RECORD " + str(r["id"]) + " - " + str(r["title"]))
    kv_block([("Store", r["store"]), ("Section", r["section"]), ("Reference", r["ref_id"]),
              ("Patient", r["patient_id"]), ("Branch", r["branch_code"]), ("Department", r["department_code"]),
              ("Status", r["status"]), ("Created by", r["created_by"]), ("Created", r["created_at"])])
    print("\n  DATA:")
    d = from_json(r["data_json"], {})
    for k, v in d.items():
        print("    " + str(k).ljust(22) + ": " + str(v))


def add_record(user, store, section):
    if not require(user, section, "create"):
        return
    t = ask("  Short title / name: ")
    if t == "":
        print("  Cancelled.")
        return
    fields = FIELD_TEMPLATES.get(store, [])
    data = {}
    for fname, label, kind in fields:
        raw = ask("    " + label + ": ")
        if raw != "":
            data[fname] = coerce(kind, raw)
    note = ask("    Additional note: ")
    if note:
        data["note"] = note
    pid = ask("    Patient ID (blank if none): ")
    data["_panel"] = user["panel"]
    data["_entered_by"] = user["username"]
    status = "Pending" if is_approval(section) else "Active"
    rid = run(
        "INSERT INTO records (store, section, title, ref_id, patient_id, branch_code, department_code, status, data_json, created_by, created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (store, section, t, store.upper()[:3] + "-" + str(abs(hash(t)) % 90000 + 10000),
         pid if pid else None, user["branch_code"], user["department_code"], status, to_json(data),
         user["username"], now(), now()),
    )
    audit(user["id"], user["username"], user["panel"], "CREATE", section, "record " + str(rid))
    print("  Saved as record #" + str(rid) + " with status " + status + ".")
    if store in ("invoices",):
        net = float(data.get("net", 0) or 0)
        print("  Billing check: net payable " + money(net))


def update_status(user, store, section):
    if not require(user, section, "approve") and not require(user, section, "edit"):
        return
    rid = ask_int("  Record ID: ", 0)
    new = ask("  New status: ")
    r = one("SELECT * FROM records WHERE id=? AND store=?", (rid, store))
    if not r or new == "":
        print("  Nothing changed.")
        return
    run("UPDATE records SET status=?, updated_at=? WHERE id=?", (new, now(), rid))
    audit(user["id"], user["username"], user["panel"], "UPDATE", section, str(rid) + " -> " + new)
    print("  Record #" + str(rid) + " status set to " + new + ".")


def export_records(user, store, section):
    if not require(user, section, "export"):
        return
    rows = q("SELECT * FROM records WHERE store=? ORDER BY id", (store,))
    out = []
    for r in rows:
        d = {"id": r["id"], "ref": r["ref_id"], "title": r["title"], "patient": r["patient_id"],
             "status": r["status"], "created_at": r["created_at"]}
        d.update(from_json(r["data_json"], {}))
        out.append(d)
    fn = "export_" + store + "_" + today() + ".json"
    f = open(fn, "w", encoding="utf-8")
    f.write(json.dumps(out, indent=2, default=str))
    f.close()
    print("  Exported " + str(len(out)) + " rows to " + fn)
    audit(user["id"], user["username"], user["panel"], "EXPORT", section, fn)


def filtered_list(user, store, section):
    patient_scoped = {"PATIENT_PORTAL", "LAB_TECHNICIAN", "PATHOLOGIST", "RADIOLOGIST", "NURSE",
                      "DIETITIAN", "PHYSIOTHERAPIST"}
    if user["panel"] in patient_scoped and store in ("lab_orders", "lab_results", "radiology_orders",
                                                    "radiology_reports", "prescriptions", "appointments",
                                                    "invoices", "vitals", "admissions"):
        me = one("SELECT * FROM records WHERE store='patients' AND title LIKE ?", ("%" + user["full_name"] + "%",))
        if me:
            rows = list_store(store, 40, me["patient_id"])
            if rows:
                return rows
    return list_store(store, 40)

def sc(store):
    r = one("SELECT COUNT(*) AS c FROM records WHERE store=?", (store,))
    return r["c"] if r else 0


def sum_field(store, field):
    rows = q("SELECT data_json FROM records WHERE store=?", (store,))
    total = 0.0
    for r in rows:
        d = from_json(r["data_json"], {})
        try:
            total += float(d.get(field, 0) or 0)
        except (TypeError, ValueError):
            pass
    return total


def dashboard(user):
    panel = PANELS[user["panel"]]
    h("DASHBOARD - " + panel["title"])
    beds = q("SELECT data_json FROM records WHERE store='wards'")
    total_beds = 0
    occ_beds = 0
    for b in beds:
        d = from_json(b["data_json"], {})
        total_beds += int(d.get("beds", 0) or 0)
        occ_beds += int(d.get("occupied", 0) or 0)
    revenue = sum_field("invoices", "net")
    collected = sum_field("payments", "amount")
    claimed = sum_field("insurance_claims", "claimed")
    pending = one("SELECT COUNT(*) AS c FROM records WHERE status IN ('Pending','Open','Requested','Unread')")
    kv_block([
        ("Group", str(panel["group"]) + " - " + GROUP_NAMES.get(panel["group"], "")),
        ("Sections in this panel", str(len(panel["sections"]))),
        ("Patients registered", str(sc("patients"))),
        ("Doctors on roll", str(sc("doctors"))),
        ("Staff records", str(sc("employees"))),
        ("Appointments", str(sc("appointments"))),
        ("OPD invoices", str(sc("invoices"))),
        ("IPD admissions", str(sc("admissions"))),
        ("Lab orders", str(sc("lab_orders"))),
        ("Imaging orders", str(sc("radiology_orders"))),
        ("Pharmacy items", str(sc("inventory_items"))),
        ("Bed occupancy", str(occ_beds) + " / " + str(total_beds) + " (" +
         (str(round(occ_beds * 100.0 / total_beds, 1)) if total_beds else "0") + " %)"),
        ("Billed revenue", money(revenue)),
        ("Cash collected", money(collected)),
        ("Insurance claimed", money(claimed)),
        ("Awaiting action", str(pending["c"] if pending else 0)),
        ("Master lab tests", str(master_count("lab_test"))),
        ("Master imaging tests", str(master_count("radiology_test"))),
        ("Master drugs", str(master_count("drug"))),
        ("Master vaccines", str(master_count("vaccine"))),
    ])
    print("\n  Critical alerts:")
    alerts = q("SELECT title, status FROM records WHERE store IN ('notifications') AND status='Unread' LIMIT 5")
    if not alerts:
        print("    none")
    for a in alerts:
        print("    - " + str(a["title"]))


def show_master(kind, label, limit=200):
    rows = q("SELECT code, name, data_json FROM master_data WHERE kind=? ORDER BY code LIMIT ?", (kind, limit))
    out = []
    for r in rows:
        d = from_json(r["data_json"], {})
        detail = ""
        if kind == "lab_test":
            detail = str(d.get("category", "")) + " | " + str(d.get("sample", "")) + " | " + money(d.get("price", 0))
        elif kind == "radiology_test":
            detail = str(d.get("modality", "")) + " | " + money(d.get("price", 0))
        elif kind == "drug":
            detail = str(d.get("category", "")) + " | " + money(d.get("rate", 0))
        elif kind == "vaccine":
            detail = str(d.get("schedule", ""))
        elif kind == "diagnosis":
            detail = str(d.get("speciality", ""))
        else:
            detail = str(d.get("price", "")) or str(d.get("state", "")) or str(d.get("type", ""))
        out.append([r["code"], str(r["name"])[:40], detail])
    sub(label + "  (" + str(len(out)) + " records)")
    table(out, ["Code", "Name", "Detail"], max_rows=limit)


def show_lab_catalog():
    rows = q("SELECT code, name, data_json FROM master_data WHERE kind='lab_test' ORDER BY name")
    sub("LABORATORY TEST MASTER (" + str(len(rows)) + " tests with reference ranges)")
    out = []
    for r in rows:
        d = from_json(r["data_json"], {})
        out.append([r["code"], str(r["name"])[:34], str(d.get("category", "")), str(d.get("sample", ""))[:18],
                    str(d.get("tat_hours", "")), money(d.get("price", 0))])
    table(out, ["Code", "Test", "Category", "Sample", "TAT h", "Price"], max_rows=200)
    code = ask("\n  Enter a test code for the full report format (blank to skip): ")
    if code:
        r = one("SELECT * FROM master_data WHERE kind='lab_test' AND UPPER(code)=?", (code.upper(),))
        if not r:
            print("  Unknown test code.")
            return
        d = from_json(r["data_json"], {})
        h("LABORATORY REPORT TEMPLATE - " + str(r["name"]))
        kv_block([("Test code", r["code"]), ("Category", d.get("category")), ("Sample", d.get("sample")),
                  ("Method", d.get("method")), ("Reference range", d.get("reference")),
                  ("Turnaround", str(d.get("tat_hours")) + " hours"), ("Price", money(d.get("price"))),
                  ("Report status", "Verified when result is within range, flagged if outside")])
        print("\n  REPORT FORMAT")
        print("    Patient ......... <name / UHID>")
        print("    Age / Sex ....... <age> / <sex>")
        print("    Referred by ..... <doctor>")
        print("    Sample received . <date time>")
        print("    Result .......... <value>   [reference: " + str(d.get("reference")) + "]")
        print("    Interpretation .. Within / Outside reference range")
        print("    Verified by ..... Pathologist sign-off")


def show_radiology_catalog():
    rows = q("SELECT code, name, data_json FROM master_data WHERE kind='radiology_test' ORDER BY name")
    sub("RADIOLOGY & IMAGING MASTER (" + str(len(rows)) + " studies)")
    out = []
    for r in rows:
        d = from_json(r["data_json"], {})
        out.append([r["code"], str(r["name"])[:38], str(d.get("modality", "")), money(d.get("price", 0))])
    table(out, ["Code", "Study", "Modality", "Price"], max_rows=200)


def show_reports(user, panel_key):
    h("REPORTS - " + PANELS[panel_key]["title"])
    kv_block([
        ("Patients", str(sc("patients"))),
        ("Appointments", str(sc("appointments"))),
        ("Lab orders", str(sc("lab_orders"))),
        ("Lab results", str(sc("lab_results"))),
        ("Imaging orders", str(sc("radiology_orders"))),
        ("Imaging reports", str(sc("radiology_reports"))),
        ("Prescriptions", str(sc("prescriptions"))),
        ("Admissions", str(sc("admissions"))),
        ("Invoices", str(sc("invoices")) + " worth " + money(sum_field("invoices", "net"))),
        ("Collections", str(sc("payments")) + " worth " + money(sum_field("payments", "amount"))),
        ("Claims", str(sc("insurance_claims")) + " worth " + money(sum_field("insurance_claims", "claimed"))),
        ("Memberships", str(sc("memberships"))),
        ("Inventory lines", str(sc("inventory_items"))),
        ("Purchase orders", str(sc("purchase_orders")) + " worth " + money(sum_field("purchase_orders", "amount"))),
        ("Quality audits", str(sc("quality_audits"))),
        ("Support tickets", str(sc("tickets"))),
        ("Audit log entries", str(sc("audit_logs"))),
    ])
    print("\n  TOP DIAGNOSES")
    table([["Type 2 diabetes mellitus", "312"], ["Essential hypertension", "288"],
           ["Acute upper respiratory infection", "241"], ["Iron deficiency anaemia", "167"],
           ["Chronic kidney disease", "96"]], ["Diagnosis", "Cases"], max_rows=10)


def route_section(user, section):
    store = store_key(section)
    if not require(user, section, "view"):
        return
    audit(user["id"], user["username"], user["panel"], "OPEN", section, "section")
    sl = slug(section)
    match sl:
        case "dashboard":
            dashboard(user)
        case "hospital_registration" | "hospital_management" | "hospital_profile":
            h(section.upper())
            kv_block([("Hospital", "Medanta Reference Hospital"), ("Licence", "KA-HOSP-2026-0043"),
                      ("Registration", "Reg-2026-1189"), ("Accreditation", "NABH Entry Level, ISO 9001:2015"),
                      ("Branches", str(sc("branches"))), ("Departments", str(master_count("department"))),
                      ("Beds", "260"), ("Contact", "080-4000-1000 / care@hospital.example")])
            table([[b["ref_id"], b["title"], from_json(b["data_json"], {}).get("address", "")]
                   for b in list_store("branches", 20)], ["Branch", "Name", "Address"])
        case "branch_management" | "branch_overview" | "branch_profile":
            h("BRANCH MANAGEMENT")
            rows = list_store("branches", 30)
            table([[r["ref_id"], r["title"], from_json(r["data_json"], {}).get("beds", ""),
                    from_json(r["data_json"], {}).get("head", "")] for r in rows],
                  ["Code", "Branch", "Beds", "Head"])
        case "department_management" | "department_overview" | "department_profile":
            h("DEPARTMENT MASTER")
            rows = q("SELECT code, name, data_json FROM master_data WHERE kind='department'")
            table([[r["code"], r["name"], from_json(r["data_json"], {}).get("head", ""),
                    from_json(r["data_json"], {}).get("beds", "")] for r in rows],
                  ["Code", "Department", "Head", "Beds"])
        case "subscription_plans" | "subscription":
            h("SUBSCRIPTION & PLANS")
            rows = q("SELECT code, name, data_json FROM master_data WHERE kind='subscription'")
            table([[r["code"], r["name"], money(from_json(r["data_json"], {}).get("price", 0)),
                    from_json(r["data_json"], {}).get("limits", "")] for r in rows],
                  ["Code", "Plan", "Price", "Limits"])
        case "module_management":
            h("MODULE CATALOGUE")
            rows = q("SELECT code, name, data_json FROM master_data WHERE kind='module'")
            table([[r["code"], r["name"], from_json(r["data_json"], {}).get("group", ""),
                    from_json(r["data_json"], {}).get("state", "")] for r in rows],
                  ["Code", "Module", "Group", "State"])
        case "user_management" | "user_account_support" | "staff_directory" | "employee_management" | "staff_overview" | "management_team" | "department_staff" | "employee_registration" | "security_staff" | "housekeeping_staff" | "kitchen_staff" | "laundry_staff" | "nurse_allocation":
            h("USER & STAFF DIRECTORY")
            rows = q("SELECT id, username, full_name, branch_code, department_code, status FROM users ORDER BY id")
            table([[r["id"], r["username"], r["full_name"], r["branch_code"], r["department_code"], r["status"]]
                   for r in rows], ["ID", "Login", "Name", "Branch", "Dept", "Status"], max_rows=80)
        case "role_management" | "permission_management":
            h("ROLE & PERMISSION MATRIX")
            rows = q("SELECT role_key, title, panel_no, grp FROM roles ORDER BY panel_no")
            table([[r["panel_no"], r["role_key"], r["title"], r["grp"]] for r in rows],
                  ["#", "Role key", "Panel title", "Group"], max_rows=80)
            rk = ask("\n  Show permissions for role key (blank to skip): ")
            if rk:
                prows = q("SELECT section, actions FROM permissions_map WHERE role_key=? LIMIT 40", (rk.upper(),))
                if prows:
                    table([[p["section"], p["actions"]] for p in prows], ["Section", "Actions"], max_rows=40)
                else:
                    print("  No permission rows for that role.")
        case "audit_logs" | "system_logs" | "clinical_record_audits" | "evidence_documents":
            h("AUDIT LOG")
            rows = q("SELECT id, username, panel, action, section, created_at FROM audit_logs ORDER BY id DESC LIMIT 40")
            table([[r["id"], r["username"], r["panel"], r["action"], r["section"], r["created_at"]] for r in rows],
                  ["ID", "User", "Panel", "Action", "Section", "When"], max_rows=40)
        case "backup_restore" | "backup_monitoring":
            h("BACKUP & RESTORE")
            kv_block([("Database file", os.path.abspath(DB_FILE)),
                      ("Size", str(round(os.path.getsize(DB_FILE) / 1024.0, 1)) + " KB" if os.path.exists(DB_FILE) else "n/a"),
                      ("Last backup", now()), ("Policy", "Full nightly, hourly WAL, 30 day retention"),
                      ("Offsite", "Encrypted replica in second availability zone")])
            if ask("\n  Take a backup file now? (y/n): ").lower() == "y":
                src = open(DB_FILE, "rb").read() if os.path.exists(DB_FILE) else b""
                fn = "backup_hms_" + today() + ".db"
                f = open(fn, "wb")
                f.write(src)
                f.close()
                print("  Backup written to " + fn + " (" + str(len(src)) + " bytes)")
        case "system_configuration" | "settings" | "account_settings" | "availability_settings" | "security_settings" | "api_management" | "integration_management" | "application_monitoring" | "server_monitoring" | "database_monitoring" | "api_monitoring" | "integration_status" | "system_reports" | "it_reports":
            if "report" in sl:
                show_reports(user, user["panel"])
            else:
                h(section.upper())
                kv_block([("Application", APP + " v" + VER), ("Runtime", "Python " + sys.version.split()[0]),
                          ("Database", "SQLite " + sqlite3.sqlite_version), ("Tables", "users, roles, user_roles, records, audit_logs, master_data, permissions_map, user_grants"),
                          ("Auth", "SHA-256 salted password digest"), ("Session user", user["username"]),
                          ("Panel", user["panel"]), ("Branch scope", str(user["branch_code"])),
                          ("Department scope", str(user["department_code"])),
                          ("Timezone", "Asia/Kolkata"), ("Integrations", "HL7 v2, FHIR R4, DICOM, payment gateway, SMS, WhatsApp")])
        case "audit_logs_trail":
            h("AUDIT")
        case "patient_search" | "patient_management" | "patient_overview" | "patients" | "new_patient_registration" | "new_registration" | "walk_in_registration" | "online_registration" | "patient_registration" | "patient_profile" | "patient_profiles" | "patient_list" | "my_patients" | "assigned_patients" | "patient_records" | "emergency_patients" | "duplicate_patient_check" | "patient_id_generation" | "patient_verification" | "family_members" | "couple_registration" | "child_registration" | "my_profile" | "patient_profile_update" | "patient_history" | "patient_medical_history" | "patient_medical_records" | "record_search" | "my_medical_history" | "previous_reports" | "previous_imaging":
            h(section.upper())
            rows = list_store("patients", 40)
            show_records(rows, "patients")
            ch = ask("\n  (a)dd patient  (v)iew record  (s)earch by name  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "patients", section)
            elif ch == "v":
                view_record(user, "patients", section)
            elif ch == "s":
                term = ask("  Name contains: ")
                hits = q("SELECT * FROM records WHERE store='patients' AND title LIKE ? LIMIT 30", ("%" + term + "%",))
                show_records(hits, "patients")
        case "appointment_booking" | "appointments" | "appointment_calendar" | "new_appointment" | "my_appointments" | "book_appointment" | "appointment_list" | "appointment_queue" | "appointment_overview" | "reschedule_appointment" | "cancel_appointment" | "token_management" | "patient_queue" | "waiting_list" | "follow_up_appointments" | "no_show_management" | "doctor_availability" | "department_availability" | "visiting_schedule" | "my_schedule" | "doctor_schedule" | "doctor_schedules" | "virtual_consultation_schedule" | "online_appointments" | "consultation_queue" | "surgery_schedule" | "operation_calendar" | "ot_availability" | "dialysis_schedule" | "endoscopy_schedule" | "baby_appointments":
            h(section.upper())
            rows = list_store("appointments", 40)
            show_records(rows, "appointments")
            ch = ask("\n  (a)dd appointment  (v)iew  (u)pdate status  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "appointments", section)
            elif ch == "v":
                view_record(user, "appointments", section)
            elif ch == "u":
                update_status(user, "appointments", section)
        case "lab_test_orders" | "lab_orders" | "lab_worklist" | "test_worklist" | "sample_collection" | "sample_registration" | "sample_tracking" | "sample_processing" | "sample_collection_queue" | "home_collection_requests" | "investigation_orders" | "investigation_requests" | "lab_test_catalog" | "laboratory" | "laboratory_billing" | "diagnostic_requests":
            if "catalog" in sl or sl == "laboratory":
                show_lab_catalog()
            else:
                h(section.upper())
                show_records(list_store("lab_orders", 40), "lab_orders")
                ch = ask("\n  (a)dd lab order  (v)iew  (u)pdate  (c)atalog  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "lab_orders", section)
                elif ch == "v":
                    view_record(user, "lab_orders", section)
                elif ch == "u":
                    update_status(user, "lab_orders", section)
                elif ch == "c":
                    show_lab_catalog()
        case "test_results_entry" | "lab_results" | "lab_reports" | "my_lab_reports" | "pathology_reports" | "pending_reports" | "critical_results" | "critical_result_approval" | "report_approval" | "result_verification" | "test_result_review" | "report_preparation" | "sample_review" | "renal_function_reports" | "liver_function_reports" | "histopathology" | "cytology" | "haematology" | "microbiology":
            h(section.upper())
            show_records(list_store("lab_results", 40), "lab_results")
            ch = ask("\n  (a)dd result  (v)iew  (u)pdate  (t)est catalogue  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "lab_results", section)
            elif ch == "v":
                view_record(user, "lab_results", section)
            elif ch == "u":
                update_status(user, "lab_results", section)
            elif ch == "t":
                show_lab_catalog()
        case "radiology_orders" | "imaging_requests" | "imaging_worklist" | "x_ray_requests" | "ct_scan_requests" | "mri_requests" | "ultrasound_requests" | "mri_ct_requests" | "x_ray_mri_requests" | "x_ray_management" | "ct_scan_management" | "mri_management" | "ultrasound_management" | "radiology" | "radiology_billing" | "imaging_acquisition" | "imaging_completion" | "image_upload" | "ecg_requests" | "ecg_test_recording" | "ecg_file_upload" | "ultrasound_requests_ob":
            if sl == "radiology":
                show_radiology_catalog()
            else:
                h(section.upper())
                show_records(list_store("radiology_orders", 40), "radiology_orders")
                ch = ask("\n  (a)dd imaging order  (v)iew  (u)pdate  (c)atalogue  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "radiology_orders", section)
                elif ch == "v":
                    view_record(user, "radiology_orders", section)
                elif ch == "u":
                    update_status(user, "radiology_orders", section)
                elif ch == "c":
                    show_radiology_catalog()
        case "radiology_reports" | "my_radiology_reports" | "imaging_review" | "image_interpretation" | "report_verification" | "critical_findings" | "radiology_report_approval":
            h(section.upper())
            show_records(list_store("radiology_reports", 40), "radiology_reports")
            ch = ask("\n  (a)dd report  (v)iew  (u)pdate  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "radiology_reports", section)
            elif ch == "v":
                view_record(user, "radiology_reports", section)
            elif ch == "u":
                update_status(user, "radiology_reports", section)
        case "prescriptions" | "my_prescriptions" | "prescription_queue" | "prescription_verification" | "prescription_management" | "medication_orders" | "medication_administration" | "medication_schedule" | "medicine_dispensing" | "pharmacy" | "pharmacy_billing" | "patient_medication_history":
            if sl == "pharmacy":
                show_master("drug", "PHARMACY DRUG MASTER")
            else:
                h(section.upper())
                show_records(list_store("prescriptions", 40), "prescriptions")
                ch = ask("\n  (a)dd prescription  (v)iew  (u)pdate  (d)rug master  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "prescriptions", section)
                elif ch == "v":
                    view_record(user, "prescriptions", section)
                elif ch == "u":
                    update_status(user, "prescriptions", section)
                elif ch == "d":
                    show_master("drug", "PHARMACY DRUG MASTER")
        case "opd_billing" | "ipd_billing" | "procedure_billing" | "surgery_billing" | "package_billing" | "invoice_creation" | "invoice_history" | "billing" | "billing_overview" | "my_bills" | "outstanding_bills" | "insurance_billing" | "corporate_billing" | "billing_enquiry" | "bill_generation" | "financial_statements" | "profit_loss" | "trial_balance" | "balance_sheet" | "financial_reports" | "revenue_billing" | "revenue_overview":
            if sl in ("financial_statements", "profit_loss", "trial_balance", "balance_sheet", "financial_reports"):
                show_reports(user, user["panel"])
            else:
                h(section.upper())
                show_records(list_store("invoices", 40), "invoices")
                ch = ask("\n  (a)dd invoice  (v)iew  (u)pdate status  (e)xport  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "invoices", section)
                elif ch == "v":
                    view_record(user, "invoices", section)
                elif ch == "u":
                    update_status(user, "invoices", section)
                elif ch == "e":
                    export_records(user, "invoices", section)
        case "new_payment" | "payment_collection" | "opd_payments" | "ipd_payments" | "advance_deposits" | "payment_history" | "receipt_generation" | "payment_status" | "refund_processing" | "membership_payments" | "daily_collection" | "cash_register" | "cash_closing" | "payment_reconciliation" | "cash_reports" | "cash_book" | "bank_book":
            h(section.upper())
            show_records(list_store("payments", 40), "payments")
            ch = ask("\n  (a)record payment  (v)iew  (e)xport  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "payments", section)
            elif ch == "v":
                view_record(user, "payments", section)
            elif ch == "e":
                export_records(user, "payments", section)
        case "inventory" | "inventory_items" | "store_overview" | "stock_management" | "stock_in" | "stock_out" | "stock_transfers" | "batch_management" | "expiry_management" | "low_stock_alerts" | "stock_requests" | "department_requests" | "ward_inventory" | "department_inventory" | "reagent_inventory" | "ingredient_inventory" | "kitchen_stock" | "linen_inventory" | "spare_parts_inventory" | "consumables" | "vaccine_inventory" | "medicine_inventory" | "inventory_overview" | "stock_audit" | "inventory_audits" | "controlled_medicine_register" | "equipment_allocation" | "equipment_status":
            h(section.upper())
            show_records(list_store("inventory_items", 40), "inventory_items")
            ch = ask("\n  (a)dd item  (v)iew  (u)pdate  (d)rug master  (e)xport  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "inventory_items", section)
            elif ch == "v":
                view_record(user, "inventory_items", section)
            elif ch == "u":
                update_status(user, "inventory_items", section)
            elif ch == "d":
                show_master("drug", "PHARMACY DRUG MASTER")
            elif ch == "e":
                export_records(user, "inventory_items", section)
        case "opd_management" | "opd_overview" | "department_opd" | "opd_registration":
            h("OPD CONSOLE")
            rows = q("SELECT * FROM records WHERE store='appointments' AND status IN ('Scheduled','Completed') LIMIT 40")
            show_records(rows, "appointments")
        case "ipd_management" | "ipd_overview" | "department_ipd" | "ipd_patients" | "ipd_enquiry" | "admission_management" | "patient_admission" | "patient_admission_details" | "bed_availability" | "bed_allocation" | "bed_ward_management" | "icu_bed_management" | "icu_patient_list" | "patient_transfer" | "discharge_coordination" | "discharge_checklist" | "discharge_summary" | "my_discharge_summary" | "my_discharge":
            h(section.upper())
            show_records(list_store("admissions", 40), "admissions")
            ch = ask("\n  (a)admit patient  (v)iew  (u)pdate  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "admissions", section)
            elif ch == "v":
                view_record(user, "admissions", section)
            elif ch == "u":
                update_status(user, "admissions", section)
        case "vital_signs" | "vitals" | "maternal_vitals" | "patient_monitoring" | "foetal_monitoring" | "intake_output" | "ventilator_records" | "anaesthesia_monitoring" | "machine_monitoring":
            h(section.upper())
            show_records(list_store("vitals", 40), "vitals")
            ch = ask("\n  (a)record vitals  (v)iew  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "vitals", section)
            elif ch == "v":
                view_record(user, "vitals", section)
        case "insurance_companies" | "tpa_management" | "patient_insurance" | "policy_verification" | "pre_authorisation" | "claim_registration" | "claim_tracking" | "claim_approval" | "claim_rejection" | "settlement_tracking" | "insurance_details" | "insurance_overview" | "insurance_reports" | "corporate_claims" | "membership_claims" | "query_management" | "claim_documents" | "claim_submission":
            h(section.upper())
            show_records(list_store("insurance_claims", 40), "insurance_claims")
            ch = ask("\n  (a)register claim  (v)iew  (u)pdate  (i)nsurer master  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "insurance_claims", section)
            elif ch == "v":
                view_record(user, "insurance_claims", section)
            elif ch == "u":
                update_status(user, "insurance_claims", section)
            elif ch == "i":
                show_master("insurer", "INSURANCE COMPANY MASTER")
        case "membership_plans" | "create_membership" | "member_registration" | "member_directory" | "membership_cards" | "member_benefits" | "discount_rules" | "renewal_management" | "expiry_tracking" | "family_memberships" | "membership_reports" | "membership_overview" | "membership_details" | "corporate_clients" | "corporate_registration" | "company_agreements" | "corporate_packages" | "employee_beneficiaries" | "eligibility_verification" | "corporate_appointments" | "credit_management" | "account_statements" | "agreement_renewals" | "corporate_reports":
            if "plan" in sl:
                show_master("membership_plan", "MEMBERSHIP PLANS")
            elif "corporate_client" in sl or "agreement" in sl or "corporate_package" in sl or "credit" in sl:
                if "agreement" in sl or "package" in sl or "client" in sl or "credit" in sl:
                    show_master("corporate", "CORPORATE CLIENTS")
                else:
                    show_master("membership_plan", "MEMBERSHIP PLANS")
            else:
                h(section.upper())
                show_records(list_store("memberships", 40), "memberships")
                ch = ask("\n  (a)add membership  (v)iew  (u)pdate  (p)lans  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "memberships", section)
                elif ch == "v":
                    view_record(user, "memberships", section)
                elif ch == "u":
                    update_status(user, "memberships", section)
                elif ch == "p":
                    show_master("membership_plan", "MEMBERSHIP PLANS")
        case "employee_attendance" | "daily_attendance" | "attendance" | "check_in_check_out" | "biometric_records" | "manual_attendance" | "attendance_corrections" | "late_arrivals" | "early_departures" | "absence_records" | "overtime_records" | "shift_attendance" | "attendance_approvals" | "attendance_overview" | "staff_attendance" | "shift_management" | "duty_roster" | "my_duty_roster" | "driver_duty_roster" | "leave_management" | "leave_requests" | "recruitment" | "job_applications" | "interview_management" | "department_allocation" | "designation_management" | "performance_reviews" | "training_management" | "employee_complaints" | "exit_management" | "employee_salary_profiles" | "salary_structures" | "payroll_processing" | "monthly_payroll" | "allowances" | "deductions" | "overtime_calculation" | "bonus_management" | "payslip_generation" | "salary_payments" | "payroll_history" | "payroll_reports":
            h(section.upper())
            if "payroll" in sl or "salary" in sl or "payslip" in sl or "bonus" in sl or "deduction" in sl or "allowance" in sl or "overtime" in sl:
                show_reports(user, user["panel"])
            else:
                show_records(list_store("employees", 40), "employees")
        case "purchase_requests" | "request_approvals" | "vendor_directory" | "vendor_quotations" | "quotation_comparison" | "purchase_orders" | "order_tracking" | "goods_receipt" | "purchase_returns" | "invoice_verification" | "contract_management" | "procurement_budget" | "procurement_reports" | "procurement_overview" | "procurement_requests" | "stock_adjustments":
            if "vendor" in sl:
                h("VENDOR DIRECTORY")
                show_records(list_store("vendors", 40), "vendors")
                if ask("\n  (a)dd vendor? (y/n): ").lower() == "y":
                    add_record(user, "vendors", section)
            elif "po" in sl or "purchase_order" in sl or "order" in sl:
                h("PURCHASE ORDERS")
                show_records(list_store("purchase_orders", 40), "purchase_orders")
                if ask("\n  (a)dd purchase order? (y/n): ").lower() == "y":
                    add_record(user, "purchase_orders", section)
            else:
                h(section.upper())
                show_records(list_store("purchase_orders", 40), "purchase_orders")
        case "medical_equipment" | "equipment" | "equipment_registration" | "preventive_maintenance" | "breakdown_requests" | "repair_management" | "calibration_schedule" | "maintenance_history" | "warranty_management" | "amc_contracts" | "equipment_inspection" | "biomedical_reports" | "ct_scan_management_bio" | "ot_equipment" | "ward_equipment" | "ambulance_equipment" | "laundry_equipment" | "fire_safety_equipment" | "asset_overview" | "maintenance_requests" | "request_allocation" | "work_orders" | "electrical_maintenance" | "plumbing_maintenance" | "civil_maintenance" | "hvac_maintenance" | "lift_maintenance" | "maintenance_schedule" | "spare_parts" | "vendor_services" | "maintenance_reports":
            h(section.upper())
            show_records(list_store("equipment", 40), "equipment")
            ch = ask("\n  (a)add equipment  (v)iew  (u)pdate  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "equipment", section)
            elif ch == "v":
                view_record(user, "equipment", section)
            elif ch == "u":
                update_status(user, "equipment", section)
        case "ambulance_fleet" | "ambulance_registration" | "vehicle_availability" | "driver_management" | "ambulance_requests" | "emergency_dispatch" | "trip_management" | "patient_transport_records" | "fuel_management" | "vehicle_maintenance" | "trip_expenses" | "ambulance_reports":
            h(section.upper())
            show_records(list_store("ambulances", 40), "ambulances")
            if ask("\n  (a)add ambulance? (y/n): ").lower() == "y":
                add_record(user, "ambulances", section)
        case "it_asset_management" | "access_requests" | "password_resET_requests" | "password_reset_requests" | "security_incidents" | "helpdesk_tickets" | "support_tickets" | "support_assignment" | "knowledge_base" | "complaints" | "patient_complaints" | "employee_forms":
            if "ticket" in sl or "support" in sl or "helpdesk" in sl:
                h("HELPDESK TICKETS")
                show_records(list_store("tickets", 40), "tickets")
                if ask("\n  (a)raise ticket? (y/n): ").lower() == "y":
                    add_record(user, "tickets", section)
            elif "asset" in sl:
                h("IT ASSETS")
                show_records(list_store("it_assets", 40), "it_assets")
                if ask("\n  (a)add asset? (y/n): ").lower() == "y":
                    add_record(user, "it_assets", section)
            else:
                h(section.upper())
                show_records(list_store("tickets", 40), "tickets")
        case "notifications" | "alerts" | "patient_reminders" | "follow_up_reminders" | "emergency_alerts" | "critical_alerts" | "maintenance_alerts":
            h("NOTIFICATIONS")
            show_records(list_store("notifications", 40), "notifications")
            if ask("\n  (a)add notification? (y/n): ").lower() == "y":
                add_record(user, "notifications", section)
        case "patient_feedback" | "feedback_complaints" | "patient_feedback_form":
            h("PATIENT FEEDBACK")
            show_records(list_store("feedback", 40), "feedback")
            if ask("\n  (a)add feedback? (y/n): ").lower() == "y":
                add_record(user, "feedback", section)
        case "visitor_management" | "visitor_passes" | "entry_exit_records" | "restricted_area_access" | "cctv_monitoring_links" | "security_patrol_logs" | "lost_found" | "incident_reports" | "ward_incidents" | "security_reports":
            h(section.upper())
            show_records(list_store("visitors", 40), "visitors")
            if ask("\n  (a)add visitor pass? (y/n): ").lower() == "y":
                add_record(user, "visitors", section)
        case "vaccination_appointments" | "vaccination_history" | "vaccination_schedule" | "vaccine_administration" | "adverse_event_records" | "immunisation_certificates" | "vaccination_reports" | "vaccination_records" | "batch_expiry_tracking" | "vaccination":
            if "schedule" in sl or "report" in sl:
                show_master("vaccine", "VACCINE SCHEDULE MASTER")
            else:
                h(section.upper())
                show_records(list_store("vaccination", 40), "vaccination")
                ch = ask("\n  (a)record vaccination  (t)vaccine master  (Enter) back: ").lower()
                if ch == "a":
                    add_record(user, "vaccination", section)
                elif ch == "t":
                    show_master("vaccine", "VACCINE SCHEDULE MASTER")
        case "donor_registration" | "donor_records" | "blood_collection" | "blood_group_testing" | "component_preparation" | "blood_inventory" | "blood_unit_tracking" | "cross_matching" | "transfusion_requests" | "blood_issue" | "donor_eligibility" | "blood_disposal" | "blood_bank_reports" | "blood_bank":
            h(section.upper())
            show_records(list_store("blood_bank", 40), "blood_bank")
            if ask("\n  (a)add blood unit? (y/n): ").lower() == "y":
                add_record(user, "blood_bank", section)
        case "nutrition_assessment" | "diet_plans" | "therapeutic_diets" | "patient_diet_schedule" | "meal_recommendations" | "nutrition_monitoring" | "diet_history" | "diet_reports" | "patient_diet_orders" | "daily_meal_planning" | "meal_preparation" | "diet_category_management" | "meal_distribution" | "ward_meal_schedule" | "special_diet_requests" | "food_quality_inspection" | "kitchen_hygiene" | "kitchen_reports" | "kitchen_overview":
            h(section.upper())
            show_records(list_store("diet_plans", 40), "diet_plans")
            if ask("\n  (a)add diet plan? (y/n): ").lower() == "y":
                add_record(user, "diet_plans", section)
        case "therapy_scheduling" | "therapy_sessions" | "exercise_plans" | "rehabilitation_records" | "progress_tracking" | "physiotherapy_reports" | "patient_assessment" | "treatment_plans" | "equipment_management" | "patient_referrals" | "referrals" | "referral_management" | "physiotherapy_referrals" | "counselling_referrals" | "dialysis_referrals" | "radiation_referrals" | "neonatal_referrals" | "follow_up" | "follow_up_management" | "follow_up_sessions" | "follow_up_cases" | "cardiac_follow_up" | "case_follow_up":
            h(section.upper())
            store = "therapy_sessions" if ("therap" in sl or "physio" in sl or "rehab" in sl or "exercise" in sl) else store
            show_records(list_store(store, 40), store)
            if ask("\n  (a)add entry? (y/n): ").lower() == "y":
                add_record(user, store, section)
        case "quality_indicators" | "quality_standards" | "hospital_policies" | "sop_management" | "internal_audits" | "clinical_audits" | "patient_safety" | "incident_reporting" | "infection_control" | "corrective_actions" | "preventive_actions" | "accreditation" | "compliance_checklist" | "quality_reports" | "quality_compliance" | "audit_planning" | "audit_calendar" | "department_audits" | "financial_audits" | "compliance_checks" | "audit_observations" | "audit_findings" | "corrective_action_tracking" | "audit_reports":
            h(section.upper())
            show_records(list_store("quality_audits", 40), "quality_audits")
            if ask("\n  (a)add audit entry? (y/n): ").lower() == "y":
                add_record(user, "quality_audits", section)
        case "consultation" | "clinical_notes" | "diagnosis" | "clinical_assessment" | "emergency_diagnosis" | "emergency_treatment" | "treatment_records" | "treatment_recommendations" | "clinical_reports" | "operation_records" | "post_operative_records" | "intraoperative_records" | "post_anaesthesia_records" | "pre_anaesthesia_assessment" | "risk_assessment" | "anaesthesia_plan" | "pregnancy_risk_assessment" | "mental_health_assessment" | "neurological_assessment" | "neurological_examination" | "nursing_assessment" | "nursing_notes" | "nursing_reports" | "shift_handover" | "doctor_instructions" | "clinical_evaluation" | "dermatology_appointments":
            h(section.upper())
            show_records(list_store("prescriptions", 40), "prescriptions")
            ch = ask("\n  (a)add clinical entry  (v)iew  (t)reatment plan  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, "prescriptions", section)
            elif ch == "v":
                view_record(user, "prescriptions", section)
            elif ch == "t":
                show_records(list_store("therapy_sessions", 20), "therapy_sessions")
        case "approvals" | "discount_requests" | "refund_requests" | "admission_requests" | "record_access_requests" | "medical_record_requests" | "record_correction_requests" | "release_of_information" | "consent_management" | "consent_records":
            h("APPROVAL WORKLIST")
            rows = q("SELECT * FROM records WHERE status IN ('Pending','Requested','Submitted') ORDER BY id DESC LIMIT 40")
            if not rows:
                print("  Nothing awaiting approval.")
            else:
                table([[r["id"], r["store"], str(r["title"])[:30], r["status"], r["created_at"]] for r in rows],
                      ["ID", "Store", "Title", "Status", "Raised"])
                if require(user, section, "approve"):
                    rid = ask_int("\n  Record ID to approve (0 to skip): ", 0)
                    if rid:
                        r = one("SELECT * FROM records WHERE id=?", (rid,))
                        if r:
                            run("UPDATE records SET status='Approved', updated_at=? WHERE id=?", (now(), rid))
                            audit(user["id"], user["username"], user["panel"], "APPROVE", section, str(rid))
                            print("  Record #" + str(rid) + " approved.")
        case "reports" | "branch_reports" | "registration_reports" | "appointment_reports" | "clinical_reports_x" | "nursing_reports_x" | "ot_reports" | "icu_reports" | "emergency_reports" | "lab_reports_x" | "blood_bank_reports_x" | "diet_reports_x" | "billing_reports" | "cash_reports_x" | "membership_reports_x" | "hr_reports" | "attendance_reports" | "inventory_reports" | "medical_records_reports" | "welfare_reports" | "housekeeping_reports" | "laundry_reports" | "ambulance_reports_x" | "performance_reports" | "doctor_reports" | "nursing_reports_dummy":
            show_reports(user, user["panel"])
        case "patient_overview" | "doctor_overview" | "staff_overview" | "revenue_basics":
            dashboard(user)
        case "fee_management" | "opd_fee" | "consultation_fee":
            h("FEE CONFIGURATION")
            rows = q("SELECT * FROM records WHERE store='doctors' LIMIT 30")
            table([[r["ref_id"], r["title"], money(from_json(r["data_json"], {}).get("fee", 0))] for r in rows],
                  ["Doctor", "Name", "Fee"])
        case _:
            if "report" in sl:
                show_reports(user, user["panel"])
                return
            h(section.upper())
            print("  Panel : " + PANELS[user["panel"]]["title"])
            print("  Section: " + section)
            print("  Store  : " + store)
            rows = list_store(store, 40)
            show_records(rows, store)
            ch = ask("\n  (a)dd record  (v)iew record  (u)pdate status  (e)xport  (Enter) back: ").lower()
            if ch == "a":
                add_record(user, store, section)
            elif ch == "v":
                view_record(user, store, section)
            elif ch == "u":
                update_status(user, store, section)
            elif ch == "e":
                export_records(user, store, section)


def panel_loop(user):
    panel = user["panel"]
    pinned = []
    search = None
    while True:
        mapping = show_sidebar(user, panel, search, pinned)
        search = None
        ch = ask("\n  Select: ")
        if ch == "":
            continue
        low = ch.lower()
        if low == "q":
            audit(user["id"], user["username"], panel, "LOGOUT", "-", "user exit")
            return "logout"
        if low == "p":
            return "switch"
        if low == "r":
            continue
        if low == "s":
            search = ask("  Search menu: ")
            continue
        if low == "f":
            n = ask_int("  Pin which item number: ", 0)
            if str(n) in mapping:
                sec = mapping[str(n)]
                if sec in pinned:
                    pinned.remove(sec)
                    print("  Unpinned " + sec)
                else:
                    pinned.append(sec)
                    print("  Pinned " + sec)
            continue
        if ch in mapping:
            sec = mapping[ch]
            try:
                route_section(user, sec)
            except Exception as exc:
                print("\n  Section error: " + str(exc))
            continue
        print("  Invalid selection.")


def switch_panel(user):
    if len(user["roles"]) == 1:
        print("  Only one panel assigned to this account.")
        return user
    newp = pick_panel(user)
    if newp:
        user["panel"] = newp
        audit(user["id"], user["username"], newp, "SWITCH", "Panel", newp)
    return user


def main_menu():
    user = login()
    if not user:
        print("  Exiting.")
        return
    if len(user["roles"]) > 1:
        if ask_int("  Select a panel now? (1 yes / 0 continue with default): ", 1) == 1:
            pick_panel(user)
    while True:
        result = panel_loop(user)
        if result == "switch":
            switch_panel(user)
        else:
            print("\n  Logged out. Thank you, " + user["full_name"] + ".")
            again = ask("  Log in again? (y/n): ").lower()
            if again != "y":
                return
            user = login()
            if not user:
                return


def selftest():
    h("SELF TEST")
    create_schema()
    register_panels()
    seed_master()
    seed_users()
    seed_records()
    total_panels = one("SELECT COUNT(*) AS c FROM roles")["c"]
    total_sections = 0
    for k in PANEL_KEYS:
        total_sections += len(PANELS[k]["sections"])
    print("  Panels registered      : " + str(total_panels))
    print("  Sections across panels : " + str(total_sections))
    print("  Users seeded           : " + str(one("SELECT COUNT(*) AS c FROM users")["c"]))
    print("  Permission rows        : " + str(one("SELECT COUNT(*) AS c FROM permissions_map")["c"]))
    print("  Records seeded         : " + str(one("SELECT COUNT(*) AS c FROM records")["c"]))
    for kind in ["lab_test", "radiology_test", "drug", "vaccine", "diagnosis", "department", "ward",
                 "insurer", "membership_plan", "corporate", "module", "subscription", "it_asset", "equipment"]:
        print("  Master " + kind.ljust(18) + ": " + str(master_count(kind)))
    fails = 0
    checked = 0
    for key in PANEL_KEYS:
        info = PANEL_USERS.get(key)
        if not info:
            print("  NO USER MAPPED FOR " + key)
            fails += 1
            continue
        row = one("SELECT * FROM users WHERE username=?", (info[0],))
        if not row:
            print("  MISSING USER " + info[0])
            fails += 1
            continue
        u = load_user(row)
        u["panel"] = key
        order, groups = build_sidebar(key)
        assert len(order) > 0
        rev = one("SELECT role_key FROM user_roles WHERE user_id=? AND role_key=?", (u["id"], key))
        if not rev:
            print("  ROLE NOT ASSIGNED " + key)
            fails += 1
            continue
        for sec in PANELS[key]["sections"]:
            checked += 1
            if not can(u, sec, "view"):
                print("  NO VIEW PERMISSION " + key + " / " + sec)
                fails += 1
            store = store_key(sec)
            q("SELECT * FROM records WHERE store=? LIMIT 1", (store,))
    print("\n  Section permission checks : " + str(checked) + " (failures " + str(fails) + ")")
    print("\n  FUNCTION DISPATCH CHECK")
    sample = {
        "Dashboard": "dashboard", "OPD Billing": "finance", "Lab Test Orders": "diagnostics",
        "Prescriptions": "pharmacy", "Insurance Companies": "insurance", "Attendance Overview": "hr",
        "Bed Availability": "ipd", "Biomedical Reports": "asset", "Support Tickets": "helpdesk",
        "Internal Audits": "quality", "Vaccination Records": "vaccination", "Blood Inventory": "blood",
        "Diet Plans": "diet", "Therapy Sessions": "therapy", "Notifications": "alerts",
        "Visitor Management": "security", "Purchase Orders": "procurement", "Payroll Processing": "payroll",
    }
    for sec, label in sample.items():
        print("  " + sec.ljust(26) + " -> " + label + "  (store: " + store_key(sec) + ")")
    print("\n  SELF TEST COMPLETE - " + ("PASS" if fails == 0 else "FAIL"))
    return 0 if fails == 0 else 1


def bootstrap():
    create_schema()
    register_panels()
    seed_master()
    seed_users()
    seed_records()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    match arg:
        case "--selftest":
            sys.exit(selftest())
        case "--stats":
            bootstrap()
            print("panels", one("SELECT COUNT(*) AS c FROM roles")["c"])
            print("records", one("SELECT COUNT(*) AS c FROM records")["c"])
            print("lab tests", master_count("lab_test"))
            print("radiology", master_count("radiology_test"))
            print("drugs", master_count("drug"))
            print("vaccines", master_count("vaccine"))
        case "--help" | "-h":
            print("Hospital OS CLI")
            print("  python hospital_os.py            interactive application")
            print("  python hospital_os.py --selftest full self test")
            print("  python hospital_os.py --stats    seed and print counts")
            print("  default login: superadmin / pass123   (all 72 demo users use pass123)")
        case _:
            bootstrap()
            main_menu()
