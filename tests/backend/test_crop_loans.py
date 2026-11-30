import io
import uuid
import pymupdf
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def _auth_headers(email: str, password: str = "Demo@123") -> dict:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    return {"Authorization": f"Bearer {res.json()['access_token']}"}


def _make_pdf_bytes(text_lines: list[str]) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    y = 72
    for line in text_lines:
        page.insert_text((72, y), line, fontsize=11)
        y += 20
    data = doc.tobytes()
    doc.close()
    return data


def test_full_crop_loan_workflow_and_demo_disbursement():
    # 1. Sign up a fresh farmer so the ₹5,000 + ₹85,000 = ₹90,000 balance math is isolated and exact
    suffix = uuid.uuid4().hex[:6]
    farmer_email = f"loan.farmer.{suffix}@example.com"
    signup_res = client.post(
        "/api/auth/signup",
        json={
            "full_name": "Ramesh Gowda",
            "email": farmer_email,
            "password": "FarmerPass@123",
            "society_id": "SOC001",
            "village": "Mandya Rural",
            "phone": "9845123456",
            "land_acres": 4.0,
            "primary_crop": "Paddy",
            "preferred_language": "Kannada",
        },
    )
    assert signup_res.status_code in (200, 201), signup_res.text
    farmer_headers = {"Authorization": f"Bearer {signup_res.json()['access_token']}"}
    staff_headers = _auth_headers("staff@example.com")
    admin_headers = _auth_headers("admin@example.com")
    officer_headers = _auth_headers("compliance@example.com")

    # 2. Farmer applies for a new crop loan
    app_res = client.post(
        "/api/crop-loans/applications",
        headers=farmer_headers,
        json={
            "applicant_name": "Ramesh Gowda",
            "phone": "9845123456",
            "aadhaar_number": "123456789012",
            "society_id": "SOC001",
            "district": "Mandya",
            "taluk": "Srirangapatna",
            "village": "Mandya Rural",
            "survey_number": "99/1A",
            "land_area_acres": 4.0,
            "crop_type": "Paddy",
            "season": "Kharif",
            "cultivated_area_acres": 3.5,
            "irrigation_type": "Irrigated",
            "existing_loan_amount": 10000.0,
            "requested_amount": 85000.0,
            "preferred_language": "kn",
        },
    )
    assert app_res.status_code == 200, app_res.text
    app_data = app_res.json()["application"]
    app_id = app_data["application_id"]
    assert app_id.startswith("CL-")
    assert app_data["aadhaar_masked"] == "XXXX-XXXX-9012"
    assert app_data["status"] == "Submitted"
    assert app_data["indicative_eligible_amount"] > 0
    assert app_data["disbursed_amount"] == 0.0

    # 3. Validate unsupported extension is rejected (400)
    bad_upload = client.post(
        f"/api/crop-loans/applications/{app_id}/documents",
        headers=farmer_headers,
        data={"document_type": "aadhaar_card"},
        files={"file": ("virus.exe", b"MZ1234", "application/octet-stream")},
    )
    assert bad_upload.status_code == 400

    # 4. Upload all 5 mandatory docs + 1 optional doc (intentionally put a mismatching survey number in RTC first)
    docs_payload = [
        ("aadhaar_card", ["Applicant Name: Ramesh Gowda", "Aadhaar No: 1234 5678 9012"]),
        ("rtc_pahani", ["Farmer Name: Ramesh Gowda", "Survey No: 77/9Z", "Land Area: 4.0 acres", "Crop: Paddy"]),
        ("mutation_document", ["Khatedar: Ramesh Gowda", "Survey No: 99/1A"]),
        ("bank_passbook", ["Account Holder: Ramesh Gowda", "Account No: 554433221100"]),
        ("crop_details", ["Crop Type: Paddy", "Cultivated Area: 3.5 acres"]),
        ("other", ["Irrigation Certificate: Canal Irrigated"]),
    ]
    rtc_extraction_id = None
    for doc_type, lines in docs_payload:
        pdf_bytes = _make_pdf_bytes(lines)
        up_res = client.post(
            f"/api/crop-loans/applications/{app_id}/documents",
            headers=farmer_headers,
            data={"document_type": doc_type},
            files={"file": (f"{doc_type}.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        )
        assert up_res.status_code == 200, up_res.text
        if doc_type == "rtc_pahani":
            rtc_extraction_id = up_res.json()["extraction"]["id"]
            assert up_res.json()["extraction"]["extracted_survey_no"] == "77/9Z"
            assert len(up_res.json()["verification"]["mismatches"]) >= 1

    # Once all mandatory documents are uploaded, missing_documents is empty and status reflects MISMATCH_DETECTED
    assert up_res.json()["verification"]["missing_documents"] == []
    assert up_res.json()["verification"]["overall_status"] == "MISMATCH_DETECTED"

    # Verify detail includes mismatch and masked Aadhaar
    det_res = client.get(f"/api/crop-loans/applications/{app_id}", headers=staff_headers)
    assert det_res.status_code == 200
    assert len(det_res.json()["documents"]) == 6
    assert len(det_res.json()["verification"]["mismatches"]) >= 1

    # 5. Staff manually corrects OCR extraction error on RTC
    assert rtc_extraction_id is not None
    corr_res = client.put(
        f"/api/crop-loans/extractions/{rtc_extraction_id}/correct",
        headers=staff_headers,
        json={
            "extracted_name": "Ramesh Gowda",
            "extracted_survey_no": "99/1A",
            "extracted_land_area": 4.0,
            "extracted_crop": "Paddy",
            "review_reason": "Verified against original RTC register.",
        },
    )
    assert corr_res.status_code == 200, corr_res.text
    assert corr_res.json()["verification"]["mismatches"] == []
    assert corr_res.json()["verification"]["missing_documents"] == []

    # 6. Staff records verification workflow transitions
    for next_st in ["Documents Required", "Under Verification", "Field Verification Pending", "Recommended for Approval"]:
        rev_res = client.put(
            f"/api/crop-loans/applications/{app_id}/staff-review",
            headers=staff_headers,
            json={
                "status": next_st,
                "field_verification_status": "Verified" if next_st == "Recommended for Approval" else "Pending",
                "field_verification_notes": "Standing crop verified in person.",
                "staff_remarks": f"Transitioned to {next_st}",
            },
        )
        assert rev_res.status_code == 200, rev_res.text

    # 7. RBAC: Farmer and Staff MUST NOT be able to approve or reject loans or add Scale of Finance rules
    for unauth_hdr in [farmer_headers, staff_headers]:
        deny_dec = client.post(
            f"/api/crop-loans/applications/{app_id}/decision",
            headers=unauth_hdr,
            json={"decision": "APPROVED", "sanctioned_amount": 85000.0, "interest_rate": 4.0},
        )
        assert deny_dec.status_code == 403

    deny_rule = client.post(
        "/api/crop-loans/scale-of-finance",
        headers=staff_headers,
        json={"district": "Mandya", "crop_type": "Paddy", "base_amount_per_acre": 30000},
    )
    assert deny_rule.status_code == 403

    # 8. Authorized Compliance Officer approves the crop loan for ₹85,000 at 12% interest
    approve_res = client.post(
        f"/api/crop-loans/applications/{app_id}/decision",
        headers=officer_headers,
        json={
            "decision": "APPROVED",
            "sanctioned_amount": 85000.0,
            "interest_rate": 12.0,
            "repayment_period_months": 12,
            "repayment_conditions": "Post-harvest KCC repayment within 12 months.",
            "approval_remarks": "Sanctioned after field and OCR review.",
        },
    )
    assert approve_res.status_code == 200, approve_res.text
    approved_app = approve_res.json()["application"]
    assert approved_app["status"] == "Approved"
    assert approved_app["sanctioned_amount"] == 85000.0
    assert approved_app["interest_rate"] == 12.0
    assert approved_app["disbursed_amount"] == 0.0  # Sanctioned and Disbursed stay separate!

    # Farmer downloads PDF sanction letter
    pdf_res = client.get(f"/api/crop-loans/applications/{app_id}/sanction-letter", headers=farmer_headers)
    assert pdf_res.status_code == 200
    assert pdf_res.content[:4] == b"%PDF"

    # 9. Farmer creates Fictional Demo Bank Account with ₹5,000 balance
    acct_res = client.post(
        "/api/crop-loans/demo-bank/account",
        headers=farmer_headers,
        json={"account_holder_name": "Ramesh Gowda", "initial_demo_balance": 5000.0},
    )
    assert acct_res.status_code == 200, acct_res.text
    assert acct_res.json()["account"]["demo_balance"] == 5000.0
    assert acct_res.json()["account"]["is_demo"] is True
    assert acct_res.json()["account"]["account_number_masked"].startswith("XXXXXX")

    # 10. Staff initiates Simulated Disbursement: ₹5,000 + ₹85,000 = ₹90,000
    disb_res = client.post(f"/api/crop-loans/applications/{app_id}/disburse", headers=staff_headers)
    assert disb_res.status_code == 200, disb_res.text
    disb_data = disb_res.json()
    assert disb_data["is_simulated"] is True
    assert disb_data["previous_demo_balance"] == 5000.0
    assert disb_data["simulated_loan_credit"] == 85000.0
    assert disb_data["new_demo_balance"] == 90000.0
    txn_id = disb_data["transaction_id"]

    # Duplicate disbursement MUST be blocked (409 Conflict) and balance must remain ₹90,000
    dup_disb = client.post(f"/api/crop-loans/applications/{app_id}/disburse", headers=admin_headers)
    assert dup_disb.status_code == 409

    # Download Demo Transaction Receipt PDF
    rec_res = client.get(f"/api/crop-loans/demo-bank/transactions/{txn_id}/receipt", headers=farmer_headers)
    assert rec_res.status_code == 200
    assert rec_res.content[:4] == b"%PDF"

    # 11. Verify SMS Notifications (including EN + KN) and Audit Logs
    notif_res = client.get(f"/api/crop-loans/notifications?application_id={app_id}", headers=farmer_headers)
    assert notif_res.status_code == 200
    event_types = {n["event_type"] for n in notif_res.json()}
    assert {"APPLICATION_SUBMITTED", "DOCUMENTS_MISSING", "UNDER_VERIFICATION", "LOAN_APPROVED", "LOAN_DISBURSED"}.issubset(event_types)
    assert all(n["message_en"] and n["message_kn"] for n in notif_res.json())

    # 12. Verify Admin Analytics & Scale of Finance creation
    ana_res = client.get("/api/crop-loans/analytics", headers=admin_headers)
    assert ana_res.status_code == 200
    assert ana_res.json()["summary"]["total_disbursed_amount"] >= 85000.0

    # 13. Verify English-only AI Crop Loan Assistant (Kannada removed from Crop Loan section)
    for q in [
        "What documents are required for crop loans?",
        "Why is my application pending?",
        "What is the Scale of Finance?",
    ]:
        bot_res = client.post(
            "/api/crop-loans/assistant",
            headers=farmer_headers,
            json={"question": q, "language": "en", "application_id": app_id},
        )
        assert bot_res.status_code == 200, bot_res.text
        body = bot_res.json()
        assert body["answer"]
        assert body["language"] == "en"
        assert "guarantee" in body["disclaimer"].lower()


def test_loan_cap_one_lakh_per_acre_ten_digit_phone_and_others_dropdown():
    """Verify 10-digit mobile check, ₹1,00,000/acre cap, 'Others' option, and 12% default interest."""
    suffix = uuid.uuid4().hex[:6]
    signup_res = client.post(
        "/api/auth/signup",
        json={
            "full_name": "Kiran Gowda",
            "email": f"kiran.{suffix}@example.com",
            "password": "FarmerPass@123",
            "society_id": "SOC001",
            "village": "Mandya",
            "phone": "9876543210",
            "land_acres": 2.0,
            "primary_crop": "Paddy",
        },
    )
    assert signup_res.status_code in (200, 201), signup_res.text
    headers = {"Authorization": f"Bearer {signup_res.json()['access_token']}"}
    officer_headers = _auth_headers("compliance@example.com")

    # 1. Invalid phone (<10 or >10 digits) must fail
    for bad_phone in ["123456789", "12345678901"]:
        r = client.post(
            "/api/crop-loans/applications",
            headers=headers,
            json={
                "applicant_name": "Kiran Gowda",
                "phone": bad_phone,
                "district": "Mandya",
                "taluk": "Mandya",
                "village": "Mandya",
                "survey_number": "10/1",
                "land_area_acres": 2.0,
                "crop_type": "Paddy",
                "cultivated_area_acres": 2.0,
                "requested_amount": 100000.0,
            },
        )
        assert r.status_code == 422

    # 2. Requesting > ₹2,00,000 for 2.0 acres must be rejected (1 lakh/acre max)
    over_cap = client.post(
        "/api/crop-loans/applications",
        headers=headers,
        json={
            "applicant_name": "Kiran Gowda",
            "phone": "9876543210",
            "district": "Others",
            "taluk": "Mandya",
            "village": "Mandya",
            "survey_number": "10/1",
            "land_area_acres": 2.0,
            "crop_type": "Others",
            "cultivated_area_acres": 2.0,
            "requested_amount": 250000.0,
        },
    )
    assert over_cap.status_code == 400

    # 3. Valid request for exactly ₹2,00,000 on 2.0 acres with 'Others' option succeeds
    ok_res = client.post(
        "/api/crop-loans/applications",
        headers=headers,
        json={
            "applicant_name": "Kiran Gowda",
            "phone": "9876543210",
            "district": "Others",
            "taluk": "Mandya",
            "village": "Mandya",
            "survey_number": "10/1",
            "land_area_acres": 2.0,
            "crop_type": "Others",
            "cultivated_area_acres": 2.0,
            "requested_amount": 200000.0,
        },
    )
    assert ok_res.status_code == 200, ok_res.text
    app_data = ok_res.json()["application"]
    assert app_data["max_allowed_amount"] == 200000.0
    assert app_data["interest_rate"] == 12.0

    # 4. Officer cannot sanction more than ₹2,00,000 for 2.0 acres
    deny_sanction = client.post(
        f"/api/crop-loans/applications/{app_data['application_id']}/decision",
        headers=officer_headers,
        json={"decision": "APPROVED", "sanctioned_amount": 220000.0},
    )
    assert deny_sanction.status_code == 400


def test_unconfigured_scale_of_finance_and_image_ocr_review_flag():
    """Ensure calculator never invents rates for unconfigured crops and image OCR flags human review."""
    from PIL import Image

    farmer_headers = _auth_headers("farmer@example.com")
    app_res = client.post(
        "/api/crop-loans/applications",
        headers=farmer_headers,
        json={
            "applicant_name": "Anil Hegde",
            "district": "Udupi",
            "taluk": "Kundapura",
            "village": "Kota",
            "survey_number": "12/3",
            "land_area_acres": 2.0,
            "crop_type": "Saffron",
            "cultivated_area_acres": 2.0,
            "irrigation_type": "Irrigated",
            "requested_amount": 50000.0,
        },
    )
    assert app_res.status_code == 200, app_res.text
    calc = app_res.json()["assessment"]
    assert calc["rule_found"] is False
    assert calc["indicative_eligible_amount"] == 0.0
    assert calc["rule_version"] == "UNCONFIGURED"

    # Upload PNG image
    img = Image.new("RGB", (120, 40), color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    app_id = app_res.json()["application"]["application_id"]
    img_res = client.post(
        f"/api/crop-loans/applications/{app_id}/documents",
        headers=farmer_headers,
        data={"document_type": "aadhaar_card"},
        files={"file": ("aadhaar.png", buf, "image/png")},
    )
    assert img_res.status_code == 200, img_res.text
    assert img_res.json()["extraction"]["needs_human_review"] is True
    assert img_res.json()["verification"]["requires_human_review"] is True

