from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
import datetime
import re
from backend.app.database.session import get_db
from backend.app.models.models import User, Member, Society, Role, ActivityLog
from backend.app.schemas.schemas import (
    LoginRequest, TokenResponse, UserCreate, UserOut, FarmerSignupRequest
)
from backend.app.auth.security import (
    verify_password, get_password_hash, create_access_token, get_current_user
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def _mask_phone(phone: str | None) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) >= 6:
        return f"{digits[:2]}XXXX{digits[-4:]}"
    return "98XXXX0000"


def _generate_next_member_id(db: Session) -> str:
    """Generate a collision-free farmer Member ID (e.g. F0012)."""
    existing_ids = {row[0] for row in db.query(Member.member_id).all()}
    idx = len(existing_ids) + 1
    while f"F{idx:04d}" in existing_ids:
        idx += 1
    return f"F{idx:04d}"


def _resolve_society_id(db: Session, requested_id: str | None) -> str:
    if requested_id:
        soc = db.query(Society).filter(Society.society_id == requested_id).first()
        if soc:
            return soc.society_id
    first_soc = db.query(Society).first()
    if first_soc:
        return first_soc.society_id
    return requested_id or "SOC001"


def _create_member_profile_for_user(
    db: Session,
    user: User,
    society_id: str,
    village: str = "Mandya",
    phone: str | None = None,
    land_acres: float = 2.0,
    primary_crop: str | None = "Paddy",
    preferred_language: str = "Kannada",
) -> Member:
    member = Member(
        member_id=_generate_next_member_id(db),
        society_id=society_id,
        user_id=user.id,
        name=user.full_name,
        village=(village or "Mandya").strip(),
        phone_masked=_mask_phone(phone),
        land_acres=float(land_acres or 0.0),
        primary_crop=(primary_crop or "Paddy").strip(),
        member_since=datetime.date.today().isoformat(),
        membership_status="Active",
        preferred_language=preferred_language or "Kannada",
        data_is_synthetic=False,
    )
    db.add(member)
    return member


@router.get("/societies")
def list_public_societies(db: Session = Depends(get_db)):
    """Public list of active cooperative societies for farmer sign-up selection."""
    societies = db.query(Society).filter(Society.status == "Active").all()
    if not societies:
        societies = db.query(Society).all()
    return [
        {
            "society_id": s.society_id,
            "name": s.name,
            "district": s.district,
            "taluk": s.taluk,
            "society_type": s.society_type,
        }
        for s in societies
    ]

@router.post("/login")
async def login(
    request: Request,
    db: Session = Depends(get_db)
):
    # Support both application/json and application/x-www-form-urlencoded
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        body = await request.json()
        email = body.get("email") or body.get("username")
        password = body.get("password")
    else:
        form = await request.form()
        email = form.get("username") or form.get("email")
        password = form.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    user = db.query(User).filter(User.email == email.strip().lower()).first()
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(status_code=400, detail="Account is deactivated")

    # Log activity
    log = ActivityLog(
        user_id=user.id,
        user_email=user.email,
        action="LOGIN",
        entity_type="USER",
        entity_id=str(user.id),
        details="User logged in successfully"
    )
    db.add(log)
    db.commit()

    token = create_access_token(data={"sub": user.email, "role": user.role, "id": user.id})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "society_id": user.society_id,
            "is_active": user.is_active
        }
    }

@router.post("/register", response_model=UserOut)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    clean_email = user_in.email.strip().lower()
    if "@" not in clean_email:
        raise HTTPException(status_code=400, detail="Valid email address is required")
    if len(user_in.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    existing = db.query(User).filter(User.email == clean_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    society_id = _resolve_society_id(db, user_in.society_id)

    user = User(
        email=clean_email,
        hashed_password=get_password_hash(user_in.password),
        full_name=user_in.full_name.strip(),
        role=Role.FARMER,
        society_id=society_id,
        is_active=True
    )
    db.add(user)
    db.flush()

    member = _create_member_profile_for_user(
        db=db,
        user=user,
        society_id=society_id,
        village=user_in.village or "Mandya",
        phone=user_in.phone,
        land_acres=user_in.land_acres if user_in.land_acres is not None else 2.0,
        primary_crop=user_in.primary_crop or "Paddy",
        preferred_language=user_in.preferred_language or "Kannada",
    )

    log = ActivityLog(
        user_id=user.id,
        user_email=user.email,
        action="FARMER_SIGNUP",
        entity_type="USER",
        entity_id=member.member_id,
        details=f"Registered new farmer account {user.full_name} ({member.member_id})"
    )
    db.add(log)
    db.commit()
    db.refresh(user)
    return user


@router.post("/signup")
def farmer_signup(signup_in: FarmerSignupRequest, db: Session = Depends(get_db)):
    """Public self-registration endpoint for creating new farmer accounts with a linked Member profile."""
    clean_email = signup_in.email.strip().lower()
    if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Please enter a valid email address")

    existing = db.query(User).filter(User.email == clean_email).first()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email is already registered")

    society_id = _resolve_society_id(db, signup_in.society_id)

    user = User(
        email=clean_email,
        hashed_password=get_password_hash(signup_in.password),
        full_name=signup_in.full_name.strip(),
        role=Role.FARMER,
        society_id=society_id,
        is_active=True
    )
    db.add(user)
    db.flush()

    member = _create_member_profile_for_user(
        db=db,
        user=user,
        society_id=society_id,
        village=signup_in.village,
        phone=signup_in.phone,
        land_acres=signup_in.land_acres,
        primary_crop=signup_in.primary_crop,
        preferred_language=signup_in.preferred_language,
    )

    log = ActivityLog(
        user_id=user.id,
        user_email=user.email,
        action="FARMER_SIGNUP",
        entity_type="USER",
        entity_id=member.member_id,
        details=f"New farmer signed up: {user.full_name} ({member.member_id}) in {society_id}"
    )
    db.add(log)
    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.email, "role": user.role, "id": user.id})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "society_id": user.society_id,
            "is_active": user.is_active,
        },
        "member_id": member.member_id,
    }

@router.get("/me", response_model=UserOut)
def read_current_user(current_user: User = Depends(get_current_user)):
    return current_user
