from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from typing import Optional
from backend.app.database.session import get_db
from backend.app.services.report_generator import ReportGenerator
from backend.app.models.models import Member, ComplianceCheck, AuditRecord, Meeting, Complaint

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/members")
def report_members(
    society_id: Optional[str] = None,
    export: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if export == "csv":
        csv_data = ReportGenerator.generate_membership_csv(db, society_id)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=membership_report.csv"}
        )

    q = db.query(Member)
    if society_id:
        q = q.filter(Member.society_id == society_id)
    members = q.all()
    total = len(members)
    active = sum(1 for m in members if m.membership_status == "Active")
    total_land = sum(m.land_acres for m in members)

    return {
        "report_type": "Membership Report",
        "total_members": total,
        "active_members": active,
        "total_agricultural_land_acres": round(total_land, 1),
        "data": [
            {
                "member_id": m.member_id,
                "name": m.name,
                "village": m.village,
                "land_acres": m.land_acres,
                "crop": m.primary_crop,
                "status": m.membership_status
            }
            for m in members[:50]
        ]
    }

@router.get("/compliance")
def report_compliance(
    society_id: Optional[str] = None,
    export: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if export == "csv":
        csv_data = ReportGenerator.generate_compliance_csv(db, society_id)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=compliance_report.csv"}
        )

    q = db.query(ComplianceCheck)
    if society_id:
        q = q.filter(ComplianceCheck.society_id == society_id)
    checks = q.all()
    total = len(checks)
    passed = sum(1 for c in checks if c.status == "PASS")
    needs_review = sum(1 for c in checks if c.status == "NEEDS_REVIEW")
    missing = sum(1 for c in checks if c.status == "MISSING")

    return {
        "report_type": "Compliance Verification Report",
        "total_checks": total,
        "passed": passed,
        "needs_review": needs_review,
        "missing": missing,
        "compliance_percentage": round(passed / total * 100, 1) if total > 0 else 0.0,
        "data": [
            {
                "check_id": c.id,
                "requirement": c.requirement.title if c.requirement else "",
                "status": c.status,
                "evidence": c.evidence_document,
                "remarks": c.remarks
            }
            for c in checks
        ]
    }

@router.get("/audit")
def report_audit(
    society_id: Optional[str] = None,
    export: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if export == "csv":
        csv_data = ReportGenerator.generate_audit_csv(db, society_id)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=audit_report.csv"}
        )

    q = db.query(AuditRecord)
    if society_id:
        q = q.filter(AuditRecord.society_id == society_id)
    audits = q.all()

    return {
        "report_type": "Statutory Audit Preparation Report",
        "total_audit_records": len(audits),
        "data": [
            {
                "audit_code": a.audit_code,
                "year": a.audit_year,
                "auditor": a.auditor_name,
                "status": a.status,
                "findings": a.findings_summary
            }
            for a in audits
        ]
    }

@router.get("/meetings")
def report_meetings(
    society_id: Optional[str] = None,
    export: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if export == "csv":
        csv_data = ReportGenerator.generate_meetings_csv(db, society_id)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=meeting_report.csv"}
        )

    q = db.query(Meeting)
    if society_id:
        q = q.filter(Meeting.society_id == society_id)
    meetings = q.all()

    return {
        "report_type": "Governance & Meetings Report",
        "total_meetings": len(meetings),
        "data": [
            {
                "meeting_id": m.meeting_id,
                "type": m.meeting_type,
                "date": m.scheduled_date,
                "status": m.status,
                "minutes_status": m.minutes_status,
                "attendance": m.attendance_count
            }
            for m in meetings
        ]
    }

@router.get("/complaints")
def report_complaints(
    society_id: Optional[str] = None,
    export: Optional[str] = None,
    db: Session = Depends(get_db)
):
    if export == "csv":
        csv_data = ReportGenerator.generate_complaints_csv(db, society_id)
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=complaint_report.csv"}
        )

    q = db.query(Complaint)
    if society_id:
        q = q.filter(Complaint.society_id == society_id)
    complaints = q.all()

    return {
        "report_type": "Grievance & Redressal Report",
        "total_complaints": len(complaints),
        "resolved": sum(1 for c in complaints if c.status in ["RESOLVED", "CLOSED"]),
        "data": [
            {
                "complaint_no": c.complaint_no,
                "complainant": c.complainant_name,
                "category": c.category,
                "status": c.status,
                "assigned_to": c.assigned_to
            }
            for c in complaints
        ]
    }
