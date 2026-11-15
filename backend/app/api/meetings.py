from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import datetime
from backend.app.database.session import get_db
from backend.app.models.models import Meeting, Resolution, User, Role, ActivityLog
from backend.app.schemas.schemas import MeetingOut, MeetingCreate, MeetingUpdate, ResolutionCreate, ResolutionOut
from backend.app.auth.security import get_current_user, require_role

router = APIRouter(prefix="/api/meetings", tags=["Meetings & Governance"])

@router.get("", response_model=List[MeetingOut])
def get_meetings(
    society_id: Optional[str] = None,
    meeting_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(Meeting)
    if society_id:
        q = q.filter(Meeting.society_id == society_id)
    if meeting_type:
        q = q.filter(Meeting.meeting_type == meeting_type)
    return q.order_by(Meeting.scheduled_date.desc()).all()

@router.get("/{id}", response_model=MeetingOut)
def get_meeting(id: int, db: Session = Depends(get_db)):
    m = db.query(Meeting).filter(Meeting.id == id).first()
    if not m:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return m

@router.post("", response_model=MeetingOut)
def create_meeting(
    meeting_in: MeetingCreate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    cnt = db.query(Meeting).count() + 1
    m_id = f"ME{cnt:03d}"

    meeting = Meeting(
        meeting_id=m_id,
        society_id=meeting_in.society_id,
        meeting_type=meeting_in.meeting_type,
        scheduled_date=meeting_in.scheduled_date,
        location=meeting_in.location or "Society Registered Office",
        agenda=meeting_in.agenda,
        notice_sent_date=datetime.date.today().isoformat(),
        status="Scheduled",
        minutes_status="Draft",
        created_by=current_user.full_name
    )
    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    log = ActivityLog(
        user_id=current_user.id,
        user_email=current_user.email,
        action="CREATE_MEETING",
        entity_type="MEETING",
        entity_id=meeting.meeting_id,
        details=f"Scheduled {meeting.meeting_type} meeting for {meeting.scheduled_date}"
    )
    db.add(log)
    db.commit()

    return meeting

@router.put("/{id}", response_model=MeetingOut)
def update_meeting(
    id: int,
    meeting_update: MeetingUpdate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    for k, v in meeting_update.dict(exclude_unset=True).items():
        setattr(meeting, k, v)

    db.commit()
    db.refresh(meeting)
    return meeting

@router.post("/{id}/resolutions", response_model=ResolutionOut)
def add_resolution(
    id: int,
    res_in: ResolutionCreate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    meeting = db.query(Meeting).filter(Meeting.id == id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")

    res = Resolution(
        meeting_id=meeting.id,
        resolution_no=res_in.resolution_no,
        title=res_in.title,
        description=res_in.description,
        status=res_in.status,
        votes_for=res_in.votes_for,
        votes_against=res_in.votes_against
    )
    db.add(res)
    meeting.minutes_status = "Approved"
    db.commit()
    db.refresh(res)
    return res
