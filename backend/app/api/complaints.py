from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime
from backend.app.database.session import get_db
from backend.app.models.models import Complaint, User, Role, ActivityLog
from backend.app.schemas.schemas import ComplaintOut, ComplaintCreate, ComplaintUpdate
from backend.app.auth.security import get_current_user, require_role

router = APIRouter(prefix="/api/complaints", tags=["Complaints & Grievances"])

@router.get("", response_model=List[ComplaintOut])
def get_complaints(
    society_id: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Complaint)
    if current_user.role == Role.FARMER:
        # Farmer sees their own complaints by member_id or name
        if current_user.member_profile:
            query = query.filter(
                (Complaint.member_id == current_user.member_profile.member_id) |
                (Complaint.complainant_name.ilike(f"%{current_user.full_name.split()[0]}%"))
            )
        else:
            query = query.filter(Complaint.complainant_name.ilike(f"%{current_user.full_name.split()[0]}%"))
    elif current_user.role == Role.STAFF and current_user.society_id:
        query = query.filter(Complaint.society_id == current_user.society_id)
    elif society_id:
        query = query.filter(Complaint.society_id == society_id)

    if status:
        query = query.filter(Complaint.status == status.upper())

    return query.order_by(Complaint.id.desc()).all()

@router.post("", response_model=ComplaintOut)
def create_complaint(
    comp_in: ComplaintCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    cnt = db.query(Complaint).count() + 1
    complaint_no = f"CMPL-{cnt:04d}"

    comp = Complaint(
        complaint_no=complaint_no,
        society_id=comp_in.society_id or (current_user.society_id or "SOC001"),
        member_id=current_user.member_profile.member_id if current_user.member_profile else None,
        complainant_name=current_user.full_name,
        category=comp_in.category,
        description=comp_in.description,
        status="SUBMITTED"
    )
    db.add(comp)
    db.commit()
    db.refresh(comp)

    log = ActivityLog(
        user_id=current_user.id,
        user_email=current_user.email,
        action="LODGE_COMPLAINT",
        entity_type="COMPLAINT",
        entity_id=comp.complaint_no,
        details=f"Filed grievance in category {comp.category}"
    )
    db.add(log)
    db.commit()

    return comp

@router.put("/{id}", response_model=ComplaintOut)
def update_complaint(
    id: int,
    comp_update: ComplaintUpdate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    comp = db.query(Complaint).filter(Complaint.id == id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Complaint not found")

    if comp_update.status:
        comp.status = comp_update.status.upper()
        if comp_update.status.upper() in ["RESOLVED", "CLOSED"]:
            comp.resolved_date = datetime.date.today().isoformat()
    if comp_update.assigned_to:
        comp.assigned_to = comp_update.assigned_to
    if comp_update.resolution:
        comp.resolution = comp_update.resolution

    db.commit()
    db.refresh(comp)
    return comp
