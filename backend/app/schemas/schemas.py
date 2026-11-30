from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Any, Dict
from datetime import datetime
import re

# --- Auth Schemas ---
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str
    role: str = "farmer"
    society_id: Optional[str] = None
    village: Optional[str] = "Mandya"
    phone: Optional[str] = None
    land_acres: Optional[float] = 2.0
    primary_crop: Optional[str] = "Paddy"
    preferred_language: Optional[str] = "Kannada"

class FarmerSignupRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    society_id: Optional[str] = "SOC001"
    village: str = Field(default="Mandya", min_length=2, max_length=150)
    phone: Optional[str] = None
    land_acres: float = Field(default=2.0, ge=0.0)
    primary_crop: Optional[str] = "Paddy"
    preferred_language: str = "Kannada"

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    society_id: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True

# --- Member Schemas ---
class MemberCreate(BaseModel):
    society_id: str
    name: str
    village: str
    phone_masked: Optional[str] = None
    land_acres: float = 0.0
    primary_crop: Optional[str] = None
    preferred_language: str = "Kannada"

class MemberUpdate(BaseModel):
    name: Optional[str] = None
    village: Optional[str] = None
    phone_masked: Optional[str] = None
    land_acres: Optional[float] = None
    primary_crop: Optional[str] = None
    membership_status: Optional[str] = None
    preferred_language: Optional[str] = None

class MemberOut(BaseModel):
    id: int
    member_id: str
    society_id: str
    name: str
    village: str
    phone_masked: Optional[str] = None
    land_acres: float
    primary_crop: Optional[str] = None
    member_since: Optional[str] = None
    membership_status: str
    preferred_language: str

    class Config:
        from_attributes = True

# --- Application Schemas ---
class ApplicationCreate(BaseModel):
    society_id: str
    applicant_name: str
    applicant_phone: str
    village: str
    land_acres: float
    primary_crop: str

class ApplicationReview(BaseModel):
    status: str  # APPROVED, REJECTED, NEEDS_DOCUMENTS
    reviewer_notes: Optional[str] = None

class ApplicationOut(BaseModel):
    id: int
    application_no: str
    society_id: str
    applicant_name: str
    applicant_phone: Optional[str]
    village: str
    land_acres: float
    primary_crop: Optional[str]
    applied_date: str
    status: str
    reviewer_notes: Optional[str]
    reviewer_name: Optional[str]
    reviewed_at: Optional[datetime]

    class Config:
        from_attributes = True

# --- Meeting Schemas ---
class MeetingCreate(BaseModel):
    society_id: str
    meeting_type: str
    scheduled_date: str
    location: Optional[str] = "Society Registered Office"
    agenda: Optional[str] = None

class MeetingUpdate(BaseModel):
    status: Optional[str] = None
    agenda: Optional[str] = None
    attendance_count: Optional[int] = None
    minutes_status: Optional[str] = None
    notice_document: Optional[str] = None
    minutes_document: Optional[str] = None

class ResolutionCreate(BaseModel):
    resolution_no: str
    title: str
    description: str
    status: str = "PASSED"
    votes_for: int = 0
    votes_against: int = 0

class ResolutionOut(BaseModel):
    id: int
    meeting_id: int
    resolution_no: str
    title: str
    description: str
    status: str
    votes_for: int
    votes_against: int

    class Config:
        from_attributes = True

class MeetingOut(BaseModel):
    id: int
    meeting_id: str
    society_id: str
    meeting_type: str
    scheduled_date: str
    location: str
    agenda: Optional[str]
    notice_sent_date: Optional[str]
    attendance_count: int
    minutes_status: str
    status: str
    created_at: datetime
    resolutions: List[ResolutionOut] = []

    class Config:
        from_attributes = True

# --- Compliance Schemas ---
class ComplianceCheckCreate(BaseModel):
    society_id: str
    requirement_id: int
    status: str
    evidence_document: Optional[str] = None
    remarks: Optional[str] = None

class ComplianceCheckOut(BaseModel):
    id: int
    society_id: str
    requirement_id: int
    status: str
    evidence_document: Optional[str]
    remarks: Optional[str]
    checked_by: Optional[str]
    checked_at: datetime

    class Config:
        from_attributes = True

class ComplianceIssueUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    due_date: Optional[str] = None
    resolution_notes: Optional[str] = None

class ComplianceIssueOut(BaseModel):
    id: int
    issue_code: str
    society_id: str
    category: str
    description: str
    severity: str
    assigned_to: Optional[str]
    due_date: Optional[str]
    status: str
    resolution_notes: Optional[str]
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

# --- Complaint Schemas ---
class ComplaintCreate(BaseModel):
    society_id: str
    complainant_name: str
    category: str
    description: str

class ComplaintUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    resolution: Optional[str] = None

class ComplaintOut(BaseModel):
    id: int
    complaint_no: str
    society_id: str
    member_id: Optional[str]
    complainant_name: str
    category: str
    description: str
    status: str
    assigned_to: Optional[str]
    resolution: Optional[str]
    resolved_date: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

# --- Chat & RAG Schemas ---
class SourceCitation(BaseModel):
    document_name: str
    section: Optional[str] = None
    page: Optional[int] = None
    excerpt: str
    score: float
    source_url: Optional[str] = None

class ChatRequest(BaseModel):
    question: str
    session_id: Optional[int] = None
    society_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    intent: str
    confidence: float
    sources: List[SourceCitation]
    disclaimer: str = (
        "Disclaimer: This output is provided by an informational compliance assistant "
        "and is not a substitute for formal statutory legal advice or authorized legal counsel."
    )
    session_id: Optional[int] = None

class RAGSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    threshold: Optional[float] = 0.05

# --- Document Review & Policy Comparison Schemas ---
class DocumentReviewResponse(BaseModel):
    document_name: str
    identified_type: str
    status: str  # PASS, NEEDS_REVIEW, MISSING
    extracted_fields: Dict[str, Any]
    missing_items: List[str]
    applicable_source: str
    applicable_section: str
    recommended_actions: List[str]

class PolicyComparisonItem(BaseModel):
    topic: str
    bye_law_text: str
    statutory_text: str
    statutory_source: str
    comparison_status: str  # MATCH, POTENTIAL_INCONSISTENCY, MISSING_INFORMATION, NEEDS_HUMAN_REVIEW
    observation: str

class PolicyComparisonResponse(BaseModel):
    society_name: str
    bye_law_version: str
    analyzed_provisions: int
    results: List[PolicyComparisonItem]


# =====================================================================
# CROP LOAN PROCESSING & DEMO BANKING SCHEMAS
# =====================================================================

class CropLoanApplicationCreate(BaseModel):
    applicant_name: str = Field(..., min_length=2, max_length=255)
    phone: Optional[str] = None
    aadhaar_number: Optional[str] = None  # Masked before storage
    society_id: Optional[str] = "SOC001"
    district: str = Field(..., min_length=2, max_length=100)
    taluk: str = Field(..., min_length=2, max_length=100)
    village: str = Field(..., min_length=2, max_length=150)
    survey_number: str = Field(..., min_length=1, max_length=100)
    land_area_acres: float = Field(..., gt=0)
    crop_type: str = Field(..., min_length=2, max_length=100)
    season: str = "Kharif"
    cultivated_area_acres: float = Field(..., gt=0)
    irrigation_type: str = "Irrigated"
    irrigation_source: Optional[str] = "Canal / Borewell"
    existing_loan_amount: float = Field(default=0.0, ge=0.0)
    existing_loan_institution: Optional[str] = None
    requested_amount: float = Field(..., gt=0)
    preferred_language: str = "en"

    @field_validator("phone")
    @classmethod
    def validate_phone_10_digits(cls, v: Optional[str]) -> Optional[str]:
        if v is None or str(v).strip() == "":
            return None
        cleaned = str(v).strip()
        if not re.fullmatch(r"\d{10}", cleaned):
            raise ValueError("Mobile number must be exactly 10 digits.")
        return cleaned


class OCRCorrectionRequest(BaseModel):
    extracted_name: Optional[str] = None
    extracted_survey_no: Optional[str] = None
    extracted_land_area: Optional[float] = None
    extracted_crop: Optional[str] = None
    extracted_account_masked: Optional[str] = None
    review_reason: Optional[str] = None


class StaffReviewRequest(BaseModel):
    status: str  # Under Verification, Documents Required, Field Verification Pending, Recommended for Approval, Rejected
    field_verification_status: Optional[str] = None  # Pending, Verified, Issue Found
    field_verification_notes: Optional[str] = None
    staff_remarks: Optional[str] = None


class ManagerDecisionRequest(BaseModel):
    decision: str  # APPROVED, REJECTED
    sanctioned_amount: float = Field(default=0.0, ge=0.0)
    interest_rate: float = Field(default=12.0, ge=0.0, le=24.0)
    repayment_period_months: int = Field(default=12, ge=1, le=120)
    repayment_conditions: Optional[str] = "Repayment within 12 months post-harvest as per KCC norms."
    approval_remarks: Optional[str] = None


class ScaleOfFinanceCreate(BaseModel):
    district: str = Field(..., min_length=2, max_length=100)
    crop_type: str = Field(..., min_length=2, max_length=100)
    season: str = "Kharif"
    base_amount_per_acre: float = Field(..., gt=0)
    irrigation_bonus_percent: float = Field(default=10.0, ge=0.0, le=100.0)
    kcc_input_component_percent: float = Field(default=15.0, ge=0.0, le=100.0)
    contingency_percent: float = Field(default=5.0, ge=0.0, le=50.0)
    max_acreage_cap: float = Field(default=10.0, gt=0.0)
    rule_version: str = "SOF-2026.1"
    effective_from: str = "2026-01-01"
    effective_to: Optional[str] = None
    source_reference: str = "District Level Technical Committee (DLTC) Karnataka"
    is_active: bool = True


class DemoBankAccountCreate(BaseModel):
    account_holder_name: Optional[str] = None
    initial_demo_balance: float = Field(default=5000.0, ge=0.0, le=1000000.0)


class LoanAssistantRequest(BaseModel):
    question: str = Field(..., min_length=1)
    language: str = "en"  # en, kn, auto
    application_id: Optional[str] = None
