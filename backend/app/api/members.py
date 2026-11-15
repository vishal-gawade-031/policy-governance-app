from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database.session import get_db
from backend.app.models.models import Member, User, Role, ActivityLog
from backend.app.schemas.schemas import MemberOut, MemberCreate, MemberUpdate
from backend.app.auth.security import get_current_user, require_role

router = APIRouter(prefix="/api/members", tags=["Members"])

@router.get("", response_model=List[MemberOut])
def get_members(
    society_id: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Member)
    if current_user.role == Role.FARMER:
        # Farmer can only see their own profile
        query = query.filter(Member.user_id == current_user.id)
    else:
        if current_user.society_id and current_user.role == Role.STAFF:
            query = query.filter(Member.society_id == current_user.society_id)
        elif society_id:
            query = query.filter(Member.society_id == society_id)

    if search:
        s = f"%{search}%"
        query = query.filter(
            (Member.name.ilike(s)) | (Member.member_id.ilike(s)) | (Member.village.ilike(s))
        )

    return query.offset(skip).limit(limit).all()

@router.get("/{id}", response_model=MemberOut)
def get_member(id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    member = db.query(Member).filter(Member.id == id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    if current_user.role == Role.FARMER and member.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return member

@router.post("", response_model=MemberOut)
def create_member(
    member_in: MemberCreate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    count = db.query(Member).count() + 1
    new_member_id = f"F{count:04d}"

    member = Member(
        member_id=new_member_id,
        society_id=member_in.society_id,
        name=member_in.name,
        village=member_in.village,
        phone_masked=member_in.phone_masked or "98XXXX0000",
        land_acres=member_in.land_acres,
        primary_crop=member_in.primary_crop,
        membership_status="Active",
        preferred_language=member_in.preferred_language
    )
    db.add(member)
    db.commit()
    db.refresh(member)

    # Activity log
    log = ActivityLog(
        user_id=current_user.id,
        user_email=current_user.email,
        action="CREATE_MEMBER",
        entity_type="MEMBER",
        entity_id=member.member_id,
        details=f"Created member {member.name}"
    )
    db.add(log)
    db.commit()

    return member

@router.put("/{id}", response_model=MemberOut)
def update_member(
    id: int,
    member_update: MemberUpdate,
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    member = db.query(Member).filter(Member.id == id).first()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    for k, v in member_update.dict(exclude_unset=True).items():
        setattr(member, k, v)

    db.commit()
    db.refresh(member)
    return member
