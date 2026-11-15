import io
import csv
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.models.models import (
    Member, MembershipApplication, ComplianceCheck, ComplianceIssue,
    Meeting, AuditRecord, Complaint, Society
)

class ReportGenerator:
    @staticmethod
    def generate_membership_csv(db: Session, society_id: str = None) -> str:
        q = db.query(Member)
        if society_id:
            q = q.filter(Member.society_id == society_id)
        members = q.all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Member ID", "Society ID", "Name", "Village", "Phone", "Land (Acres)", "Crop", "Status", "Member Since"])
        for m in members:
            writer.writerow([
                m.member_id, m.society_id, m.name, m.village, m.phone_masked,
                m.land_acres, m.primary_crop, m.membership_status, m.member_since
            ])
        return output.getvalue()

    @staticmethod
    def generate_compliance_csv(db: Session, society_id: str = None) -> str:
        q = db.query(ComplianceCheck)
        if society_id:
            q = q.filter(ComplianceCheck.society_id == society_id)
        checks = q.all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Check ID", "Society ID", "Requirement", "Category", "Legal Reference", "Status", "Evidence", "Checked At"])
        for c in checks:
            req_title = c.requirement.title if c.requirement else "N/A"
            req_cat = c.requirement.category if c.requirement else "N/A"
            req_ref = c.requirement.legal_reference if c.requirement else "N/A"
            writer.writerow([
                c.id, c.society_id, req_title, req_cat, req_ref,
                c.status, c.evidence_document, c.checked_at.isoformat() if c.checked_at else ""
            ])
        return output.getvalue()

    @staticmethod
    def generate_audit_csv(db: Session, society_id: str = None) -> str:
        q = db.query(AuditRecord)
        if society_id:
            q = q.filter(AuditRecord.society_id == society_id)
        audits = q.all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Audit Code", "Society ID", "Audit Year", "Type", "Auditor", "Status", "Start Date", "Completion Date"])
        for a in audits:
            writer.writerow([
                a.audit_code, a.society_id, a.audit_year, a.audit_type,
                a.auditor_name, a.status, a.start_date, a.completion_date
            ])
        return output.getvalue()

    @staticmethod
    def generate_meetings_csv(db: Session, society_id: str = None) -> str:
        q = db.query(Meeting)
        if society_id:
            q = q.filter(Meeting.society_id == society_id)
        meetings = q.all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Meeting ID", "Society ID", "Type", "Scheduled Date", "Location", "Attendance", "Minutes Status", "Status"])
        for m in meetings:
            writer.writerow([
                m.meeting_id, m.society_id, m.meeting_type, m.scheduled_date,
                m.location, m.attendance_count, m.minutes_status, m.status
            ])
        return output.getvalue()

    @staticmethod
    def generate_complaints_csv(db: Session, society_id: str = None) -> str:
        q = db.query(Complaint)
        if society_id:
            q = q.filter(Complaint.society_id == society_id)
        complaints = q.all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Complaint No", "Society ID", "Complainant", "Category", "Status", "Assigned To", "Resolved Date"])
        for c in complaints:
            writer.writerow([
                c.complaint_no, c.society_id, c.complainant_name, c.category,
                c.status, c.assigned_to, c.resolved_date
            ])
        return output.getvalue()
