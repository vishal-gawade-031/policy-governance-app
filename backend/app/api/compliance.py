from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import datetime
from backend.app.database.session import get_db
from backend.app.models.models import (
    ComplianceCheck, ComplianceRequirement, ComplianceIssue, Society, User, Role, ActivityLog
)
from backend.app.schemas.schemas import (
    ComplianceCheckOut, ComplianceCheckCreate, ComplianceIssueOut, ComplianceIssueUpdate
)
from backend.app.auth.security import get_current_user, require_role
from backend.app.services.compliance_engine import ComplianceEngine

router = APIRouter(prefix="/api/compliance", tags=["Compliance"])

@router.get("")
def get_compliance_dashboard(
    society_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    target_society = society_id or current_user.society_id or "SOC001"
    summary = ComplianceEngine.calculate_society_compliance(db, target_society)

    checks = db.query(ComplianceCheck).filter(ComplianceCheck.society_id == target_society).all()
    check_list = []
    for c in checks:
        check_list.append({
            "id": c.id,
            "society_id": c.society_id,
            "requirement_id": c.requirement_id,
            "requirement_code": c.requirement.requirement_code if c.requirement else "",
            "category": c.requirement.category if c.requirement else "General",
            "title": c.requirement.title if c.requirement else "",
            "legal_reference": c.requirement.legal_reference if c.requirement else "",
            "status": c.status,
            "evidence_document": c.evidence_document,
            "remarks": c.remarks,
            "checked_by": c.checked_by,
            "checked_at": c.checked_at.isoformat() if c.checked_at else None
        })

    issues = db.query(ComplianceIssue).filter(ComplianceIssue.society_id == target_society).all()

    return {
        "society_id": target_society,
        "summary": summary,
        "checks": check_list,
        "open_issues_count": sum(1 for i in issues if i.status in ["OPEN", "IN_PROGRESS"]),
        "issues": [
            {
                "id": i.id,
                "issue_code": i.issue_code,
                "category": i.category,
                "description": i.description,
                "severity": i.severity,
                "assigned_to": i.assigned_to,
                "due_date": i.due_date,
                "status": i.status,
                "resolution_notes": i.resolution_notes
            }
            for i in issues
        ]
    }

@router.post("/check")
def run_compliance_check(
    check_in: ComplianceCheckCreate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    req = db.query(ComplianceRequirement).filter(ComplianceRequirement.id == check_in.requirement_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Compliance requirement not found")

    eval_result = ComplianceEngine.evaluate_check(req, check_in.evidence_document)
    final_status = check_in.status if check_in.status else eval_result["status"]

    check_record = db.query(ComplianceCheck).filter(
        ComplianceCheck.society_id == check_in.society_id,
        ComplianceCheck.requirement_id == check_in.requirement_id
    ).first()

    if not check_record:
        check_record = ComplianceCheck(
            society_id=check_in.society_id,
            requirement_id=check_in.requirement_id,
            status=final_status,
            evidence_document=check_in.evidence_document,
            remarks=check_in.remarks or eval_result["recommended_action"],
            checked_by=current_user.full_name
        )
        db.add(check_record)
    else:
        check_record.status = final_status
        check_record.evidence_document = check_in.evidence_document
        check_record.remarks = check_in.remarks or eval_result["recommended_action"]
        check_record.checked_by = current_user.full_name
        check_record.checked_at = datetime.datetime.utcnow()

    db.commit()
    db.refresh(check_record)

    # If status is MISSING or NEEDS_REVIEW, create a compliance issue if one doesn't exist
    if final_status in ["MISSING", "NEEDS_REVIEW"]:
        existing_issue = db.query(ComplianceIssue).filter(
            ComplianceIssue.check_id == check_record.id,
            ComplianceIssue.status.in_(["OPEN", "IN_PROGRESS"])
        ).first()
        if not existing_issue:
            cnt = db.query(ComplianceIssue).count() + 1
            issue = ComplianceIssue(
                issue_code=f"ISSUE-{cnt:04d}",
                society_id=check_in.society_id,
                check_id=check_record.id,
                category=req.category,
                description=f"Compliance check '{req.title}' flagged as {final_status}. Evidence: {check_in.evidence_document or 'None'}",
                severity=req.risk_level,
                status="OPEN",
                assigned_to=current_user.full_name,
                due_date=(datetime.date.today() + datetime.timedelta(days=14)).isoformat()
            )
            db.add(issue)
            db.commit()

    return {
        "status": "success",
        "check_id": check_record.id,
        "evaluation_status": check_record.status,
        "recommendation": check_record.remarks
    }

@router.put("/{id}")
def update_check(
    id: int,
    data: Dict[str, Any],
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    check_rec = db.query(ComplianceCheck).filter(ComplianceCheck.id == id).first()
    if not check_rec:
        raise HTTPException(status_code=404, detail="Check not found")

    if "status" in data:
        check_rec.status = data["status"]
    if "remarks" in data:
        check_rec.remarks = data["remarks"]
    if "evidence_document" in data:
        check_rec.evidence_document = data["evidence_document"]

    check_rec.checked_by = current_user.full_name
    check_rec.checked_at = datetime.datetime.utcnow()
    db.commit()
    return {"status": "success", "check_id": id, "new_status": check_rec.status}

@router.get("/issues", response_model=List[ComplianceIssueOut])
def list_issues(
    society_id: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(ComplianceIssue)
    if society_id:
        q = q.filter(ComplianceIssue.society_id == society_id)
    if status:
        q = q.filter(ComplianceIssue.status == status)
    return q.order_by(ComplianceIssue.id.desc()).all()

@router.put("/issues/{id}", response_model=ComplianceIssueOut)
def update_issue(
    id: int,
    issue_update: ComplianceIssueUpdate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    issue = db.query(ComplianceIssue).filter(ComplianceIssue.id == id).first()
    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if issue_update.status:
        issue.status = issue_update.status
        if issue_update.status in ["RESOLVED", "CLOSED"]:
            issue.resolved_at = datetime.datetime.utcnow()
    if issue_update.assigned_to:
        issue.assigned_to = issue_update.assigned_to
    if issue_update.due_date:
        issue.due_date = issue_update.due_date
    if issue_update.resolution_notes:
        issue.resolution_notes = issue_update.resolution_notes

    db.commit()
    db.refresh(issue)
    return issue
