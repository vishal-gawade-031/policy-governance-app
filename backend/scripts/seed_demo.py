"""
Database Seeding Script
Populates demo data from existing CSVs and synthetic records.
IDEMPOTENT: Safe to run multiple times without duplicating records.
"""
import os
import sys
import csv
import datetime
import logging

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from backend.app.database.session import engine, SessionLocal, Base
from backend.app.models.models import (
    User, Society, Member, CropActivity, Loan, MembershipApplication,
    MemberDocument, LegalDocument, LegalChunk, Policy, ComplianceRequirement,
    ComplianceCheck, ComplianceIssue, Meeting, MeetingDocument, Resolution,
    AuditRecord, AuditIssue, Complaint, Notification, Role
)
from backend.app.auth.security import get_password_hash
from backend.app.rag.pipeline import DocumentIngestionPipeline
from backend.app.rag.vector_store import HybridVectorStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

DEMO_PASSWORD_HASH = get_password_hash("Demo@123")

def seed_users_and_societies(db):
    logger.info("Seeding Societies...")
    # 1. Societies
    if os.path.exists("societies.csv"):
        with open("societies.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                soc_id = row["society_id"]
                existing = db.query(Society).filter(Society.society_id == soc_id).first()
                if not existing:
                    soc = Society(
                        society_id=soc_id,
                        name=row["name"],
                        society_type=row["society_type"],
                        district=row["district"],
                        taluk=row["taluk"],
                        registration_no=row["registration_no"],
                        registered_on=row.get("registered_on", "2012-06-15"),
                        status=row.get("status", "Active"),
                        bye_law_version=row.get("bye_law_version", "3.1")
                    )
                    db.add(soc)
        db.commit()

    logger.info("Seeding Core Demo Accounts...")
    # 2. Main demo users
    demo_accounts = [
        {"email": "farmer@example.com", "full_name": "Anil Hegde (Farmer)", "role": Role.FARMER, "society_id": "SOC001"},
        {"email": "staff@example.com", "full_name": "Asha Hegde (Secretary)", "role": Role.STAFF, "society_id": "SOC001"},
        {"email": "admin@example.com", "full_name": "State Cooperative Registrar (Admin)", "role": Role.ADMIN, "society_id": "SOC001"},
        {"email": "compliance@example.com", "full_name": "Suresh Urs (Compliance Officer)", "role": Role.COMPLIANCE_OFFICER, "society_id": "SOC001"},
        {"email": "admin2@example.com", "full_name": "Audit Directorate Officer (Admin)", "role": Role.ADMIN, "society_id": "SOC002"}
    ]

    for acc in demo_accounts:
        existing = db.query(User).filter(User.email == acc["email"]).first()
        if not existing:
            u = User(
                email=acc["email"],
                hashed_password=DEMO_PASSWORD_HASH,
                full_name=acc["full_name"],
                role=acc["role"],
                society_id=acc["society_id"],
                is_active=True
            )
            db.add(u)
    db.commit()

    # 3. Staff from staff.csv
    if os.path.exists("staff.csv"):
        with open("staff.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                email = row["email"].replace(".invalid", "@example.com")
                existing = db.query(User).filter(User.email == email).first()
                if not existing:
                    u = User(
                        email=email,
                        hashed_password=DEMO_PASSWORD_HASH,
                        full_name=f"{row['name']} ({row['role']})",
                        role=Role.STAFF if "Officer" not in row["role"] else Role.COMPLIANCE_OFFICER,
                        society_id=row["society_id"],
                        is_active=True
                    )
                    db.add(u)
        db.commit()

def seed_farmers_and_records(db):
    logger.info("Seeding Farmers & Members...")
    farmer_user = db.query(User).filter(User.email == "farmer@example.com").first()

    if os.path.exists("farmers.csv"):
        with open("farmers.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader):
                m_id = row["farmer_id"]
                existing = db.query(Member).filter(Member.member_id == m_id).first()
                if not existing:
                    # Link first farmer to the farmer@example.com user account
                    u_id = farmer_user.id if idx == 0 and farmer_user else None
                    m = Member(
                        member_id=m_id,
                        society_id=row["society_id"],
                        user_id=u_id,
                        name=row["name"],
                        village=row["village"],
                        phone_masked=row["phone_masked"],
                        land_acres=float(row.get("land_acres", 2.5)),
                        primary_crop=row.get("primary_crop", "Paddy"),
                        member_since=row.get("member_since", "2020-01-01"),
                        membership_status=row.get("membership_status", "Active"),
                        preferred_language=row.get("preferred_language", "Kannada")
                    )
                    db.add(m)
        db.commit()

    # Crop activity
    logger.info("Seeding Crop Activity...")
    if os.path.exists("crop_activity.csv"):
        with open("crop_activity.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                act_id = row["activity_id"]
                existing = db.query(CropActivity).filter(CropActivity.activity_id == act_id).first()
                if not existing:
                    ca = CropActivity(
                        activity_id=act_id,
                        farmer_id=row["farmer_id"],
                        season=row["season"],
                        crop=row["crop"],
                        area_acres=float(row.get("area_acres", 1.0)),
                        input_support_requested=row.get("input_support_requested", "Fertilizer"),
                        request_date=row.get("request_date", "2026-02-01"),
                        status=row.get("status", "Approved")
                    )
                    db.add(ca)
        db.commit()

    # Loans
    logger.info("Seeding Loans...")
    if os.path.exists("loans.csv"):
        with open("loans.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                ln_id = row["loan_id"]
                existing = db.query(Loan).filter(Loan.loan_id == ln_id).first()
                if not existing:
                    ln = Loan(
                        loan_id=ln_id,
                        farmer_id=row["farmer_id"],
                        society_id=row["society_id"],
                        loan_type=row["loan_type"],
                        principal_inr=float(row.get("principal_inr", 50000)),
                        sanction_date=row.get("sanction_date", "2026-01-15"),
                        due_date=row.get("due_date", "2026-12-15"),
                        status=row.get("status", "Sanctioned"),
                        decision_reason=row.get("decision_reason", "Statutory credit eligibility satisfied")
                    )
                    db.add(ln)
        db.commit()

def seed_membership_applications(db):
    logger.info("Seeding Membership Applications...")
    sample_apps = [
        {"no": "APP-2026-0001", "soc": "SOC001", "name": "Basavaraju K", "phone": "9845100011", "village": "Srirangapatna", "land": 4.5, "crop": "Sugarcane", "status": "PENDING"},
        {"no": "APP-2026-0002", "soc": "SOC001", "name": "Mahadevamma", "phone": "9845100012", "village": "Belagola", "land": 2.2, "crop": "Paddy", "status": "APPROVED"},
        {"no": "APP-2026-0003", "soc": "SOC001", "name": "Chandrashekhar", "phone": "9845100013", "village": "K.R. Sagara", "land": 6.1, "crop": "Ragi", "status": "NEEDS_DOCUMENTS"},
        {"no": "APP-2026-0004", "soc": "SOC002", "name": "Gopala Gowda", "phone": "9845100014", "village": "Thirthahalli", "land": 8.0, "crop": "Arecanut", "status": "PENDING"},
        {"no": "APP-2026-0005", "soc": "SOC002", "name": "Sharadamma", "phone": "9845100015", "village": "Koppa", "land": 3.4, "crop": "Coffee", "status": "APPROVED"},
        {"no": "APP-2026-0006", "soc": "SOC002", "name": "Venkatesh Murthy", "phone": "9845100016", "village": "Agumbe", "land": 1.5, "crop": "Paddy", "status": "REJECTED"},
        {"no": "APP-2026-0007", "soc": "SOC003", "name": "Mallikarjun Patil", "phone": "9845100017", "village": "Gokak", "land": 12.0, "crop": "Cotton", "status": "PENDING"},
        {"no": "APP-2026-0008", "soc": "SOC003", "name": "Gangavva", "phone": "9845100018", "village": "Arabhavi", "land": 5.0, "crop": "Maize", "status": "APPROVED"},
        {"no": "APP-2026-0009", "soc": "SOC003", "name": "Shrikant Kulkarni", "phone": "9845100019", "village": "Koujalgi", "land": 3.2, "crop": "Soybean", "status": "NEEDS_DOCUMENTS"},
        {"no": "APP-2026-0010", "soc": "SOC001", "name": "Prabhakar Rao", "phone": "9845100020", "village": "Palahalli", "land": 7.5, "crop": "Sugarcane", "status": "APPROVED"},
        {"no": "APP-2026-0011", "soc": "SOC001", "name": "Anil Hegde (Farmer)", "phone": "98XXXX0001", "village": "K.R. Sagara", "land": 6.5, "crop": "Paddy", "status": "APPROVED"},
        {"no": "APP-2026-0012", "soc": "SOC002", "name": "Shambhu Bhat", "phone": "9845100022", "village": "Koppa", "land": 4.0, "crop": "Arecanut", "status": "PENDING"}
    ]

    for item in sample_apps:
        existing = db.query(MembershipApplication).filter(MembershipApplication.application_no == item["no"]).first()
        if not existing:
            app = MembershipApplication(
                application_no=item["no"],
                society_id=item["soc"],
                applicant_name=item["name"],
                applicant_phone=item["phone"],
                village=item["village"],
                land_acres=item["land"],
                primary_crop=item["crop"],
                applied_date="2026-02-10",
                status=item["status"],
                reviewer_notes="Statutory verification of land record and residence done." if item["status"] == "APPROVED" else "Land record RTC copy pending."
            )
            db.add(app)
    db.commit()

def seed_compliance_catalogue_and_checks(db):
    logger.info("Seeding Compliance Requirements & Checks...")
    reqs = [
        {"code": "REQ-REG-01", "cat": "Registration", "title": "Registration Certificate & Registered Bye-laws", "ref": "Section 7, 8, KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-MEM-01", "cat": "Membership", "title": "Admission of Members Register & Resolution", "ref": "Section 16, Rule 13, KCS Rules 2013", "risk": "HIGH"},
        {"code": "REQ-MEM-02", "cat": "Membership", "title": "Share Capital & Nominee Register", "ref": "Section 24, Rule 18, KCS Act 1959", "risk": "MEDIUM"},
        {"code": "REQ-MTG-01", "cat": "Meetings", "title": "Annual General Meeting within 6 Months", "ref": "Section 27, KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-MTG-02", "cat": "Meetings", "title": "15 Clear Days Written Notice for AGM", "ref": "Rule 14, KCS Rules 2013", "risk": "HIGH"},
        {"code": "REQ-MTG-03", "cat": "Meetings", "title": "Board of Directors Monthly Meetings Record", "ref": "Section 29, Rule 14-A, KCS Rules", "risk": "MEDIUM"},
        {"code": "REQ-GOV-01", "cat": "Governance", "title": "Board Composition and Mandatory SC/ST & Women Reservation", "ref": "Section 28A, KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-GOV-02", "cat": "Governance", "title": "Director Disqualification Periodic Review", "ref": "Section 29C, KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-REC-01", "cat": "Records", "title": "Maintenance of Cash Book, Day Book, & General Ledger", "ref": "Rule 23, KCS Rules 2013", "risk": "HIGH"},
        {"code": "REQ-REC-02", "cat": "Records", "title": "Minutes Book Signed by Presiding Officer", "ref": "Rule 14(7), KCS Rules 2013", "risk": "MEDIUM"},
        {"code": "REQ-AUD-01", "cat": "Audit", "title": "Statutory Annual Audit by Approved Departmental Auditor", "ref": "Section 63, KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-AUD-02", "cat": "Audit", "title": "Audit Rectification Report Placed before General Body", "ref": "Section 63(10), KCS Act 1959", "risk": "HIGH"},
        {"code": "REQ-RET-01", "cat": "Returns", "title": "Filing of Annual Returns with the Registrar", "ref": "Section 109, KCS Act 1959", "risk": "MEDIUM"},
        {"code": "REQ-BYE-01", "cat": "Bye-laws", "title": "Registered Bye-law Amendments Compliance Verification", "ref": "Section 12, KCS Act 1959", "risk": "MEDIUM"},
        {"code": "REQ-CMP-01", "cat": "Complaints", "title": "Grievance Redressal Register Maintenance", "ref": "Section 70 / Society Bye-law Clause 42", "risk": "LOW"},
        {"code": "REQ-CRD-01", "cat": "Loans", "title": "First Charge on Crops and Land Form Declarations", "ref": "Section 32, 33, KCS Act 1959", "risk": "HIGH"}
    ]

    for r in reqs:
        existing = db.query(ComplianceRequirement).filter(ComplianceRequirement.requirement_code == r["code"]).first()
        if not existing:
            cr = ComplianceRequirement(
                requirement_code=r["code"],
                category=r["cat"],
                title=r["title"],
                description=f"Statutory mandate: {r['title']} pursuant to {r['ref']}.",
                legal_reference=r["ref"],
                frequency="Annual",
                risk_level=r["risk"]
            )
            db.add(cr)
    db.commit()

    all_reqs = db.query(ComplianceRequirement).all()
    socs = ["SOC001", "SOC002", "SOC003"]

    statuses_cycle = ["PASS", "PASS", "NEEDS_REVIEW", "PASS", "MISSING", "PASS", "NEEDS_REVIEW"]
    for s_id in socs:
        for idx, req in enumerate(all_reqs):
            existing_check = db.query(ComplianceCheck).filter(
                ComplianceCheck.society_id == s_id,
                ComplianceCheck.requirement_id == req.id
            ).first()
            if not existing_check:
                status = statuses_cycle[(idx + int(s_id[-1])) % len(statuses_cycle)]
                doc_name = f"{req.requirement_code.lower()}_evidence_signed.pdf" if status != "MISSING" else None
                chk = ComplianceCheck(
                    society_id=s_id,
                    requirement_id=req.id,
                    status=status,
                    evidence_document=doc_name,
                    remarks="Verified against statutory registers" if status == "PASS" else "Evidence incomplete or signature pending",
                    checked_by="Compliance Auditor"
                )
                db.add(chk)
    db.commit()

    # Seed 10+ compliance issues
    logger.info("Seeding Compliance Issues...")
    sample_issues = [
        {"code": "ISS-001", "soc": "SOC001", "cat": "Meetings", "desc": "AGM notice served with only 12 days notice instead of mandated 15 clear days.", "sev": "HIGH", "status": "IN_PROGRESS"},
        {"code": "ISS-002", "soc": "SOC001", "cat": "Audit", "desc": "Audit rectification report for 2024-25 pending General Body review.", "sev": "HIGH", "status": "OPEN"},
        {"code": "ISS-003", "soc": "SOC001", "cat": "Records", "desc": "Member register missing recent land survey number updates for 14 farmers.", "sev": "MEDIUM", "status": "OPEN"},
        {"code": "ISS-004", "soc": "SOC002", "cat": "Governance", "desc": "Women representative seat vacancy on the Board exceeds 60 days.", "sev": "HIGH", "status": "OPEN"},
        {"code": "ISS-005", "soc": "SOC002", "cat": "Returns", "desc": "Annual return filing for cooperative year 2025 delayed by 2 weeks.", "sev": "MEDIUM", "status": "IN_PROGRESS"},
        {"code": "ISS-006", "soc": "SOC002", "cat": "Loans", "desc": "Form of declaration under Section 33 not registered with Sub-Registrar for 3 crop loans.", "sev": "HIGH", "status": "OPEN"},
        {"code": "ISS-007", "soc": "SOC003", "cat": "Audit", "desc": "Auditor panel nomination not approved in prior AGM.", "sev": "HIGH", "status": "IN_PROGRESS"},
        {"code": "ISS-008", "soc": "SOC003", "cat": "Meetings", "desc": "Board meeting quorum not recorded in attendance register for January session.", "sev": "MEDIUM", "status": "RESOLVED"},
        {"code": "ISS-009", "soc": "SOC003", "cat": "Bye-laws", "desc": "Bye-law amendment regarding share capital limits uncertified by Registrar.", "sev": "MEDIUM", "status": "OPEN"},
        {"code": "ISS-010", "soc": "SOC001", "cat": "Complaints", "desc": "Input subsidy grievance unresolved beyond 30 days statutory service timeline.", "sev": "LOW", "status": "OPEN"},
        {"code": "ISS-011", "soc": "SOC002", "cat": "Records", "desc": "Cash book verification seal omitted by Secretary on monthly closure.", "sev": "MEDIUM", "status": "RESOLVED"},
        {"code": "ISS-012", "soc": "SOC003", "cat": "Membership", "desc": "Nominal member admission criteria not specified in bye-law schedule.", "sev": "LOW", "status": "OPEN"}
    ]

    for it in sample_issues:
        existing = db.query(ComplianceIssue).filter(ComplianceIssue.issue_code == it["code"]).first()
        if not existing:
            ci = ComplianceIssue(
                issue_code=it["code"],
                society_id=it["soc"],
                category=it["cat"],
                description=it["desc"],
                severity=it["sev"],
                assigned_to="Asha Hegde (Secretary)" if it["soc"] == "SOC001" else "Kumar Naik (Accountant)",
                due_date="2026-05-15",
                status=it["status"]
            )
            db.add(ci)
    db.commit()

def seed_meetings_and_resolutions(db):
    logger.info("Seeding Meetings & Resolutions...")
    if os.path.exists("meetings.csv"):
        with open("meetings.csv", "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                m_id = row["meeting_id"]
                existing = db.query(Meeting).filter(Meeting.meeting_id == m_id).first()
                if not existing:
                    m = Meeting(
                        meeting_id=m_id,
                        society_id=row["society_id"],
                        meeting_type=row["meeting_type"],
                        scheduled_date=row["scheduled_date"],
                        location="Cooperative Society Registered Office",
                        agenda="1. Confirmation of previous minutes; 2. Consideration of financial statements; 3. Approval of credit policy; 4. Any other business.",
                        notice_sent_date=row["notice_sent_date"],
                        notice_document=f"notice_{m_id.lower()}.pdf",
                        minutes_document=f"minutes_{m_id.lower()}.pdf" if row["minutes_status"] == "Approved" else None,
                        attendance_count=int(row.get("attendance_count", 15)),
                        minutes_status=row.get("minutes_status", "Approved"),
                        status="Completed",
                        created_by="Secretary"
                    )
                    db.add(m)
        db.commit()

    # Resolutions for meetings
    m1 = db.query(Meeting).filter(Meeting.meeting_id == "ME001").first()
    if m1 and not m1.resolutions:
        r1 = Resolution(
            meeting_id=m1.id,
            resolution_no="RES-2026-01",
            title="Adoption of Annual Financial Accounts for 2024-25",
            description="Resolved unanimously that the audited statement of accounts and balance sheet for year 2024-25 be approved and adopted.",
            status="PASSED",
            votes_for=11,
            votes_against=0
        )
        r2 = Resolution(
            meeting_id=m1.id,
            resolution_no="RES-2026-02",
            title="Sanction of Kharif Seasonal Agricultural Loan Limits",
            description="Resolved to approve credit ceiling of INR 2,50,000 per member for certified sugarcane and paddy cultivators.",
            status="PASSED",
            votes_for=11,
            votes_against=0
        )
        db.add_all([r1, r2])
        db.commit()

def seed_audits_complaints_notifications(db):
    logger.info("Seeding Audits, Complaints & Notifications...")
    # Audits
    sample_audits = [
        {"code": "AUD-2025-01", "soc": "SOC001", "year": "2024-2025", "type": "Statutory Annual Audit", "auditor": "Directorate of Cooperative Audit, Mandya", "status": "COMPLETED", "summary": "Audit classification awarded: 'A'. Clean compliance on loan disbursements."},
        {"code": "AUD-2026-01", "soc": "SOC001", "year": "2025-2026", "type": "Statutory Annual Audit", "auditor": "Senior Auditor of Cooperative Societies", "status": "IN_PROGRESS", "summary": "Interim audit verification underway for Q3 and Q4 vouchers."},
        {"code": "AUD-2025-02", "soc": "SOC002", "year": "2024-2025", "type": "Statutory Annual Audit", "auditor": "Chartered Accountants Panel, Shivamogga", "status": "COMPLETED", "summary": "Audit classification: 'B'. Recommended strengthening inventory records for fertilizer stores."},
        {"code": "AUD-2026-02", "soc": "SOC003", "year": "2025-2026", "type": "Statutory Annual Audit", "auditor": "Assistant Director of Audit, Belagavi", "status": "PLANNED", "summary": "Scheduled to begin from May 2026."}
    ]

    for a in sample_audits:
        existing = db.query(AuditRecord).filter(AuditRecord.audit_code == a["code"]).first()
        if not existing:
            rec = AuditRecord(
                audit_code=a["code"],
                society_id=a["soc"],
                audit_year=a["year"],
                audit_type=a["type"],
                auditor_name=a["auditor"],
                start_date="2026-01-10",
                completion_date="2026-03-31" if a["status"] == "COMPLETED" else None,
                status=a["status"],
                findings_summary=a["summary"]
            )
            db.add(rec)
    db.commit()

    # Complaints
    sample_complaints = [
        {"no": "CMPL-0001", "soc": "SOC001", "name": "Anil Hegde (Farmer)", "cat": "Crop Support", "desc": "Delay in delivery of certified paddy seeds for Kharif sowing season.", "status": "RESOLVED", "res": "Certified seed consignment distributed from Mandya central warehouse on 12th Feb."},
        {"no": "CMPL-0002", "soc": "SOC001", "name": "Kumar Patil", "cat": "Loan Disbursement", "desc": "Fertilizer subsidy voucher not adjusted against crop loan account.", "status": "IN_PROGRESS", "res": None},
        {"no": "CMPL-0003", "soc": "SOC001", "name": "Savitha Shetty", "cat": "Membership", "desc": "Share certificate duplicate copy requested following address change.", "status": "SUBMITTED", "res": None},
        {"no": "CMPL-0004", "soc": "SOC002", "name": "Lakshmi Urs", "cat": "Service", "desc": "Cold storage booking portal unavailable during peak harvest days.", "status": "UNDER_REVIEW", "res": None},
        {"no": "CMPL-0005", "soc": "SOC002", "name": "Mahesh Reddy", "cat": "Crop Support", "desc": "Sprayer equipment rented was missing pressure nozzle attachments.", "status": "RESOLVED", "res": "Equipment replaced and rental fee waived for 2 days."},
        {"no": "CMPL-0006", "soc": "SOC002", "name": "Nirmala Naik", "cat": "Loan Disbursement", "desc": "Interest subvention credit not credited into savings account.", "status": "IN_PROGRESS", "res": None},
        {"no": "CMPL-0007", "soc": "SOC003", "name": "Ravi Devi", "cat": "Service", "desc": "Discrepancy in weighing scale at sugarcane procurement yard.", "status": "RESOLVED", "res": "Weights and measures inspector calibrated scale on 20th Jan."},
        {"no": "CMPL-0008", "soc": "SOC003", "name": "Asha appa", "cat": "Membership", "desc": "Application for associate membership pending over 45 days.", "status": "UNDER_REVIEW", "res": None},
        {"no": "CMPL-0009", "soc": "SOC003", "name": "Suresh Kumar", "cat": "Crop Support", "desc": "Bio-fertilizer supply depleted at taluk depot.", "status": "IN_PROGRESS", "res": None},
        {"no": "CMPL-0010", "soc": "SOC001", "name": "Basavaraju K", "cat": "General", "desc": "Notice board in society office not updated with latest board decisions.", "status": "RESOLVED", "res": "Notice board updated with resolution copies."}
    ]

    for c in sample_complaints:
        existing = db.query(Complaint).filter(Complaint.complaint_no == c["no"]).first()
        if not existing:
            comp = Complaint(
                complaint_no=c["no"],
                society_id=c["soc"],
                complainant_name=c["name"],
                category=c["cat"],
                description=c["desc"],
                status=c["status"],
                assigned_to="Asha Hegde (Secretary)",
                resolution=c.get("res"),
                resolved_date="2026-02-15" if c["status"] == "RESOLVED" else None
            )
            db.add(comp)
    db.commit()

    # Notifications (20+)
    sample_notifs = [
        ("Annual General Meeting Notice", "Notice issued for upcoming Annual General Meeting scheduled on 2026-05-20 at 10:30 AM.", "MEETING", "/farmer/notices"),
        ("Membership Application Approved", "Your cooperative membership application APP-2026-0011 has been approved.", "APPLICATION", "/farmer/membership"),
        ("Statutory Audit Preparation", "Audit Directorate team scheduled visit for Q4 accounts verification.", "AUDIT", "/staff/audit"),
        ("Fertilizer Subsidy Scheme 2026", "Government of Karnataka circular regarding Kharif input support released.", "GENERAL", "/farmer/notices"),
        ("Compliance Alert: AGM Notice Period", "Ensure 15 clear days notice circulation pursuant to Rule 14 KCS Rules.", "COMPLIANCE", "/staff/compliance"),
        ("Crop Loan Repayment Reminder", "Kharif crop loan interest subvention deadline is 31st March 2026.", "GENERAL", "/farmer/profile"),
        ("Complaint Status Updated", "Your grievance CMPL-0001 regarding seed distribution has been resolved.", "COMPLAINT", "/farmer/complaints"),
        ("Board Meeting Minutes Finalized", "Minutes for Board Meeting held on 20th January approved by President.", "MEETING", "/staff/meetings"),
        ("Missing Document Reminder", "Please upload certified copy of RTC land record for membership verification.", "APPLICATION", "/farmer/membership"),
        ("New Policy Update: Souharda Act", "Souharda Sahakari compliance guideline amendments uploaded to Knowledge Base.", "GENERAL", "/staff/chatbot"),
        ("Voter List Publication", "Preliminary voter list for upcoming managing committee elections published.", "GOVERNANCE", "/farmer/notices"),
        ("Resolution Passed: Loan Ceiling", "Resolution RES-2026-02 regarding increased credit ceiling has been enacted.", "MEETING", "/staff/meetings"),
        ("Inspection by Assistant Registrar", "Routine statutory inspection under Section 64 scheduled for next week.", "COMPLIANCE", "/staff/compliance"),
        ("Dividend Declaration", "General Body approved 6% dividend distribution on paid-up share capital.", "GENERAL", "/farmer/profile"),
        ("Grievance Assigned", "Grievance CMPL-0002 has been assigned to Secretary for immediate inquiry.", "COMPLAINT", "/staff/complaints"),
        ("Audit Observation Action Plan", "Action plan for audit query regarding inventory registers due by 15th April.", "AUDIT", "/staff/audit"),
        ("Notice of Special General Body", "Special meeting convened to review amendments to Society Bye-laws.", "MEETING", "/farmer/notices"),
        ("Soil Health Card Distribution", "Soil test reports available for collection at Society registration desk.", "GENERAL", "/farmer/dashboard"),
        ("Return Filing Confirmation", "Annual Returns for 2025 accepted by Deputy Registrar Office.", "COMPLIANCE", "/admin/reports"),
        ("Nominee Registration Update", "Form of nomination update submitted and verified in Member Register.", "APPLICATION", "/farmer/membership"),
        ("Cooperative Week Celebration", "All members invited to All India Cooperative Week workshop on 14th November.", "GENERAL", "/farmer/notices")
    ]

    for title, msg, cat, link in sample_notifs:
        existing = db.query(Notification).filter(Notification.title == title).first()
        if not existing:
            n = Notification(
                society_id="SOC001",
                title=title,
                message=msg,
                category=cat,
                link=link,
                is_read=False
            )
            db.add(n)
    db.commit()

def seed_knowledge_base(db):
    logger.info("Ingesting and Indexing Authoritative Karnataka Cooperative Legal Documents...")
    pipeline = DocumentIngestionPipeline()
    chunks = pipeline.ingest_all_authoritative_documents()
    vector_store = HybridVectorStore()
    vector_store.build_index(chunks)

    # Ingest document records into DB
    sources = [
        ("SRC_ACT1959", "Karnataka Co-operative Societies Act, 1959", "Legislation", "Karnataka", "1959 / 2014 Amendment", "knowledge_base/documents/Karnataka_Cooperative_Societies_Act_1959.pdf"),
        ("SRC_RULES", "Karnataka Co-operative Societies Rules, 2013", "Rules and amendment", "Karnataka", "2013", "knowledge_base/documents/Karnataka_Cooperative_Societies_Rules_2013.pdf"),
        ("SRC_SOUHARDA", "Karnataka Souharda Sahakari Act, 1997", "Legislation", "Karnataka", "1997 / 2004", "knowledge_base/documents/Karnataka_Souharda_Sahakari_Act_1997.pdf")
    ]
    for s_id, title, stype, jur, vdate, fpath in sources:
        existing = db.query(LegalDocument).filter(LegalDocument.source_id == s_id).first()
        c_count = sum(1 for c in chunks if c["source_id"] == s_id)
        if not existing:
            ld = LegalDocument(
                source_id=s_id,
                title=title,
                source_type=stype,
                jurisdiction=jur,
                version_date=vdate,
                file_path=fpath,
                ingestion_status="Ingested",
                review_status="Verified",
                total_chunks=c_count
            )
            db.add(ld)
        else:
            existing.total_chunks = c_count
            existing.ingestion_status = "Ingested"
    db.commit()

    # Add chunks to DB
    for c in chunks:
        existing_c = db.query(LegalChunk).filter(LegalChunk.chunk_id == c["chunk_id"]).first()
        if not existing_c:
            lc = LegalChunk(
                chunk_id=c["chunk_id"],
                source_id=c["source_id"],
                document_name=c["document_name"],
                section_or_rule=c.get("section_or_rule"),
                page_number=c.get("page_number"),
                topic=c.get("topic"),
                text=c["text"],
                source_url=c.get("source_url"),
                version="1.0",
                reviewer_status="Verified"
            )
            db.add(lc)
    db.commit()
    logger.info(f"Knowledge Base indexed: {len(chunks)} chunks.")

def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_users_and_societies(db)
        seed_farmers_and_records(db)
        seed_membership_applications(db)
        seed_compliance_catalogue_and_checks(db)
        seed_meetings_and_resolutions(db)
        seed_audits_complaints_notifications(db)
        seed_knowledge_base(db)
        logger.info("Demo dataset seeding completed successfully!")
    finally:
        db.close()

if __name__ == "__main__":
    main()
