import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, Float, DateTime, ForeignKey, Index
)
from sqlalchemy.orm import relationship
from backend.app.database.session import Base

class Role:
    FARMER = "farmer"
    STAFF = "staff"
    ADMIN = "admin"
    COMPLIANCE_OFFICER = "compliance_officer"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default=Role.FARMER)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="users")
    member_profile = relationship("Member", back_populates="user", uselist=False)
    activity_logs = relationship("ActivityLog", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    chat_sessions = relationship("ChatSession", back_populates="user")


class Society(Base):
    __tablename__ = "societies"

    id = Column(Integer, primary_key=True, index=True)
    society_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    society_type = Column(String(100), nullable=False)
    district = Column(String(100), nullable=False)
    taluk = Column(String(100), nullable=False)
    registration_no = Column(String(100), nullable=False)
    registered_on = Column(String(50), nullable=True)
    status = Column(String(50), default="Active")
    bye_law_version = Column(String(50), default="1.0")
    data_is_synthetic = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    users = relationship("User", back_populates="society")
    members = relationship("Member", back_populates="society")
    compliance_checks = relationship("ComplianceCheck", back_populates="society")
    compliance_issues = relationship("ComplianceIssue", back_populates="society")
    meetings = relationship("Meeting", back_populates="society")
    audit_records = relationship("AuditRecord", back_populates="society")
    complaints = relationship("Complaint", back_populates="society")
    applications = relationship("MembershipApplication", back_populates="society")
    policies = relationship("Policy", back_populates="society")


class Member(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, index=True)
    member_id = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    name = Column(String(255), nullable=False)
    village = Column(String(150), nullable=False)
    phone_masked = Column(String(50), nullable=True)
    land_acres = Column(Float, default=0.0)
    primary_crop = Column(String(100), nullable=True)
    member_since = Column(String(50), nullable=True)
    membership_status = Column(String(50), default="Active")
    preferred_language = Column(String(50), default="Kannada")
    data_is_synthetic = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="members")
    user = relationship("User", back_populates="member_profile")
    crop_activities = relationship("CropActivity", back_populates="member")
    loans = relationship("Loan", back_populates="member")
    complaints = relationship("Complaint", back_populates="member")
    documents = relationship("MemberDocument", back_populates="member")


class CropActivity(Base):
    __tablename__ = "crop_activity"

    id = Column(Integer, primary_key=True, index=True)
    activity_id = Column(String(50), unique=True, index=True, nullable=False)
    farmer_id = Column(String(50), ForeignKey("members.member_id"), nullable=False)
    season = Column(String(50), nullable=False)
    crop = Column(String(100), nullable=False)
    area_acres = Column(Float, default=0.0)
    input_support_requested = Column(String(100), nullable=True)
    request_date = Column(String(50), nullable=True)
    status = Column(String(50), default="Submitted")
    data_is_synthetic = Column(Boolean, default=True)

    member = relationship("Member", back_populates="crop_activities")


class Loan(Base):
    __tablename__ = "loans"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(String(50), unique=True, index=True, nullable=False)
    farmer_id = Column(String(50), ForeignKey("members.member_id"), nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    loan_type = Column(String(50), nullable=False)
    principal_inr = Column(Float, default=0.0)
    sanction_date = Column(String(50), nullable=True)
    due_date = Column(String(50), nullable=True)
    status = Column(String(50), default="Applied")
    decision_reason = Column(Text, nullable=True)
    data_is_synthetic = Column(Boolean, default=True)

    member = relationship("Member", back_populates="loans")


class MembershipApplication(Base):
    __tablename__ = "membership_applications"

    id = Column(Integer, primary_key=True, index=True)
    application_no = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    applicant_name = Column(String(255), nullable=False)
    applicant_phone = Column(String(50), nullable=True)
    village = Column(String(150), nullable=False)
    land_acres = Column(Float, default=0.0)
    primary_crop = Column(String(100), nullable=True)
    applied_date = Column(String(50), default=lambda: datetime.date.today().isoformat())
    status = Column(String(50), default="PENDING")  # PENDING, APPROVED, REJECTED, NEEDS_DOCUMENTS
    reviewer_notes = Column(Text, nullable=True)
    reviewer_name = Column(String(100), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="applications")
    documents = relationship("MemberDocument", back_populates="application")


class MemberDocument(Base):
    __tablename__ = "member_documents"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("membership_applications.id"), nullable=True)
    member_id = Column(String(50), ForeignKey("members.member_id"), nullable=True)
    document_type = Column(String(100), nullable=False)  # Aadhaar, RTC/Land Record, Photo, Share Money Receipt
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    status = Column(String(50), default="PENDING")  # PENDING, VERIFIED, REJECTED
    verification_notes = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

    application = relationship("MembershipApplication", back_populates="documents")
    member = relationship("Member", back_populates="documents")


class LegalDocument(Base):
    __tablename__ = "legal_documents"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    source_url = Column(String(500), nullable=True)
    source_type = Column(String(100), nullable=False)  # Legislation, Rules and amendment, Bye-laws, Circular
    jurisdiction = Column(String(100), default="Karnataka")
    version_date = Column(String(100), nullable=True)
    file_path = Column(String(500), nullable=True)
    ingestion_status = Column(String(50), default="Not Ingested")  # Ingested, In Progress, Failed
    review_status = Column(String(50), default="Needs legal review")  # Verified, Needs legal review
    total_chunks = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    chunks = relationship("LegalChunk", back_populates="document")


class LegalChunk(Base):
    __tablename__ = "legal_chunks"

    id = Column(Integer, primary_key=True, index=True)
    chunk_id = Column(String(100), unique=True, index=True, nullable=False)
    source_id = Column(String(50), ForeignKey("legal_documents.source_id"), nullable=False)
    document_name = Column(String(255), nullable=False)
    chapter = Column(String(100), nullable=True)
    section_or_rule = Column(String(100), nullable=True)
    page_number = Column(Integer, nullable=True)
    topic = Column(String(150), nullable=True)
    text = Column(Text, nullable=False)
    source_url = Column(String(500), nullable=True)
    effective_date = Column(String(50), nullable=True)
    version = Column(String(50), default="1.0")
    reviewer_status = Column(String(50), default="Verified")

    document = relationship("LegalDocument", back_populates="chunks")


class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=True)
    policy_code = Column(String(50), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    effective_date = Column(String(50), nullable=True)
    status = Column(String(50), default="Active")
    file_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="policies")


class ComplianceRequirement(Base):
    __tablename__ = "compliance_requirements"

    id = Column(Integer, primary_key=True, index=True)
    requirement_code = Column(String(50), unique=True, index=True, nullable=False)
    category = Column(String(100), nullable=False)  # Registration, Membership, Meetings, Governance, Records, Accounts, Audit
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    legal_reference = Column(String(255), nullable=False)
    source_id = Column(String(50), nullable=True)
    frequency = Column(String(50), default="Annual")  # Annual, Quarterly, Monthly, Event-driven
    risk_level = Column(String(50), default="MEDIUM")  # LOW, MEDIUM, HIGH

    checks = relationship("ComplianceCheck", back_populates="requirement")


class ComplianceCheck(Base):
    __tablename__ = "compliance_checks"

    id = Column(Integer, primary_key=True, index=True)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    requirement_id = Column(Integer, ForeignKey("compliance_requirements.id"), nullable=False)
    status = Column(String(50), default="PENDING")  # PASS, NEEDS_REVIEW, MISSING, NOT_APPLICABLE, PENDING
    evidence_document = Column(String(255), nullable=True)
    remarks = Column(Text, nullable=True)
    checked_by = Column(String(100), nullable=True)
    checked_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="compliance_checks")
    requirement = relationship("ComplianceRequirement", back_populates="checks")
    issues = relationship("ComplianceIssue", back_populates="check")


class ComplianceIssue(Base):
    __tablename__ = "compliance_issues"

    id = Column(Integer, primary_key=True, index=True)
    issue_code = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    check_id = Column(Integer, ForeignKey("compliance_checks.id"), nullable=True)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(50), default="MEDIUM")  # LOW, MEDIUM, HIGH
    assigned_to = Column(String(100), nullable=True)
    due_date = Column(String(50), nullable=True)
    status = Column(String(50), default="OPEN")  # OPEN, IN_PROGRESS, RESOLVED, CLOSED
    resolution_notes = Column(Text, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="compliance_issues")
    check = relationship("ComplianceCheck", back_populates="issues")


class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    meeting_type = Column(String(100), nullable=False)  # General Body, Board, Audit Review
    scheduled_date = Column(String(50), nullable=False)
    location = Column(String(255), default="Society Registered Office")
    agenda = Column(Text, nullable=True)
    notice_sent_date = Column(String(50), nullable=True)
    notice_document = Column(String(255), nullable=True)
    minutes_document = Column(String(255), nullable=True)
    attendance_count = Column(Integer, default=0)
    minutes_status = Column(String(50), default="Draft")  # Approved, Draft, Missing
    status = Column(String(50), default="Scheduled")  # Scheduled, Completed, Cancelled
    created_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="meetings")
    resolutions = relationship("Resolution", back_populates="meeting")
    documents = relationship("MeetingDocument", back_populates="meeting")


class MeetingDocument(Base):
    __tablename__ = "meeting_documents"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    doc_type = Column(String(100), nullable=False)  # Notice, Agenda, Attendance Sheet, Minutes
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="documents")


class Resolution(Base):
    __tablename__ = "resolutions"

    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    resolution_no = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(50), default="PASSED")  # PASSED, REJECTED, TABLED
    votes_for = Column(Integer, default=0)
    votes_against = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    meeting = relationship("Meeting", back_populates="resolutions")


class AuditRecord(Base):
    __tablename__ = "audit_records"

    id = Column(Integer, primary_key=True, index=True)
    audit_code = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    audit_year = Column(String(50), nullable=False)  # e.g. 2025-2026
    audit_type = Column(String(100), default="Statutory Annual Audit")
    auditor_name = Column(String(255), nullable=True)
    start_date = Column(String(50), nullable=True)
    completion_date = Column(String(50), nullable=True)
    status = Column(String(50), default="PLANNED")  # PLANNED, IN_PROGRESS, COMPLETED, ACTION_REQUIRED
    findings_summary = Column(Text, nullable=True)
    report_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="audit_records")
    issues = relationship("AuditIssue", back_populates="audit")


class AuditIssue(Base):
    __tablename__ = "audit_issues"

    id = Column(Integer, primary_key=True, index=True)
    audit_id = Column(Integer, ForeignKey("audit_records.id"), nullable=False)
    issue_code = Column(String(50), unique=True, index=True, nullable=False)
    category = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(50), default="MEDIUM")  # LOW, MEDIUM, HIGH
    responsible_user = Column(String(100), nullable=True)
    due_date = Column(String(50), nullable=True)
    status = Column(String(50), default="OPEN")  # OPEN, IN_PROGRESS, CLOSED
    action_plan = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    audit = relationship("AuditRecord", back_populates="issues")


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_no = Column(String(50), unique=True, index=True, nullable=False)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False)
    member_id = Column(String(50), ForeignKey("members.member_id"), nullable=True)
    complainant_name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)  # Loan Disbursement, Crop Support, Membership, Service, Other
    description = Column(Text, nullable=False)
    status = Column(String(50), default="SUBMITTED")  # SUBMITTED, UNDER_REVIEW, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED
    assigned_to = Column(String(100), nullable=True)
    resolution = Column(Text, nullable=True)
    resolved_date = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    society = relationship("Society", back_populates="complaints")
    member = relationship("Member", back_populates="complaints")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    society_id = Column(String(50), nullable=True)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    category = Column(String(50), default="GENERAL")  # APPLICATION, MEETING, COMPLIANCE, AUDIT, COMPLAINT
    is_read = Column(Boolean, default=False)
    link = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="notifications")


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(255), default="Policy Inquiry")
    role_context = Column(String(50), default="farmer")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False)
    sender = Column(String(50), nullable=False)  # user, assistant
    message = Column(Text, nullable=False)
    intent = Column(String(100), nullable=True)
    confidence = Column(Float, default=1.0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    session = relationship("ChatSession", back_populates="messages")
    sources = relationship("ChatSource", back_populates="message", cascade="all, delete-orphan")


class ChatSource(Base):
    __tablename__ = "chat_sources"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(Integer, ForeignKey("chat_messages.id"), nullable=False)
    chunk_id = Column(String(100), nullable=True)
    document_name = Column(String(255), nullable=False)
    section = Column(String(100), nullable=True)
    page = Column(Integer, nullable=True)
    excerpt = Column(Text, nullable=False)
    score = Column(Float, default=0.0)

    message = relationship("ChatMessage", back_populates="sources")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_email = Column(String(255), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(String(100), nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(100), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="activity_logs")


# =====================================================================
# CROP LOAN PROCESSING, DOCUMENT VERIFICATION & DEMO BANKING MODELS
# =====================================================================

class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    member_id = Column(String(50), ForeignKey("members.member_id"), nullable=True, index=True)
    society_id = Column(String(50), ForeignKey("societies.society_id"), nullable=False, index=True)

    # Personal & Location Details
    applicant_name = Column(String(255), nullable=False)
    phone = Column(String(30), nullable=True)
    aadhaar_masked = Column(String(30), nullable=True)
    district = Column(String(100), nullable=False, index=True)
    taluk = Column(String(100), nullable=False)
    village = Column(String(150), nullable=False)

    # Land & Requested Credit
    survey_number = Column(String(100), nullable=False)
    land_area_acres = Column(Float, nullable=False, default=0.0)
    existing_loan_amount = Column(Float, nullable=False, default=0.0)
    existing_loan_institution = Column(String(200), nullable=True)
    requested_amount = Column(Float, nullable=False, default=0.0)

    # Calculated / Sanctioned / Disbursed Totals
    indicative_eligible_amount = Column(Float, nullable=False, default=0.0)
    recommended_amount = Column(Float, nullable=False, default=0.0)
    sanctioned_amount = Column(Float, nullable=False, default=0.0)
    disbursed_amount = Column(Float, nullable=False, default=0.0)
    outstanding_balance = Column(Float, nullable=False, default=0.0)

    # Workflow Status
    status = Column(String(60), nullable=False, default="Submitted", index=True)
    preferred_language = Column(String(30), default="en")

    # Staff Verification
    staff_remarks = Column(Text, nullable=True)
    field_verification_status = Column(String(50), default="Pending")
    field_verification_notes = Column(Text, nullable=True)
    field_verified_by = Column(String(150), nullable=True)
    field_verified_at = Column(DateTime, nullable=True)

    submitted_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User")
    member = relationship("Member")
    society = relationship("Society")
    crop_details = relationship("CropDetail", back_populates="loan_application", cascade="all, delete-orphan")
    documents = relationship("LoanDocument", back_populates="loan_application", cascade="all, delete-orphan")
    extraction_results = relationship("DocumentExtractionResult", back_populates="loan_application", cascade="all, delete-orphan")
    verifications = relationship("DocumentVerification", back_populates="loan_application", cascade="all, delete-orphan")
    assessments = relationship("LoanAssessment", back_populates="loan_application", cascade="all, delete-orphan")
    approvals = relationship("LoanApproval", back_populates="loan_application", cascade="all, delete-orphan")
    disbursement = relationship("LoanDisbursement", back_populates="loan_application", uselist=False, cascade="all, delete-orphan")
    notifications = relationship("LoanNotification", back_populates="loan_application", cascade="all, delete-orphan")
    audit_logs = relationship("LoanAuditLog", back_populates="loan_application", cascade="all, delete-orphan")


class CropDetail(Base):
    __tablename__ = "crop_details"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    crop_type = Column(String(100), nullable=False, index=True)
    season = Column(String(50), nullable=False, default="Kharif")
    cultivated_area_acres = Column(Float, nullable=False, default=0.0)
    irrigation_type = Column(String(80), nullable=False, default="Irrigated")
    irrigation_source = Column(String(100), nullable=True)
    expected_yield_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="crop_details")


class LoanDocument(Base):
    __tablename__ = "loan_documents"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    document_type = Column(String(80), nullable=False, index=True)  # aadhaar_card, rtc_pahani, mutation_document, bank_passbook, crop_details, other
    file_name = Column(String(255), nullable=False)
    stored_path = Column(String(500), nullable=False)
    content_type = Column(String(100), nullable=True)
    file_size_bytes = Column(Integer, default=0)
    upload_status = Column(String(50), default="UPLOADED")
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="documents")
    extraction_results = relationship("DocumentExtractionResult", back_populates="loan_document", cascade="all, delete-orphan")


class DocumentExtractionResult(Base):
    __tablename__ = "document_extraction_results"

    id = Column(Integer, primary_key=True, index=True)
    loan_document_id = Column(Integer, ForeignKey("loan_documents.id"), nullable=False, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    ocr_engine = Column(String(80), default="pytesseract")
    raw_text = Column(Text, nullable=True)
    extracted_name = Column(String(255), nullable=True)
    extracted_survey_no = Column(String(100), nullable=True)
    extracted_land_area = Column(Float, nullable=True)
    extracted_aadhaar_masked = Column(String(40), nullable=True)
    extracted_account_masked = Column(String(40), nullable=True)
    extracted_crop = Column(String(100), nullable=True)
    extracted_json = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.0)
    needs_human_review = Column(Boolean, default=True)
    review_reason = Column(Text, nullable=True)
    manually_corrected = Column(Boolean, default=False)
    corrected_by = Column(String(150), nullable=True)
    corrected_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_document = relationship("LoanDocument", back_populates="extraction_results")
    loan_application = relationship("LoanApplication", back_populates="extraction_results")


class DocumentVerification(Base):
    __tablename__ = "document_verification"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    overall_status = Column(String(60), nullable=False, default="NEEDS_HUMAN_REVIEW")  # VERIFIED, MISMATCH_DETECTED, MISSING_DOCUMENTS, NEEDS_HUMAN_REVIEW
    missing_documents_json = Column(Text, nullable=True)
    mismatches_json = Column(Text, nullable=True)
    matched_fields_json = Column(Text, nullable=True)
    verification_report_text = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.0)
    requires_human_review = Column(Boolean, default=True)
    verified_by = Column(String(150), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="verifications")


class ScaleOfFinance(Base):
    __tablename__ = "scale_of_finance"

    id = Column(Integer, primary_key=True, index=True)
    district = Column(String(100), nullable=False, index=True)
    crop_type = Column(String(100), nullable=False, index=True)
    season = Column(String(50), nullable=False, default="Kharif")
    base_amount_per_acre = Column(Float, nullable=False)
    irrigation_bonus_percent = Column(Float, nullable=False, default=10.0)
    kcc_input_component_percent = Column(Float, nullable=False, default=15.0)
    contingency_percent = Column(Float, nullable=False, default=5.0)
    max_acreage_cap = Column(Float, nullable=False, default=10.0)
    rule_version = Column(String(50), nullable=False, default="SOF-2026.1")
    effective_from = Column(String(50), nullable=False)
    effective_to = Column(String(50), nullable=True)
    source_reference = Column(String(255), nullable=False, default="District Level Technical Committee (DLTC) Karnataka")
    is_active = Column(Boolean, default=True, index=True)
    created_by = Column(String(150), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class LoanAssessment(Base):
    __tablename__ = "loan_assessments"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    scale_of_finance_id = Column(Integer, ForeignKey("scale_of_finance.id"), nullable=True)
    district = Column(String(100), nullable=False)
    crop_type = Column(String(100), nullable=False)
    cultivated_area_acres = Column(Float, nullable=False)
    base_crop_finance = Column(Float, nullable=False, default=0.0)
    irrigation_component = Column(Float, nullable=False, default=0.0)
    kcc_additional_component = Column(Float, nullable=False, default=0.0)
    existing_loan_deduction = Column(Float, nullable=False, default=0.0)
    indicative_eligible_amount = Column(Float, nullable=False, default=0.0)
    requested_amount = Column(Float, nullable=False, default=0.0)
    recommended_assessment_amount = Column(Float, nullable=False, default=0.0)
    rule_version = Column(String(50), nullable=True)
    calculation_breakdown_json = Column(Text, nullable=True)
    assessed_by = Column(String(150), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="assessments")
    scale_of_finance = relationship("ScaleOfFinance")


class LoanApproval(Base):
    __tablename__ = "loan_approvals"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    officer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    officer_name = Column(String(255), nullable=False)
    officer_role = Column(String(50), nullable=False)
    decision = Column(String(30), nullable=False)  # APPROVED, REJECTED
    recommended_amount = Column(Float, default=0.0)
    sanctioned_amount = Column(Float, default=0.0)
    interest_rate = Column(Float, default=12.0)
    repayment_period_months = Column(Integer, default=12)
    repayment_conditions = Column(Text, nullable=True)
    approval_remarks = Column(Text, nullable=True)
    sanction_letter_path = Column(String(500), nullable=True)
    approved_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    loan_application = relationship("LoanApplication", back_populates="approvals")
    officer = relationship("User")


class DemoBankAccount(Base):
    __tablename__ = "demo_bank_accounts"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    member_id = Column(String(50), ForeignKey("members.member_id"), nullable=True)
    account_holder_name = Column(String(255), nullable=False)
    bank_name = Column(String(255), nullable=False, default="Karnataka Cooperative Demo Bank (SIMULATION)")
    ifsc_code = Column(String(30), nullable=False, default="DEMO0001001")
    account_number_masked = Column(String(40), nullable=False)
    account_number_last4 = Column(String(10), nullable=False)
    demo_balance = Column(Float, nullable=False, default=5000.0)
    is_demo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User")
    transactions = relationship("DemoTransaction", back_populates="demo_bank_account", cascade="all, delete-orphan")


class LoanDisbursement(Base):
    __tablename__ = "loan_disbursements"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), unique=True, nullable=False, index=True)
    demo_bank_account_id = Column(Integer, ForeignKey("demo_bank_accounts.id"), nullable=False)
    disbursement_ref = Column(String(80), unique=True, index=True, nullable=False)
    sanctioned_amount = Column(Float, nullable=False)
    disbursed_amount = Column(Float, nullable=False)
    initiated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(30), nullable=False, default="DISBURSED")
    is_simulated = Column(Boolean, nullable=False, default=True)
    disbursed_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="disbursement")
    demo_bank_account = relationship("DemoBankAccount")


class DemoTransaction(Base):
    __tablename__ = "demo_transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String(80), unique=True, index=True, nullable=False)
    demo_bank_account_id = Column(Integer, ForeignKey("demo_bank_accounts.id"), nullable=False, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=True, index=True)
    disbursement_id = Column(Integer, ForeignKey("loan_disbursements.id"), nullable=True)
    transaction_type = Column(String(40), nullable=False, default="SIMULATED_CREDIT")
    amount = Column(Float, nullable=False)
    previous_balance = Column(Float, nullable=False)
    new_balance = Column(Float, nullable=False)
    description = Column(Text, nullable=False)
    receipt_path = Column(String(500), nullable=True)
    is_simulated = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    demo_bank_account = relationship("DemoBankAccount", back_populates="transactions")


class LoanNotification(Base):
    __tablename__ = "loan_notifications"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    phone_masked = Column(String(40), nullable=True)
    event_type = Column(String(60), nullable=False, index=True)
    language = Column(String(20), nullable=False, default="both")
    message_en = Column(Text, nullable=False)
    message_kn = Column(Text, nullable=False)
    delivery_mode = Column(String(40), nullable=False, default="SIMULATED_SMS")
    delivery_status = Column(String(40), nullable=False, default="SENT_SIMULATED")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    loan_application = relationship("LoanApplication", back_populates="notifications")


class LoanAuditLog(Base):
    __tablename__ = "loan_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    loan_application_id = Column(Integer, ForeignKey("loan_applications.id"), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    actor_email = Column(String(255), nullable=True)
    actor_role = Column(String(50), nullable=True)
    action = Column(String(100), nullable=False)
    previous_status = Column(String(60), nullable=True)
    new_status = Column(String(60), nullable=True)
    details_json = Column(Text, nullable=True)
    ip_address = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    loan_application = relationship("LoanApplication", back_populates="audit_logs")
