import os
import re
import uuid
import json
import datetime
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.app.database.session import get_db
from backend.app.models.models import (
    User,
    Role,
    Society,
    Member,
    LoanApplication,
    CropDetail,
    LoanDocument,
    DocumentExtractionResult,
    DocumentVerification,
    ScaleOfFinance,
    LoanAssessment,
    LoanApproval,
    DemoBankAccount,
    LoanDisbursement,
    DemoTransaction,
    LoanNotification,
    LoanAuditLog,
)
from backend.app.schemas.schemas import (
    CropLoanApplicationCreate,
    OCRCorrectionRequest,
    StaffReviewRequest,
    ManagerDecisionRequest,
    ScaleOfFinanceCreate,
    DemoBankAccountCreate,
    LoanAssistantRequest,
)
from backend.app.auth.security import get_current_user, require_role
from backend.app.services.ocr_service import (
    DocumentOCRService,
    run_application_verification,
    mask_aadhaar,
    mask_bank_account,
    ALLOWED_DOC_TYPE_KEYS,
    ALLOWED_EXTENSIONS,
    MAX_UPLOAD_SIZE_BYTES,
    REQUIRED_DOC_TYPES,
    OPTIONAL_DOC_TYPES,
)
from backend.app.services.loan_calculator import CropLoanCalculator
from backend.app.services.pdf_service import (
    generate_sanction_letter_pdf,
    generate_demo_transaction_receipt_pdf,
)
from backend.app.services.sms_service import SMSNotificationService
from backend.app.services.loan_chatbot_service import LoanChatbotService

router = APIRouter(prefix="/api/crop-loans", tags=["Crop Loans & Demo Banking"])

LOAN_DOCS_STORAGE_DIR = "backend/storage/loan_documents"
os.makedirs(LOAN_DOCS_STORAGE_DIR, exist_ok=True)

ALLOWED_APPLICATION_STATUSES = {
    "Submitted",
    "Under Verification",
    "Documents Required",
    "Field Verification Pending",
    "Recommended for Approval",
    "Approved",
    "Rejected",
    "Disbursement Pending",
    "Disbursed",
}

STAFF_REVIEW_STATUSES = {
    "Under Verification",
    "Documents Required",
    "Field Verification Pending",
    "Recommended for Approval",
    "Rejected",
}

STAFF_AND_OFFICERS = [Role.STAFF, Role.ADMIN, Role.COMPLIANCE_OFFICER]
AUTHORIZED_APPROVERS = [Role.ADMIN, Role.COMPLIANCE_OFFICER]


def _record_audit(
    db: Session,
    application_id_pk: int,
    actor: User,
    action: str,
    previous_status: Optional[str] = None,
    new_status: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
    ip_address: Optional[str] = None,
) -> None:
    log = LoanAuditLog(
        loan_application_id=application_id_pk,
        actor_id=actor.id,
        actor_email=actor.email,
        actor_role=actor.role,
        action=action,
        previous_status=previous_status,
        new_status=new_status,
        details_json=json.dumps(details or {}),
        ip_address=ip_address,
    )
    db.add(log)


def _assert_can_access_application(user: User, app: LoanApplication) -> None:
    if user.role == Role.FARMER and app.user_id != user.id:
        raise HTTPException(status_code=403, detail="You can only access your own crop loan applications.")


def _serialize_application_summary(app: LoanApplication) -> Dict[str, Any]:
    crops = app.crop_details or []
    primary_crop = crops[0] if crops else None
    latest_ver = app.verifications[-1] if app.verifications else None
    latest_approval = app.approvals[-1] if app.approvals else None
    disb = app.disbursement

    return {
        "id": app.id,
        "application_id": app.application_id,
        "user_id": app.user_id,
        "member_id": app.member_id,
        "society_id": app.society_id,
        "applicant_name": app.applicant_name,
        "phone": app.phone,
        "aadhaar_masked": app.aadhaar_masked,
        "district": app.district,
        "taluk": app.taluk,
        "village": app.village,
        "survey_number": app.survey_number,
        "land_area_acres": app.land_area_acres,
        "existing_loan_amount": app.existing_loan_amount,
        "existing_loan_institution": app.existing_loan_institution,
        "requested_amount": app.requested_amount,
        "indicative_eligible_amount": app.indicative_eligible_amount,
        "recommended_amount": app.recommended_amount,
        "sanctioned_amount": app.sanctioned_amount,
        "disbursed_amount": app.disbursed_amount if app.status == "Disbursed" else 0.0,
        "outstanding_balance": app.outstanding_balance if app.status == "Disbursed" else 0.0,
        "status": app.status,
        "preferred_language": app.preferred_language,
        "field_verification_status": app.field_verification_status,
        "field_verification_notes": app.field_verification_notes,
        "field_verified_by": app.field_verified_by,
        "staff_remarks": app.staff_remarks,
        "crop_type": primary_crop.crop_type if primary_crop else "Paddy",
        "season": primary_crop.season if primary_crop else "Kharif",
        "cultivated_area_acres": primary_crop.cultivated_area_acres if primary_crop else app.land_area_acres,
        "irrigation_type": primary_crop.irrigation_type if primary_crop else "Irrigated",
        "documents_count": len(app.documents or []),
        "verification_status": latest_ver.overall_status if latest_ver else "MISSING_DOCUMENTS",
        "requires_human_review": latest_ver.requires_human_review if latest_ver else True,
        "approved_at": latest_approval.approved_at.isoformat() if latest_approval and latest_approval.decision == "APPROVED" else None,
        "interest_rate": latest_approval.interest_rate if (latest_approval and latest_approval.decision == "APPROVED") else 12.0,
        "max_allowed_amount": round(float(app.land_area_acres or 0.0) * 100000.0, 2),
        "has_sanction_letter": bool(latest_approval and latest_approval.decision == "APPROVED"),
        "disbursement_ref": disb.disbursement_ref if disb else None,
        "submitted_at": app.submitted_at.isoformat() if app.submitted_at else None,
        "updated_at": app.updated_at.isoformat() if app.updated_at else None,
    }


@router.get("/document-types")
def get_document_types(current_user: User = Depends(get_current_user)):
    return {
        "required": [{"key": k, "label": l} for k, l in REQUIRED_DOC_TYPES],
        "optional": [{"key": k, "label": l} for k, l in OPTIONAL_DOC_TYPES],
        "allowed_extensions": sorted(ALLOWED_EXTENSIONS),
        "max_size_mb": 5,
    }


# =====================================================================
# 1. CROP LOAN APPLICATION & TRACKING
# =====================================================================

@router.post("/applications")
def create_crop_loan_application(
    req: CropLoanApplicationCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if req.cultivated_area_acres > req.land_area_acres:
        raise HTTPException(
            status_code=400,
            detail="Cultivated area cannot exceed total land area.",
        )

    society_id = req.society_id or current_user.society_id or "SOC001"
    soc = db.query(Society).filter(Society.society_id == society_id).first()
    if not soc:
        society_id = "SOC001"

    linked_member = db.query(Member).filter(Member.user_id == current_user.id).first()
    effective_land_acres = float(req.land_area_acres)
    if linked_member and linked_member.land_acres and linked_member.land_acres > 0:
        if req.land_area_acres > float(linked_member.land_acres) + 1e-6:
            raise HTTPException(
                status_code=400,
                detail=f"Land area cannot exceed your registered account holding ({linked_member.land_acres} acres).",
            )

    max_allowed_loan = round(effective_land_acres * 100000.0, 2)
    if float(req.requested_amount) > max_allowed_loan:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum loan limit is ₹1,00,000 per acre. For {effective_land_acres} acres, you cannot request more than ₹{max_allowed_loan:,.2f}.",
        )

    year = datetime.datetime.utcnow().year
    unique_suffix = uuid.uuid4().hex[:6].upper()
    app_code = f"CL-{year}-{unique_suffix}"

    # Calculate indicative eligibility
    calc = CropLoanCalculator.calculate_eligibility(
        db=db,
        district=req.district,
        crop_type=req.crop_type,
        cultivated_area_acres=req.cultivated_area_acres,
        irrigation_type=req.irrigation_type,
        existing_loan_amount=req.existing_loan_amount,
        requested_amount=req.requested_amount,
        season=req.season,
    )

    loan_app = LoanApplication(
        application_id=app_code,
        user_id=current_user.id,
        member_id=linked_member.member_id if linked_member else None,
        society_id=society_id,
        applicant_name=req.applicant_name.strip(),
        phone=req.phone,
        aadhaar_masked=mask_aadhaar(req.aadhaar_number),
        district=req.district.strip(),
        taluk=req.taluk.strip(),
        village=req.village.strip(),
        survey_number=req.survey_number.strip(),
        land_area_acres=round(float(req.land_area_acres), 2),
        existing_loan_amount=round(float(req.existing_loan_amount), 2),
        existing_loan_institution=req.existing_loan_institution,
        requested_amount=round(float(req.requested_amount), 2),
        indicative_eligible_amount=calc["indicative_eligible_amount"],
        recommended_amount=calc["recommended_assessment_amount"],
        sanctioned_amount=0.0,
        disbursed_amount=0.0,
        outstanding_balance=0.0,
        status="Submitted",
        preferred_language=req.preferred_language or "en",
        field_verification_status="Pending",
    )
    db.add(loan_app)
    db.flush()

    crop_rec = CropDetail(
        loan_application_id=loan_app.id,
        crop_type=req.crop_type.strip(),
        season=req.season.strip(),
        cultivated_area_acres=round(float(req.cultivated_area_acres), 2),
        irrigation_type=req.irrigation_type.strip(),
        irrigation_source=req.irrigation_source,
    )
    db.add(crop_rec)

    assessment = LoanAssessment(
        loan_application_id=loan_app.id,
        scale_of_finance_id=calc["scale_of_finance_id"],
        district=loan_app.district,
        crop_type=req.crop_type.strip(),
        cultivated_area_acres=req.cultivated_area_acres,
        base_crop_finance=calc["base_crop_finance"],
        irrigation_component=calc["irrigation_component"],
        kcc_additional_component=calc["kcc_additional_component"],
        existing_loan_deduction=calc["existing_loan_deduction"],
        indicative_eligible_amount=calc["indicative_eligible_amount"],
        requested_amount=req.requested_amount,
        recommended_assessment_amount=calc["recommended_assessment_amount"],
        rule_version=calc["rule_version"],
        calculation_breakdown_json=calc.get("breakdown_json") or json.dumps(calc["breakdown"]),
        assessed_by=f"Calculator ({calc['rule_version']})",
    )
    db.add(assessment)

    ver_summary = run_application_verification(loan_app, [], [], [crop_rec])
    ver_rec = DocumentVerification(
        loan_application_id=loan_app.id,
        overall_status=ver_summary["overall_status"],
        missing_documents_json=json.dumps(ver_summary["missing_documents"]),
        mismatches_json=json.dumps(ver_summary["mismatches"]),
        matched_fields_json=json.dumps(ver_summary["matched_fields"]),
        verification_report_text=ver_summary["verification_report_text"],
        confidence_score=ver_summary["confidence_score"],
        requires_human_review=ver_summary["requires_human_review"],
        verified_by="AI Pre-Check (Upload Pending)",
    )
    db.add(ver_rec)

    SMSNotificationService.send_event_notification(
        db=db,
        application=loan_app,
        event_type="APPLICATION_SUBMITTED",
        context={"amount": loan_app.requested_amount},
        language="en",
    )

    _record_audit(
        db=db,
        application_id_pk=loan_app.id,
        actor=current_user,
        action="APPLICATION_SUBMITTED",
        previous_status=None,
        new_status="Submitted",
        details={
            "application_id": app_code,
            "requested_amount": loan_app.requested_amount,
            "indicative_eligible_amount": calc["indicative_eligible_amount"],
        },
        ip_address=request.client.host if request.client else None,
    )

    db.commit()
    db.refresh(loan_app)

    return {
        "message": "Crop loan application submitted successfully.",
        "application": _serialize_application_summary(loan_app),
        "assessment": calc,
    }


@router.get("/applications")
def list_crop_loan_applications(
    status: Optional[str] = None,
    district: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(LoanApplication)
    if current_user.role == Role.FARMER:
        q = q.filter(LoanApplication.user_id == current_user.id)

    if status and status != "ALL":
        q = q.filter(LoanApplication.status == status)
    if district and district != "ALL":
        q = q.filter(LoanApplication.district.ilike(f"%{district}%"))
    if search:
        term = f"%{search.strip()}%"
        q = q.filter(
            (LoanApplication.application_id.ilike(term))
            | (LoanApplication.applicant_name.ilike(term))
            | (LoanApplication.village.ilike(term))
            | (LoanApplication.survey_number.ilike(term))
        )

    apps = q.order_by(LoanApplication.submitted_at.desc()).all()
    return [_serialize_application_summary(a) for a in apps]


@router.get("/applications/{application_id}")
def get_crop_loan_application_detail(
    application_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    _assert_can_access_application(current_user, app)

    latest_ver = app.verifications[-1] if app.verifications else None
    latest_assess = app.assessments[-1] if app.assessments else None
    latest_approval = app.approvals[-1] if app.approvals else None

    demo_txn = None
    if app.disbursement:
        demo_txn = (
            db.query(DemoTransaction)
            .filter(DemoTransaction.disbursement_id == app.disbursement.id)
            .first()
        )

    demo_account = (
        db.query(DemoBankAccount)
        .filter(DemoBankAccount.user_id == app.user_id)
        .first()
    )

    return {
        "application": _serialize_application_summary(app),
        "crop_details": [
            {
                "id": c.id,
                "crop_type": c.crop_type,
                "season": c.season,
                "cultivated_area_acres": c.cultivated_area_acres,
                "irrigation_type": c.irrigation_type,
                "irrigation_source": c.irrigation_source,
            }
            for c in app.crop_details
        ],
        "documents": [
            {
                "id": d.id,
                "document_type": d.document_type,
                "file_name": d.file_name,
                "content_type": d.content_type,
                "file_size_bytes": d.file_size_bytes,
                "upload_status": d.upload_status,
                "uploaded_at": d.uploaded_at.isoformat() if d.uploaded_at else None,
            }
            for d in app.documents
        ],
        "extraction_results": [
            {
                "id": e.id,
                "loan_document_id": e.loan_document_id,
                "ocr_engine": e.ocr_engine,
                "raw_text": e.raw_text,
                "extracted_name": e.extracted_name,
                "extracted_survey_no": e.extracted_survey_no,
                "extracted_land_area": e.extracted_land_area,
                "extracted_aadhaar_masked": e.extracted_aadhaar_masked,
                "extracted_account_masked": e.extracted_account_masked,
                "extracted_crop": e.extracted_crop,
                "confidence_score": e.confidence_score,
                "needs_human_review": e.needs_human_review,
                "review_reason": e.review_reason,
                "manually_corrected": e.manually_corrected,
                "corrected_by": e.corrected_by,
                "corrected_at": e.corrected_at.isoformat() if e.corrected_at else None,
            }
            for e in app.extraction_results
        ],
        "verification": {
            "id": latest_ver.id,
            "overall_status": latest_ver.overall_status,
            "missing_documents": json.loads(latest_ver.missing_documents_json or "[]"),
            "mismatches": json.loads(latest_ver.mismatches_json or "[]"),
            "matched_fields": json.loads(latest_ver.matched_fields_json or "[]"),
            "verification_report_text": latest_ver.verification_report_text,
            "confidence_score": latest_ver.confidence_score,
            "requires_human_review": latest_ver.requires_human_review,
            "verified_by": latest_ver.verified_by,
            "created_at": latest_ver.created_at.isoformat() if latest_ver.created_at else None,
        } if latest_ver else None,
        "assessment": {
            "id": latest_assess.id,
            "scale_of_finance_id": latest_assess.scale_of_finance_id,
            "district": latest_assess.district,
            "crop_type": latest_assess.crop_type,
            "cultivated_area_acres": latest_assess.cultivated_area_acres,
            "base_crop_finance": latest_assess.base_crop_finance,
            "irrigation_component": latest_assess.irrigation_component,
            "kcc_additional_component": latest_assess.kcc_additional_component,
            "existing_loan_deduction": latest_assess.existing_loan_deduction,
            "indicative_eligible_amount": latest_assess.indicative_eligible_amount,
            "requested_amount": latest_assess.requested_amount,
            "recommended_assessment_amount": latest_assess.recommended_assessment_amount,
            "rule_version": latest_assess.rule_version,
            "breakdown": json.loads(latest_assess.calculation_breakdown_json or "{}"),
            "assessed_by": latest_assess.assessed_by,
        } if latest_assess else None,
        "approvals": [
            {
                "id": ap.id,
                "officer_id": ap.officer_id,
                "officer_name": ap.officer_name,
                "officer_role": ap.officer_role,
                "decision": ap.decision,
                "recommended_amount": ap.recommended_amount,
                "sanctioned_amount": ap.sanctioned_amount,
                "interest_rate": ap.interest_rate,
                "repayment_period_months": ap.repayment_period_months,
                "repayment_conditions": ap.repayment_conditions,
                "approval_remarks": ap.approval_remarks,
                "has_sanction_letter": bool(ap.sanction_letter_path),
                "approved_at": ap.approved_at.isoformat() if ap.approved_at else None,
            }
            for ap in app.approvals
        ],
        "disbursement": {
            "disbursement_ref": app.disbursement.disbursement_ref,
            "sanctioned_amount": app.disbursement.sanctioned_amount,
            "disbursed_amount": app.disbursement.disbursed_amount,
            "status": app.disbursement.status,
            "is_simulated": app.disbursement.is_simulated,
            "disbursed_at": app.disbursement.disbursed_at.isoformat() if app.disbursement.disbursed_at else None,
            "transaction_id": demo_txn.transaction_id if demo_txn else None,
            "previous_balance": demo_txn.previous_balance if demo_txn else None,
            "new_balance": demo_txn.new_balance if demo_txn else None,
        } if app.disbursement else None,
        "farmer_demo_account": {
            "account_id": demo_account.account_id,
            "bank_name": demo_account.bank_name,
            "account_number_masked": demo_account.account_number_masked,
            "demo_balance": demo_account.demo_balance,
            "is_demo": demo_account.is_demo,
        } if demo_account else None,
        "notifications": [
            {
                "id": n.id,
                "event_type": n.event_type,
                "phone_masked": n.phone_masked,
                "message_en": n.message_en,
                "message_kn": n.message_kn,
                "delivery_mode": n.delivery_mode,
                "delivery_status": n.delivery_status,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in reversed(app.notifications)
        ],
        "audit_logs": [
            {
                "id": lg.id,
                "actor_email": lg.actor_email,
                "actor_role": lg.actor_role,
                "action": lg.action,
                "previous_status": lg.previous_status,
                "new_status": lg.new_status,
                "details": json.loads(lg.details_json or "{}"),
                "created_at": lg.created_at.isoformat() if lg.created_at else None,
            }
            for lg in reversed(app.audit_logs)
        ],
    }


# =====================================================================
# 2. DOCUMENT UPLOAD, OCR EXTRACTION & VERIFICATION
# =====================================================================

@router.post("/applications/{application_id}/documents")
async def upload_loan_document(
    application_id: str,
    document_type: str = Form(...),
    file: UploadFile = File(...),
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    _assert_can_access_application(current_user, app)

    if document_type not in ALLOWED_DOC_TYPE_KEYS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document_type '{document_type}'. Must be one of {sorted(ALLOWED_DOC_TYPE_KEYS)}.",
        )

    original_name = os.path.basename(file.filename or "document.pdf")
    safe_name = re.sub(r"[^A-Za-z0-9._\-]", "_", original_name)
    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type '{ext}'. Allowed formats: PDF, PNG, JPG, JPEG.",
        )

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="File exceeds 5 MB maximum upload limit.")

    app_dir = os.path.join(LOAN_DOCS_STORAGE_DIR, app.application_id)
    os.makedirs(app_dir, exist_ok=True)
    unique_prefix = uuid.uuid4().hex[:8]
    stored_path = os.path.join(app_dir, f"{document_type}_{unique_prefix}_{safe_name}")
    with open(stored_path, "wb") as f:
        f.write(content)

    doc_rec = LoanDocument(
        loan_application_id=app.id,
        document_type=document_type,
        file_name=safe_name,
        stored_path=stored_path,
        content_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content),
        upload_status="UPLOADED",
        uploaded_by=current_user.id,
    )
    db.add(doc_rec)
    db.flush()

    # Run OCR Extraction immediately
    ocr_res = DocumentOCRService.process_document(stored_path, document_type)
    ext_rec = DocumentExtractionResult(
        loan_document_id=doc_rec.id,
        loan_application_id=app.id,
        ocr_engine=ocr_res["ocr_engine"],
        raw_text=ocr_res["raw_text"],
        extracted_name=ocr_res["extracted_name"],
        extracted_survey_no=ocr_res["extracted_survey_no"],
        extracted_land_area=ocr_res["extracted_land_area"],
        extracted_aadhaar_masked=ocr_res["extracted_aadhaar_masked"],
        extracted_account_masked=ocr_res["extracted_account_masked"],
        extracted_crop=ocr_res["extracted_crop"],
        extracted_json=ocr_res["extracted_json"],
        confidence_score=ocr_res["confidence_score"],
        needs_human_review=ocr_res["needs_human_review"],
        review_reason=ocr_res["review_reason"],
    )
    db.add(ext_rec)
    db.flush()

    # Refresh cross-document verification report
    all_docs = db.query(LoanDocument).filter(LoanDocument.loan_application_id == app.id).all()
    all_exts = db.query(DocumentExtractionResult).filter(DocumentExtractionResult.loan_application_id == app.id).all()
    crops = db.query(CropDetail).filter(CropDetail.loan_application_id == app.id).all()
    ver_summary = run_application_verification(app, all_docs, all_exts, crops)

    ver_rec = DocumentVerification(
        loan_application_id=app.id,
        overall_status=ver_summary["overall_status"],
        missing_documents_json=json.dumps(ver_summary["missing_documents"]),
        mismatches_json=json.dumps(ver_summary["mismatches"]),
        matched_fields_json=json.dumps(ver_summary["matched_fields"]),
        verification_report_text=ver_summary["verification_report_text"],
        confidence_score=ver_summary["confidence_score"],
        requires_human_review=ver_summary["requires_human_review"],
        verified_by="AI OCR Document Intelligence (Advisory)",
    )
    db.add(ver_rec)

    prev_status = app.status
    if app.status == "Documents Required" and not ver_summary["missing_documents"]:
        app.status = "Under Verification"

    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action="DOCUMENT_UPLOADED_AND_OCR",
        previous_status=prev_status,
        new_status=app.status,
        details={
            "document_type": document_type,
            "file_name": safe_name,
            "ocr_engine": ocr_res["ocr_engine"],
            "confidence_score": ocr_res["confidence_score"],
            "needs_human_review": ocr_res["needs_human_review"],
        },
        ip_address=request.client.host if request and request.client else None,
    )

    db.commit()
    return {
        "message": "Document uploaded and OCR extraction completed.",
        "document_id": doc_rec.id,
        "extraction": {
            "id": ext_rec.id,
            "ocr_engine": ext_rec.ocr_engine,
            "extracted_name": ext_rec.extracted_name,
            "extracted_survey_no": ext_rec.extracted_survey_no,
            "extracted_land_area": ext_rec.extracted_land_area,
            "extracted_aadhaar_masked": ext_rec.extracted_aadhaar_masked,
            "extracted_account_masked": ext_rec.extracted_account_masked,
            "extracted_crop": ext_rec.extracted_crop,
            "confidence_score": ext_rec.confidence_score,
            "needs_human_review": ext_rec.needs_human_review,
            "review_reason": ext_rec.review_reason,
        },
        "verification": ver_summary,
    }


@router.get("/documents/{document_id}/preview")
def preview_loan_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(LoanDocument).filter(LoanDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    app = db.query(LoanApplication).filter(LoanApplication.id == doc.loan_application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Parent loan application not found.")
    _assert_can_access_application(current_user, app)

    if not os.path.exists(doc.stored_path):
        raise HTTPException(status_code=404, detail="Stored file not found on disk.")
    return FileResponse(doc.stored_path, filename=doc.file_name, media_type=doc.content_type or "application/octet-stream")


@router.post("/applications/{application_id}/verify-ocr")
def run_verification_for_application(
    application_id: str,
    notify_if_missing: bool = Query(default=False),
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(STAFF_AND_OFFICERS)),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")

    all_docs = db.query(LoanDocument).filter(LoanDocument.loan_application_id == app.id).all()
    all_exts = db.query(DocumentExtractionResult).filter(DocumentExtractionResult.loan_application_id == app.id).all()
    crops = db.query(CropDetail).filter(CropDetail.loan_application_id == app.id).all()

    ver_summary = run_application_verification(app, all_docs, all_exts, crops)
    ver_rec = DocumentVerification(
        loan_application_id=app.id,
        overall_status=ver_summary["overall_status"],
        missing_documents_json=json.dumps(ver_summary["missing_documents"]),
        mismatches_json=json.dumps(ver_summary["mismatches"]),
        matched_fields_json=json.dumps(ver_summary["matched_fields"]),
        verification_report_text=ver_summary["verification_report_text"],
        confidence_score=ver_summary["confidence_score"],
        requires_human_review=ver_summary["requires_human_review"],
        verified_by=current_user.full_name,
        verified_at=datetime.datetime.utcnow(),
    )
    db.add(ver_rec)

    if notify_if_missing and ver_summary["missing_documents"]:
        missing_str = ", ".join(m["label"] for m in ver_summary["missing_documents"])
        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="DOCUMENTS_MISSING",
            context={"details": missing_str},
            language="en",
        )

    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action="AI_VERIFICATION_REPORT_GENERATED",
        previous_status=app.status,
        new_status=app.status,
        details={
            "overall_status": ver_summary["overall_status"],
            "missing_count": len(ver_summary["missing_documents"]),
            "mismatch_count": len(ver_summary["mismatches"]),
        },
        ip_address=request.client.host if request and request.client else None,
    )
    db.commit()
    return ver_summary


@router.put("/extractions/{extraction_id}/correct")
def correct_ocr_extraction(
    extraction_id: int,
    req: OCRCorrectionRequest,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(STAFF_AND_OFFICERS)),
):
    ext = db.query(DocumentExtractionResult).filter(DocumentExtractionResult.id == extraction_id).first()
    if not ext:
        raise HTTPException(status_code=404, detail="OCR extraction record not found.")

    app = db.query(LoanApplication).filter(LoanApplication.id == ext.loan_application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Loan application not found.")

    if req.extracted_name is not None:
        ext.extracted_name = req.extracted_name.strip() or None
    if req.extracted_survey_no is not None:
        ext.extracted_survey_no = req.extracted_survey_no.strip() or None
    if req.extracted_land_area is not None:
        ext.extracted_land_area = float(req.extracted_land_area)
    if req.extracted_crop is not None:
        ext.extracted_crop = req.extracted_crop.strip() or None
    if req.extracted_account_masked is not None:
        ext.extracted_account_masked = mask_bank_account(req.extracted_account_masked)

    ext.manually_corrected = True
    ext.corrected_by = current_user.full_name
    ext.corrected_at = datetime.datetime.utcnow()
    ext.needs_human_review = False
    ext.confidence_score = 1.0
    ext.review_reason = req.review_reason or f"Manually verified and corrected by {current_user.full_name}."

    db.flush()

    all_docs = db.query(LoanDocument).filter(LoanDocument.loan_application_id == app.id).all()
    all_exts = db.query(DocumentExtractionResult).filter(DocumentExtractionResult.loan_application_id == app.id).all()
    crops = db.query(CropDetail).filter(CropDetail.loan_application_id == app.id).all()
    ver_summary = run_application_verification(app, all_docs, all_exts, crops)

    ver_rec = DocumentVerification(
        loan_application_id=app.id,
        overall_status=ver_summary["overall_status"],
        missing_documents_json=json.dumps(ver_summary["missing_documents"]),
        mismatches_json=json.dumps(ver_summary["mismatches"]),
        matched_fields_json=json.dumps(ver_summary["matched_fields"]),
        verification_report_text=ver_summary["verification_report_text"],
        confidence_score=ver_summary["confidence_score"],
        requires_human_review=ver_summary["requires_human_review"],
        verified_by=current_user.full_name,
        verified_at=datetime.datetime.utcnow(),
    )
    db.add(ver_rec)

    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action="OCR_MANUALLY_CORRECTED",
        previous_status=app.status,
        new_status=app.status,
        details={"extraction_id": extraction_id, "verification_status": ver_summary["overall_status"]},
        ip_address=request.client.host if request and request.client else None,
    )
    db.commit()
    return {"message": "OCR fields corrected and verification refreshed.", "verification": ver_summary}


# =====================================================================
# 3. ELIGIBILITY CALCULATOR & SCALE OF FINANCE RULES
# =====================================================================

@router.post("/applications/{application_id}/recalculate")
def recalculate_application_eligibility(
    application_id: str,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    _assert_can_access_application(current_user, app)

    crop = app.crop_details[0] if app.crop_details else None
    calc = CropLoanCalculator.calculate_eligibility(
        db=db,
        district=app.district,
        crop_type=crop.crop_type if crop else "Paddy",
        cultivated_area_acres=crop.cultivated_area_acres if crop else app.land_area_acres,
        irrigation_type=crop.irrigation_type if crop else "Irrigated",
        existing_loan_amount=app.existing_loan_amount,
        requested_amount=app.requested_amount,
        season=crop.season if crop else "Kharif",
    )

    app.indicative_eligible_amount = calc["indicative_eligible_amount"]
    app.recommended_amount = calc["recommended_assessment_amount"]

    assessment = LoanAssessment(
        loan_application_id=app.id,
        scale_of_finance_id=calc["scale_of_finance_id"],
        district=app.district,
        crop_type=crop.crop_type if crop else "Paddy",
        cultivated_area_acres=crop.cultivated_area_acres if crop else app.land_area_acres,
        base_crop_finance=calc["base_crop_finance"],
        irrigation_component=calc["irrigation_component"],
        kcc_additional_component=calc["kcc_additional_component"],
        existing_loan_deduction=calc["existing_loan_deduction"],
        indicative_eligible_amount=calc["indicative_eligible_amount"],
        requested_amount=app.requested_amount,
        recommended_assessment_amount=calc["recommended_assessment_amount"],
        rule_version=calc["rule_version"],
        calculation_breakdown_json=calc.get("breakdown_json") or json.dumps(calc["breakdown"]),
        assessed_by=current_user.full_name,
    )
    db.add(assessment)
    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action="ELIGIBILITY_RECALCULATED",
        previous_status=app.status,
        new_status=app.status,
        details={"recommended_amount": calc["recommended_assessment_amount"], "rule_version": calc["rule_version"]},
        ip_address=request.client.host if request and request.client else None,
    )
    db.commit()
    return calc


@router.get("/scale-of-finance")
def list_scale_of_finance_rules(
    district: Optional[str] = None,
    crop_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(ScaleOfFinance)
    if district:
        q = q.filter(ScaleOfFinance.district.ilike(f"%{district}%"))
    if crop_type:
        q = q.filter(ScaleOfFinance.crop_type.ilike(f"%{crop_type}%"))
    rules = q.order_by(ScaleOfFinance.district.asc(), ScaleOfFinance.crop_type.asc(), ScaleOfFinance.effective_from.desc()).all()
    return [
        {
            "id": r.id,
            "district": r.district,
            "crop_type": r.crop_type,
            "season": r.season,
            "base_amount_per_acre": r.base_amount_per_acre,
            "irrigation_bonus_percent": r.irrigation_bonus_percent,
            "kcc_input_component_percent": r.kcc_input_component_percent,
            "contingency_percent": r.contingency_percent,
            "max_acreage_cap": r.max_acreage_cap,
            "rule_version": r.rule_version,
            "effective_from": r.effective_from,
            "effective_to": r.effective_to,
            "source_reference": r.source_reference,
            "is_active": r.is_active,
            "created_by": r.created_by,
        }
        for r in rules
    ]


@router.post("/scale-of-finance")
def create_scale_of_finance_rule(
    req: ScaleOfFinanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(AUTHORIZED_APPROVERS)),
):
    rule = ScaleOfFinance(
        district=req.district.strip(),
        crop_type=req.crop_type.strip(),
        season=req.season.strip(),
        base_amount_per_acre=req.base_amount_per_acre,
        irrigation_bonus_percent=req.irrigation_bonus_percent,
        kcc_input_component_percent=req.kcc_input_component_percent,
        contingency_percent=req.contingency_percent,
        max_acreage_cap=req.max_acreage_cap,
        rule_version=req.rule_version.strip(),
        effective_from=req.effective_from,
        effective_to=req.effective_to,
        source_reference=req.source_reference.strip(),
        is_active=req.is_active,
        created_by=current_user.full_name,
    )
    db.add(rule)
    db.commit()
    db.refresh(rule)
    return {"message": "Scale of Finance rule configured.", "id": rule.id, "rule_version": rule.rule_version}


@router.put("/scale-of-finance/{rule_id}")
def update_scale_of_finance_rule(
    rule_id: int,
    req: ScaleOfFinanceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(AUTHORIZED_APPROVERS)),
):
    rule = db.query(ScaleOfFinance).filter(ScaleOfFinance.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Scale of Finance rule not found.")
    rule.district = req.district.strip()
    rule.crop_type = req.crop_type.strip()
    rule.season = req.season.strip()
    rule.base_amount_per_acre = req.base_amount_per_acre
    rule.irrigation_bonus_percent = req.irrigation_bonus_percent
    rule.kcc_input_component_percent = req.kcc_input_component_percent
    rule.contingency_percent = req.contingency_percent
    rule.max_acreage_cap = req.max_acreage_cap
    rule.rule_version = req.rule_version.strip()
    rule.effective_from = req.effective_from
    rule.effective_to = req.effective_to
    rule.source_reference = req.source_reference.strip()
    rule.is_active = req.is_active
    db.commit()
    return {"message": "Scale of Finance rule updated.", "id": rule.id}


# =====================================================================
# 4. STAFF VERIFICATION DASHBOARD ACTIONS
# =====================================================================

@router.put("/applications/{application_id}/staff-review")
def staff_review_application(
    application_id: str,
    req: StaffReviewRequest,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(STAFF_AND_OFFICERS)),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    if app.status in {"Approved", "Disbursed"}:
        raise HTTPException(status_code=400, detail=f"Cannot modify verification status once loan is '{app.status}'.")

    if req.status not in STAFF_REVIEW_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Staff verification status must be one of {sorted(STAFF_REVIEW_STATUSES)}. Final Approval requires an Authorized Officer.",
        )

    prev_status = app.status
    app.status = req.status
    if req.field_verification_status:
        app.field_verification_status = req.field_verification_status
        if req.field_verification_status in {"Verified", "Issue Found"}:
            app.field_verified_by = current_user.full_name
            app.field_verified_at = datetime.datetime.utcnow()
    if req.field_verification_notes is not None:
        app.field_verification_notes = req.field_verification_notes
    if req.staff_remarks is not None:
        app.staff_remarks = req.staff_remarks

    # Send SMS lifecycle notification
    if req.status == "Documents Required":
        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="DOCUMENTS_MISSING",
            context={"details": req.staff_remarks or "Please upload clear required documents."},
            language="en",
        )
    elif req.status == "Under Verification":
        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="UNDER_VERIFICATION",
            language="en",
        )
    elif req.status == "Rejected":
        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="LOAN_REJECTED",
            context={"details": req.staff_remarks or "Rejected during verification."},
            language="en",
        )

    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action="STAFF_VERIFICATION_UPDATED",
        previous_status=prev_status,
        new_status=app.status,
        details={
            "field_verification_status": app.field_verification_status,
            "staff_remarks": req.staff_remarks,
        },
        ip_address=request.client.host if request and request.client else None,
    )
    db.commit()
    return {"message": f"Application updated to '{app.status}'.", "application": _serialize_application_summary(app)}


# =====================================================================
# 5. AUTHORIZED LOAN APPROVAL & SANCTION LETTER PDF
# =====================================================================

@router.post("/applications/{application_id}/decision")
def authorized_officer_decision(
    application_id: str,
    req: ManagerDecisionRequest,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(AUTHORIZED_APPROVERS)),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    if app.status == "Disbursed":
        raise HTTPException(status_code=400, detail="Disbursed loan cannot be re-decided.")

    decision = req.decision.strip().upper()
    if decision not in {"APPROVED", "REJECTED"}:
        raise HTTPException(status_code=400, detail="Decision must be 'APPROVED' or 'REJECTED'.")

    if decision == "APPROVED" and req.sanctioned_amount <= 0:
        raise HTTPException(status_code=400, detail="Sanctioned amount must be greater than zero for approval.")
    if decision == "APPROVED":
        max_sanction_cap = round(float(app.land_area_acres or 0.0) * 100000.0, 2)
        if float(req.sanctioned_amount) > max_sanction_cap:
            raise HTTPException(
                status_code=400,
                detail=f"Sanctioned amount cannot exceed ₹1,00,000 per acre (max ₹{max_sanction_cap:,.2f} for {app.land_area_acres} acres).",
            )

    prev_status = app.status
    sanctioned_amt = round(float(req.sanctioned_amount), 2) if decision == "APPROVED" else 0.0

    approval = LoanApproval(
        loan_application_id=app.id,
        officer_id=current_user.id,
        officer_name=current_user.full_name,
        officer_role=current_user.role,
        decision=decision,
        recommended_amount=app.recommended_amount,
        sanctioned_amount=sanctioned_amt,
        interest_rate=req.interest_rate,
        repayment_period_months=req.repayment_period_months,
        repayment_conditions=req.repayment_conditions,
        approval_remarks=req.approval_remarks,
        approved_at=datetime.datetime.utcnow(),
    )
    db.add(approval)
    db.flush()

    if decision == "APPROVED":
        app.status = "Approved"
        app.sanctioned_amount = sanctioned_amt
        # Keep disbursed_amount separate (0.0 until actual disbursement!)
        soc = db.query(Society).filter(Society.society_id == app.society_id).first()
        crop = app.crop_details[0] if app.crop_details else None
        pdf_path = generate_sanction_letter_pdf(
            application=app,
            approval=approval,
            society_name=soc.name if soc else "Primary Agricultural Credit Co-operative Society",
            crop_type=crop.crop_type if crop else "Crop",
            cultivated_area=crop.cultivated_area_acres if crop else app.land_area_acres,
        )
        approval.sanction_letter_path = pdf_path

        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="LOAN_APPROVED",
            context={"amount": sanctioned_amt, "rate": f"{req.interest_rate:.2f}"},
            language="en",
        )
    else:
        app.status = "Rejected"
        app.sanctioned_amount = 0.0
        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="LOAN_REJECTED",
            context={"details": req.approval_remarks or "Rejected by Authorized Officer."},
            language="en",
        )

    _record_audit(
        db=db,
        application_id_pk=app.id,
        actor=current_user,
        action=f"OFFICER_LOAN_{decision}",
        previous_status=prev_status,
        new_status=app.status,
        details={
            "officer_id": current_user.id,
            "sanctioned_amount": sanctioned_amt,
            "interest_rate": req.interest_rate,
            "remarks": req.approval_remarks,
        },
        ip_address=request.client.host if request and request.client else None,
    )
    db.commit()
    return {
        "message": f"Loan application {decision.lower()} by authorized officer.",
        "application": _serialize_application_summary(app),
        "sanction_letter_ready": bool(approval.sanction_letter_path),
    }


@router.get("/applications/{application_id}/sanction-letter")
def download_sanction_letter(
    application_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")
    _assert_can_access_application(current_user, app)

    approval = (
        db.query(LoanApproval)
        .filter(LoanApproval.loan_application_id == app.id, LoanApproval.decision == "APPROVED")
        .order_by(LoanApproval.id.desc())
        .first()
    )
    if not approval:
        raise HTTPException(status_code=404, detail="Sanction letter is only available for approved crop loans.")

    if not approval.sanction_letter_path or not os.path.exists(approval.sanction_letter_path):
        soc = db.query(Society).filter(Society.society_id == app.society_id).first()
        crop = app.crop_details[0] if app.crop_details else None
        approval.sanction_letter_path = generate_sanction_letter_pdf(
            application=app,
            approval=approval,
            society_name=soc.name if soc else "Primary Agricultural Credit Co-operative Society",
            crop_type=crop.crop_type if crop else "Crop",
            cultivated_area=crop.cultivated_area_acres if crop else app.land_area_acres,
        )
        db.commit()

    return FileResponse(
        approval.sanction_letter_path,
        media_type="application/pdf",
        filename=f"Sanction_Letter_{app.application_id}.pdf",
    )


# =====================================================================
# 6. SIMULATED BANKING & LOAN DISBURSEMENT (DEMO / SIMULATION ONLY)
# =====================================================================

def _serialize_demo_account(acct: DemoBankAccount, db: Session) -> Dict[str, Any]:
    txns = (
        db.query(DemoTransaction)
        .filter(DemoTransaction.demo_bank_account_id == acct.id)
        .order_by(DemoTransaction.created_at.desc(), DemoTransaction.id.desc())
        .all()
    )
    app_lookup = {
        a.id: a.application_id
        for a in db.query(LoanApplication).filter(LoanApplication.user_id == acct.user_id).all()
    }
    return {
        "module_label": "DEMO / SIMULATION BANKING MODULE (ACADEMIC MCA DEMONSTRATION ONLY)",
        "is_demo": acct.is_demo,
        "account_id": acct.account_id,
        "user_id": acct.user_id,
        "account_holder_name": acct.account_holder_name,
        "bank_name": acct.bank_name,
        "ifsc_code": acct.ifsc_code,
        "account_number_masked": acct.account_number_masked,
        "demo_balance": round(float(acct.demo_balance), 2),
        "created_at": acct.created_at.isoformat() if acct.created_at else None,
        "transactions": [
            {
                "transaction_id": t.transaction_id,
                "loan_application_id": app_lookup.get(t.loan_application_id),
                "transaction_type": t.transaction_type,
                "amount": t.amount,
                "previous_balance": t.previous_balance,
                "new_balance": t.new_balance,
                "description": t.description,
                "is_simulated": t.is_simulated,
                "has_receipt": True,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in txns
        ],
    }


@router.get("/demo-bank/account")
def get_my_demo_bank_account(
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_user_id = current_user.id
    if user_id and user_id != current_user.id:
        if current_user.role not in STAFF_AND_OFFICERS:
            raise HTTPException(status_code=403, detail="Cannot view another farmer's demo bank account.")
        target_user_id = user_id

    acct = db.query(DemoBankAccount).filter(DemoBankAccount.user_id == target_user_id).first()
    if not acct:
        return {"has_account": False, "module_label": "DEMO / SIMULATION BANKING MODULE", "account": None}
    return {"has_account": True, "module_label": "DEMO / SIMULATION BANKING MODULE", "account": _serialize_demo_account(acct, db)}


@router.post("/demo-bank/account")
def create_demo_bank_account(
    req: DemoBankAccountCreate,
    target_user_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    uid = current_user.id
    target_user = current_user
    if target_user_id and target_user_id != current_user.id:
        if current_user.role not in STAFF_AND_OFFICERS:
            raise HTTPException(status_code=403, detail="Only staff/officers can open demo accounts for other users.")
        target_user = db.query(User).filter(User.id == target_user_id).first()
        if not target_user:
            raise HTTPException(status_code=404, detail="Target user not found.")
        uid = target_user.id

    existing = db.query(DemoBankAccount).filter(DemoBankAccount.user_id == uid).first()
    if existing:
        return {
            "message": "Demo bank account already exists.",
            "account": _serialize_demo_account(existing, db),
        }

    linked_member = db.query(Member).filter(Member.user_id == uid).first()
    last4 = str(1000 + (uid * 731) % 8999)
    acct_code = f"DEMO-ACCT-{uuid.uuid4().hex[:6].upper()}"
    acct = DemoBankAccount(
        account_id=acct_code,
        user_id=uid,
        member_id=linked_member.member_id if linked_member else None,
        account_holder_name=(req.account_holder_name or target_user.full_name).strip(),
        bank_name="Karnataka Cooperative Demo Bank (SIMULATION)",
        ifsc_code="DEMO0001001",
        account_number_masked=f"XXXXXX{last4}",
        account_number_last4=last4,
        demo_balance=round(float(req.initial_demo_balance), 2),
        is_demo=True,
    )
    db.add(acct)
    db.commit()
    db.refresh(acct)
    return {
        "message": "Fictional DEMO bank account created for simulation purposes only.",
        "account": _serialize_demo_account(acct, db),
    }


@router.post("/applications/{application_id}/disburse")
def initiate_simulated_disbursement(
    application_id: str,
    request: Request = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN, Role.COMPLIANCE_OFFICER])),
):
    app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Crop loan application not found.")

    if app.status == "Disbursed":
        raise HTTPException(status_code=409, detail="Duplicate disbursement blocked: this loan has already been disbursed.")
    if app.status not in {"Approved", "Disbursement Pending"}:
        raise HTTPException(
            status_code=400,
            detail=f"Loan cannot be disbursed in status '{app.status}'. Authorized Officer approval is required first.",
        )
    if app.sanctioned_amount <= 0:
        raise HTTPException(status_code=400, detail="Sanctioned amount must be greater than zero before disbursement.")

    existing_disb = db.query(LoanDisbursement).filter(LoanDisbursement.loan_application_id == app.id).first()
    if existing_disb:
        raise HTTPException(status_code=409, detail="Duplicate disbursement prevented: disbursement record already exists.")

    demo_acct = db.query(DemoBankAccount).filter(DemoBankAccount.user_id == app.user_id).first()
    if not demo_acct:
        raise HTTPException(
            status_code=400,
            detail="Farmer has no Demo Bank Account yet. Create a Demo Bank Account before initiating simulated disbursement.",
        )

    prev_status = app.status
    prev_balance = round(float(demo_acct.demo_balance), 2)
    credit_amount = round(float(app.sanctioned_amount), 2)
    new_balance = round(prev_balance + credit_amount, 2)

    disb_ref = f"SIM-DISB-{uuid.uuid4().hex[:8].upper()}"
    txn_id = f"SIM-TXN-{uuid.uuid4().hex[:8].upper()}"

    try:
        disb = LoanDisbursement(
            loan_application_id=app.id,
            demo_bank_account_id=demo_acct.id,
            disbursement_ref=disb_ref,
            sanctioned_amount=credit_amount,
            disbursed_amount=credit_amount,
            initiated_by=current_user.id,
            status="DISBURSED",
            is_simulated=True,
        )
        db.add(disb)
        db.flush()

        demo_acct.demo_balance = new_balance
        txn = DemoTransaction(
            transaction_id=txn_id,
            demo_bank_account_id=demo_acct.id,
            loan_application_id=app.id,
            disbursement_id=disb.id,
            transaction_type="SIMULATED_LOAN_CREDIT",
            amount=credit_amount,
            previous_balance=prev_balance,
            new_balance=new_balance,
            description=f"SIMULATED Crop Loan Disbursement for {app.application_id} (NOT an actual bank transfer)",
            is_simulated=True,
        )
        db.add(txn)
        db.flush()

        txn.receipt_path = generate_demo_transaction_receipt_pdf(txn, demo_acct, app)

        app.status = "Disbursed"
        app.disbursed_amount = credit_amount
        app.outstanding_balance = credit_amount

        SMSNotificationService.send_event_notification(
            db=db,
            application=app,
            event_type="LOAN_DISBURSED",
            context={
                "amount": credit_amount,
                "account": demo_acct.account_number_masked,
                "txn_id": txn_id,
            },
            language="en",
        )

        _record_audit(
            db=db,
            application_id_pk=app.id,
            actor=current_user,
            action="SIMULATED_LOAN_DISBURSED",
            previous_status=prev_status,
            new_status="Disbursed",
            details={
                "disbursement_ref": disb_ref,
                "transaction_id": txn_id,
                "previous_demo_balance": prev_balance,
                "simulated_credit": credit_amount,
                "new_demo_balance": new_balance,
                "is_simulated": True,
            },
            ip_address=request.client.host if request and request.client else None,
        )
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Duplicate disbursement blocked by unique transaction constraint.")

    return {
        "message": "Simulated loan disbursement completed (DEMO / SIMULATION ONLY).",
        "is_simulated": True,
        "disbursement_ref": disb_ref,
        "transaction_id": txn_id,
        "account_number_masked": demo_acct.account_number_masked,
        "previous_demo_balance": prev_balance,
        "simulated_loan_credit": credit_amount,
        "new_demo_balance": new_balance,
        "application": _serialize_application_summary(app),
    }


@router.get("/demo-bank/transactions/{transaction_id}/receipt")
def download_demo_transaction_receipt(
    transaction_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    txn = db.query(DemoTransaction).filter(DemoTransaction.transaction_id == transaction_id).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Demo transaction not found.")
    acct = db.query(DemoBankAccount).filter(DemoBankAccount.id == txn.demo_bank_account_id).first()
    if not acct:
        raise HTTPException(status_code=404, detail="Demo bank account not found.")
    if current_user.role == Role.FARMER and acct.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied.")

    app = (
        db.query(LoanApplication).filter(LoanApplication.id == txn.loan_application_id).first()
        if txn.loan_application_id
        else None
    )
    if not txn.receipt_path or not os.path.exists(txn.receipt_path):
        txn.receipt_path = generate_demo_transaction_receipt_pdf(txn, acct, app)
        db.commit()

    return FileResponse(
        txn.receipt_path,
        media_type="application/pdf",
        filename=f"DEMO_Receipt_{txn.transaction_id}.pdf",
    )


# =====================================================================
# 7. SMS NOTIFICATIONS, ASSISTANT & ADMIN ANALYTICS
# =====================================================================

@router.get("/notifications")
def list_crop_loan_notifications(
    application_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(LoanNotification)
    if current_user.role == Role.FARMER:
        q = q.filter(LoanNotification.user_id == current_user.id)
    if application_id:
        app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id).first()
        if app:
            q = q.filter(LoanNotification.loan_application_id == app.id)

    notifs = q.order_by(LoanNotification.created_at.desc(), LoanNotification.id.desc()).limit(50).all()
    app_map = {a.id: a.application_id for a in db.query(LoanApplication).all()}
    return [
        {
            "id": n.id,
            "application_id": app_map.get(n.loan_application_id),
            "phone_masked": n.phone_masked,
            "event_type": n.event_type,
            "language": n.language,
            "message_en": n.message_en,
            "message_kn": n.message_kn,
            "delivery_mode": n.delivery_mode,
            "delivery_status": n.delivery_status,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in notifs
    ]


@router.post("/assistant")
def crop_loan_ai_assistant(
    req: LoanAssistantRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return LoanChatbotService.answer_question(
        db=db,
        user=current_user,
        question=req.question,
        language=req.language,
        application_id=req.application_id,
    )


@router.get("/analytics")
def crop_loan_analytics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(STAFF_AND_OFFICERS)),
):
    apps = db.query(LoanApplication).all()

    total_applications = len(apps)
    pending_statuses = {
        "Submitted",
        "Under Verification",
        "Documents Required",
        "Field Verification Pending",
        "Recommended for Approval",
    }
    approved_statuses = {"Approved", "Disbursement Pending", "Disbursed"}

    pending_count = sum(1 for a in apps if a.status in pending_statuses)
    approved_count = sum(1 for a in apps if a.status in approved_statuses)
    rejected_count = sum(1 for a in apps if a.status == "Rejected")
    disbursed_count = sum(1 for a in apps if a.status == "Disbursed")

    total_requested = round(sum(float(a.requested_amount or 0) for a in apps), 2)
    total_sanctioned = round(sum(float(a.sanctioned_amount or 0) for a in apps if a.status in approved_statuses), 2)
    total_disbursed = round(sum(float(a.disbursed_amount or 0) for a in apps if a.status == "Disbursed"), 2)

    status_counts: Dict[str, int] = {}
    crop_stats_map: Dict[str, Dict[str, Any]] = {}
    district_stats_map: Dict[str, Dict[str, Any]] = {}
    monthly_stats_map: Dict[str, Dict[str, Any]] = {}

    for a in apps:
        status_counts[a.status] = status_counts.get(a.status, 0) + 1

        crop_name = a.crop_details[0].crop_type if a.crop_details else "Other"
        if crop_name not in crop_stats_map:
            crop_stats_map[crop_name] = {
                "crop": crop_name,
                "applications": 0,
                "requested_amount": 0.0,
                "sanctioned_amount": 0.0,
            }
        crop_stats_map[crop_name]["applications"] += 1
        crop_stats_map[crop_name]["requested_amount"] += float(a.requested_amount or 0)
        if a.status in approved_statuses:
            crop_stats_map[crop_name]["sanctioned_amount"] += float(a.sanctioned_amount or 0)

        dist = a.district or "Unknown"
        if dist not in district_stats_map:
            district_stats_map[dist] = {
                "district": dist,
                "applications": 0,
                "sanctioned_amount": 0.0,
                "disbursed_amount": 0.0,
            }
        district_stats_map[dist]["applications"] += 1
        if a.status in approved_statuses:
            district_stats_map[dist]["sanctioned_amount"] += float(a.sanctioned_amount or 0)
        if a.status == "Disbursed":
            district_stats_map[dist]["disbursed_amount"] += float(a.disbursed_amount or 0)

        month_key = a.submitted_at.strftime("%Y-%m") if a.submitted_at else datetime.datetime.utcnow().strftime("%Y-%m")
        if month_key not in monthly_stats_map:
            monthly_stats_map[month_key] = {
                "month": month_key,
                "applications": 0,
                "approved": 0,
                "sanctioned_amount": 0.0,
            }
        monthly_stats_map[month_key]["applications"] += 1
        if a.status in approved_statuses:
            monthly_stats_map[month_key]["approved"] += 1
            monthly_stats_map[month_key]["sanctioned_amount"] += float(a.sanctioned_amount or 0)

    return {
        "summary": {
            "total_applications": total_applications,
            "pending_applications": pending_count,
            "approved_applications": approved_count,
            "rejected_applications": rejected_count,
            "disbursed_applications": disbursed_count,
            "total_requested_amount": total_requested,
            "total_sanctioned_amount": total_sanctioned,
            "total_disbursed_amount": total_disbursed,
        },
        "status_breakdown": [{"status": k, "count": v} for k, v in status_counts.items()],
        "crop_wise_stats": sorted(crop_stats_map.values(), key=lambda x: x["applications"], reverse=True),
        "district_wise_stats": sorted(district_stats_map.values(), key=lambda x: x["applications"], reverse=True),
        "monthly_stats": sorted(monthly_stats_map.values(), key=lambda x: x["month"]),
    }
