from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from backend.app.database.session import get_db
from backend.app.models.models import (
    User, Society, Member, ComplianceCheck, ComplianceIssue,
    Meeting, AuditRecord, Complaint, ActivityLog, LegalDocument, LegalChunk, Role
)
from backend.app.auth.security import require_role, get_password_hash
from backend.app.schemas.schemas import UserOut, UserCreate

router = APIRouter(prefix="/api/admin", tags=["Admin Operations"], dependencies=[Depends(require_role([Role.ADMIN]))])

@router.get("/dashboard")
def admin_dashboard(db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_societies = db.query(Society).count()
    total_members = db.query(Member).count()
    total_checks = db.query(ComplianceCheck).count()
    passed_checks = db.query(ComplianceCheck).filter(ComplianceCheck.status == "PASS").count()
    missing_checks = db.query(ComplianceCheck).filter(ComplianceCheck.status == "MISSING").count()
    needs_review = db.query(ComplianceCheck).filter(ComplianceCheck.status == "NEEDS_REVIEW").count()
    total_meetings = db.query(Meeting).count()
    total_audits = db.query(AuditRecord).count()
    total_complaints = db.query(Complaint).count()
    total_legal_docs = db.query(LegalDocument).count()
    total_chunks = db.query(LegalChunk).count()

    compliance_score = round(passed_checks / total_checks * 100, 1) if total_checks > 0 else 0.0

    return {
        "metrics": {
            "total_users": total_users,
            "total_societies": total_societies,
            "total_members": total_members,
            "total_checks": total_checks,
            "passed_checks": passed_checks,
            "missing_checks": missing_checks,
            "needs_review": needs_review,
            "compliance_rate": compliance_score,
            "total_meetings": total_meetings,
            "total_audits": total_audits,
            "total_complaints": total_complaints,
            "legal_documents": total_legal_docs,
            "indexed_chunks": total_chunks
        }
    }

@router.get("/users", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(User).all()

@router.post("/users", response_model=UserOut)
def create_admin_user(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email.strip().lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="User email already exists")

    new_user = User(
        email=user_in.email.strip().lower(),
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name,
        role=user_in.role,
        society_id=user_in.society_id,
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.put("/users/{id}/role")
def update_user_role(id: int, payload: Dict[str, str] = Body(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    new_role = payload.get("role")
    if new_role not in [Role.FARMER, Role.STAFF, Role.ADMIN, Role.COMPLIANCE_OFFICER]:
        raise HTTPException(status_code=400, detail="Invalid role specified")
    user.role = new_role
    db.commit()
    return {"status": "success", "user_id": user.id, "new_role": user.role}

@router.get("/societies")
def list_societies(db: Session = Depends(get_db)):
    socs = db.query(Society).all()
    return [
        {
            "id": s.id,
            "society_id": s.society_id,
            "name": s.name,
            "society_type": s.society_type,
            "district": s.district,
            "taluk": s.taluk,
            "registration_no": s.registration_no,
            "registered_on": s.registered_on,
            "status": s.status,
            "bye_law_version": s.bye_law_version,
            "members_count": len(s.members)
        }
        for s in socs
    ]

@router.post("/societies")
def create_society(payload: Dict[str, Any] = Body(...), db: Session = Depends(get_db)):
    soc_id = payload.get("society_id")
    if not soc_id:
        cnt = db.query(Society).count() + 1
        soc_id = f"SOC{cnt:03d}"

    existing = db.query(Society).filter(Society.society_id == soc_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Society ID already exists")

    soc = Society(
        society_id=soc_id,
        name=payload.get("name", "New Cooperative Society"),
        society_type=payload.get("society_type", "Agricultural Credit"),
        district=payload.get("district", "Bengaluru"),
        taluk=payload.get("taluk", "South"),
        registration_no=payload.get("registration_no", f"KA-{soc_id}"),
        registered_on=payload.get("registered_on", "2026-01-01"),
        status=payload.get("status", "Active"),
        bye_law_version=payload.get("bye_law_version", "1.0")
    )
    db.add(soc)
    db.commit()
    db.refresh(soc)
    return soc

@router.get("/activity")
def get_activity_logs(limit: int = 50, db: Session = Depends(get_db)):
    logs = db.query(ActivityLog).order_by(ActivityLog.id.desc()).limit(limit).all()
    return [
        {
            "id": l.id,
            "user_email": l.user_email,
            "action": l.action,
            "entity_type": l.entity_type,
            "entity_id": l.entity_id,
            "details": l.details,
            "timestamp": l.timestamp.isoformat()
        }
        for l in logs
    ]

@router.get("/settings")
def get_system_settings():
    return {
        "rag_top_k": 5,
        "similarity_threshold": 0.25,
        "default_jurisdiction": "Karnataka",
        "mock_mode": True,
        "statutory_acts_loaded": [
            "Karnataka Co-operative Societies Act, 1959",
            "Karnataka Co-operative Societies Rules, 2013 Amendment",
            "Karnataka Souharda Sahakari Act, 1997"
        ]
    }
