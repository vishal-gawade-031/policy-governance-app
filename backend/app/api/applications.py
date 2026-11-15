from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime
from backend.app.database.session import get_db
from backend.app.models.models import MembershipApplication, Member, User, Role, ActivityLog
from backend.app.schemas.schemas import ApplicationOut, ApplicationCreate, ApplicationReview
from backend.app.auth.security import get_current_user, require_role

router = APIRouter(prefix="/api/applications", tags=["Membership Applications"])

@router.get("", response_model=List[ApplicationOut])
def get_applications(
    status: Optional[str] = None,
    society_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(MembershipApplication)
    if current_user.role == Role.FARMER:
        # Farmer sees their applications by phone or name
        query = query.filter(MembershipApplication.applicant_name == current_user.full_name)
    elif current_user.role == Role.STAFF and current_user.society_id:
        query = query.filter(MembershipApplication.society_id == current_user.society_id)
    elif society_id:
        query = query.filter(MembershipApplication.society_id == society_id)

    if status:
        query = query.filter(MembershipApplication.status == status.upper())

    return query.order_by(MembershipApplication.id.desc()).all()

@router.post("", response_model=ApplicationOut)
def submit_application(
    app_in: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    count = db.query(MembershipApplication).count() + 1
    app_no = f"APP-2026-{count:04d}"

    app_record = MembershipApplication(
        application_no=app_no,
        society_id=app_in.society_id,
        applicant_name=app_in.applicant_name,
        applicant_phone=app_in.applicant_phone,
        village=app_in.village,
        land_acres=app_in.land_acres,
        primary_crop=app_in.primary_crop,
        applied_date=datetime.date.today().isoformat(),
        status="PENDING"
    )
    db.add(app_record)
    db.commit()
    db.refresh(app_record)

    log = ActivityLog(
        user_id=current_user.id,
        user_email=current_user.email,
        action="SUBMIT_APPLICATION",
        entity_type="APPLICATION",
        entity_id=app_record.application_no,
        details=f"Submitted membership application for {app_record.applicant_name}"
    )
    db.add(log)
    db.commit()

    return app_record

@router.put("/{id}", response_model=ApplicationOut)
def review_application(
    id: int,
    review: ApplicationReview,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    app_record = db.query(MembershipApplication).filter(MembershipApplication.id == id).first()
    if not app_record:
        raise HTTPException(status_code=404, detail="Application not found")

    new_status = review.status.upper()
    if new_status not in ["APPROVED", "REJECTED", "NEEDS_DOCUMENTS", "PENDING"]:
        raise HTTPException(status_code=400, detail="Invalid application status")

    app_record.status = new_status
    app_record.reviewer_notes = review.reviewer_notes
    app_record.reviewer_name = current_user.full_name
    app_record.reviewed_at = datetime.datetime.utcnow()

    # If approved, automatically create a Member record if not existing
    if new_status == "APPROVED":
        m_count = db.query(Member).count() + 1
        new_member = Member(
            member_id=f"F{m_count:04d}",
            society_id=app_record.society_id,
            name=app_record.applicant_name,
            village=app_record.village,
            phone_masked=app_record.applicant_phone[:2] + "XXXX" + app_record.applicant_phone[-4:] if len(app_record.applicant_phone or "") >= 6 else "98XXXX0000",
            land_acres=app_record.land_acres,
            primary_crop=app_record.primary_crop,
            member_since=datetime.date.today().isoformat(),
            membership_status="Active"
        )
        db.add(new_member)

    db.commit()
    db.refresh(app_record)
    return app_record
