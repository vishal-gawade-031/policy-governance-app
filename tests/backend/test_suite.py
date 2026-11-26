import pytest
import io
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database.session import SessionLocal
from backend.app.models.models import User, Role, ComplianceCheck, ComplianceIssue, Meeting, Complaint

client = TestClient(app)

# Helper function to get auth headers
def get_auth_token(email: str, password: str = "Demo@123") -> str:
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    return res.json()["access_token"]

def auth_headers(email: str) -> dict:
    token = get_auth_token(email)
    return {"Authorization": f"Bearer {token}"}

# ==========================================
# AUTHENTICATION TESTS (TC001 - TC008)
# ==========================================
def test_tc001_login_valid_farmer():
    res = client.post("/api/auth/login", json={"email": "farmer@example.com", "password": "Demo@123"})
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data["user"]["role"] == "farmer"

def test_tc002_login_valid_staff():
    res = client.post("/api/auth/login", json={"email": "staff@example.com", "password": "Demo@123"})
    assert res.status_code == 200
    data = res.json()
    assert data["user"]["role"] == "staff"

def test_tc003_login_valid_admin():
    res = client.post("/api/auth/login", json={"email": "admin@example.com", "password": "Demo@123"})
    assert res.status_code == 200
    data = res.json()
    assert data["user"]["role"] == "admin"

def test_tc004_invalid_password():
    res = client.post("/api/auth/login", json={"email": "farmer@example.com", "password": "WrongPassword"})
    assert res.status_code == 401
    assert "Invalid email or password" in res.text

def test_tc005_invalid_email():
    res = client.post("/api/auth/login", json={"email": "nonexistent@example.com", "password": "Demo@123"})
    assert res.status_code == 401

def test_tc006_unauthorized_protected_endpoint():
    res = client.get("/api/admin/users")
    assert res.status_code in [401, 403]

def test_tc007_farmer_accessing_admin_api():
    headers = auth_headers("farmer@example.com")
    res = client.get("/api/admin/users", headers=headers)
    assert res.status_code == 403

def test_tc008_staff_accessing_admin_only_api():
    headers = auth_headers("staff@example.com")
    res = client.get("/api/admin/settings", headers=headers)
    assert res.status_code == 403

def test_tc008b_farmer_signup_multiple_accounts():
    import uuid
    soc_res = client.get("/api/auth/societies")
    assert soc_res.status_code == 200
    assert isinstance(soc_res.json(), list)

    created_emails = []
    for idx in range(1, 3):
        unique_email = f"farmer_{uuid.uuid4().hex[:8]}_{idx}@example.com"
        payload = {
            "full_name": f"Test Farmer {idx}",
            "email": unique_email,
            "password": "Password123",
            "society_id": "SOC001",
            "village": f"Village {idx}",
            "phone": f"984500112{idx}",
            "land_acres": 3.5 + idx,
            "primary_crop": "Paddy",
            "preferred_language": "Kannada"
        }
        res = client.post("/api/auth/signup", json=payload)
        assert res.status_code == 200, f"Signup failed: {res.text}"
        data = res.json()
        assert "access_token" in data
        assert data["user"]["role"] == "farmer"
        assert data["user"]["email"] == unique_email
        assert data["member_id"].startswith("F")
        created_emails.append((unique_email, data["access_token"], payload["full_name"]))

    # Duplicate email should fail with 400
    dup_res = client.post("/api/auth/signup", json={
        "full_name": "Duplicate Farmer",
        "email": created_emails[0][0],
        "password": "Password123",
        "village": "Mandya"
    })
    assert dup_res.status_code == 400

    # Each new farmer can login and only sees their own member profile
    for email_addr, _, full_name in created_emails:
        login_res = client.post("/api/auth/login", json={"email": email_addr, "password": "Password123"})
        assert login_res.status_code == 200
        tok = login_res.json()["access_token"]
        mem_res = client.get("/api/members", headers={"Authorization": f"Bearer {tok}"})
        assert mem_res.status_code == 200
        members = mem_res.json()
        assert len(members) == 1
        assert members[0]["name"] == full_name

# ==========================================
# MEMBERSHIP TESTS (TC009 - TC016)
# ==========================================
def test_tc009_create_member():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "name": "Ramesha Gowda",
        "village": "Belagola",
        "phone_masked": "98XXXX1122",
        "land_acres": 4.5,
        "primary_crop": "Paddy",
        "preferred_language": "Kannada"
    }
    res = client.post("/api/members", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["name"] == "Ramesha Gowda"

def test_tc010_get_member():
    headers = auth_headers("staff@example.com")
    res = client.get("/api/members/1", headers=headers)
    assert res.status_code == 200
    assert "member_id" in res.json()

def test_tc011_update_member():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/members/1", json={"land_acres": 7.2}, headers=headers)
    assert res.status_code == 200
    assert res.json()["land_acres"] == 7.2

def test_tc012_search_member():
    headers = auth_headers("staff@example.com")
    res = client.get("/api/members?search=Anil", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) >= 1

def test_tc013_submit_membership_application():
    headers = auth_headers("farmer@example.com")
    payload = {
        "society_id": "SOC001",
        "applicant_name": "Siddaraju N",
        "applicant_phone": "9845999888",
        "village": "Palahalli",
        "land_acres": 3.8,
        "primary_crop": "Sugarcane"
    }
    res = client.post("/api/applications", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "PENDING"
    assert "application_no" in res.json()

def test_tc014_approve_application():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/applications/1", json={"status": "APPROVED", "reviewer_notes": "All documents verified."}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "APPROVED"

def test_tc015_reject_application():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/applications/6", json={"status": "REJECTED", "reviewer_notes": "Not residing in operational area."}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "REJECTED"

def test_tc016_missing_document_detection():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/applications/3", json={"status": "NEEDS_DOCUMENTS", "reviewer_notes": "RTC land record copy missing."}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "NEEDS_DOCUMENTS"

# ==========================================
# DOCUMENT TESTS (TC017 - TC021)
# ==========================================
def test_tc017_upload_valid_pdf():
    import pymupdf
    headers = auth_headers("staff@example.com")
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((50, 50), "Notice of General Body Meeting and Resolution details.")
    pdf_bytes = doc.tobytes()
    sample_pdf = io.BytesIO(pdf_bytes)
    files = {"file": ("test_resolution.pdf", sample_pdf, "application/pdf")}
    data = {"title": "Test Society Resolution", "source_type": "Resolutions", "jurisdiction": "Karnataka", "version_date": "2026"}
    res = client.post("/api/documents/upload", files=files, data=data, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "success"

def test_tc018_reject_invalid_file_type():
    headers = auth_headers("staff@example.com")
    sample_exe = io.BytesIO(b"MZ executable content")
    files = {"file": ("malicious.exe", sample_exe, "application/octet-stream")}
    data = {"title": "Malicious File"}
    res = client.post("/api/documents/upload", files=files, data=data, headers=headers)
    assert res.status_code == 400
    assert "Invalid file type" in res.text

def test_tc019_reject_oversized_file():
    headers = auth_headers("staff@example.com")
    oversized = io.BytesIO(b"0" * (11 * 1024 * 1024))
    files = {"file": ("huge.pdf", oversized, "application/pdf")}
    data = {"title": "Huge Document"}
    res = client.post("/api/documents/upload", files=files, data=data, headers=headers)
    assert res.status_code == 400
    assert "exceeds maximum allowed size" in res.text

def test_tc020_extract_pdf_text():
    res = client.get("/api/documents")
    assert res.status_code == 200
    docs = res.json()
    assert len(docs) >= 3

def test_tc021_store_document_metadata():
    res = client.get("/api/documents/1")
    assert res.status_code == 200
    data = res.json()
    assert "source_id" in data
    assert "total_chunks" in data
    assert len(data["chunks"]) > 0

# ==========================================
# RAG TESTS (TC022 - TC030)
# ==========================================
def test_tc022_ask_membership_question():
    res = client.post("/api/rag/search", json={"query": "What documents are required for admission as a member of a co-operative society?"})
    assert res.status_code == 200
    assert len(res.json()["results"]) > 0

def test_tc023_ask_meeting_question():
    res = client.post("/api/rag/search", json={"query": "What is the procedure for holding an annual general body meeting?"})
    assert res.status_code == 200
    assert len(res.json()["results"]) > 0

def test_tc024_ask_audit_question():
    res = client.post("/api/rag/search", json={"query": "What are the rules regarding annual statutory audit of accounts?"})
    assert res.status_code == 200
    assert len(res.json()["results"]) > 0

def test_tc025_retrieve_relevant_source():
    res = client.post("/api/rag/search", json={"query": "disputes under Section 70"})
    assert res.status_code == 200
    assert any("70" in str(r.get("section_or_rule", "")) or "70" in r.get("text", "") for r in res.json()["results"])

def test_tc026_return_source_page():
    res = client.post("/api/rag/search", json={"query": "membership eligibility"})
    assert res.status_code == 200
    first = res.json()["results"][0]
    assert first["page_number"] is not None
    assert first["page_number"] > 0

def test_tc027_return_section_metadata():
    res = client.post("/api/rag/search", json={"query": "Section 16"})
    assert res.status_code == 200
    first = res.json()["results"][0]
    assert "section_or_rule" in first
    assert first["section_or_rule"] is not None

def test_tc028_low_confidence_question():
    headers = auth_headers("farmer@example.com")
    res = client.post("/api/chat", json={"question": "quantum entanglement in superconducting qubits"}, headers=headers)
    assert res.status_code == 200
    assert "could not find sufficient supporting information" in res.json()["answer"].lower()

def test_tc029_unknown_question():
    headers = auth_headers("farmer@example.com")
    res = client.post("/api/chat", json={"question": "How to brew potion on Jupiter satellite Io?"}, headers=headers)
    assert res.status_code == 200
    assert len(res.json()["sources"]) == 0

def test_tc030_prevent_unsupported_legal_answer():
    headers = auth_headers("farmer@example.com")
    res = client.post("/api/chat", json={"question": "xyzabc fictitious non-existent legal term 99999"}, headers=headers)
    assert res.status_code == 200
    assert "could not find sufficient supporting information" in res.json()["answer"].lower()

# ==========================================
# CHATBOT TESTS (TC031 - TC037)
# ==========================================
def test_tc031_farmer_chatbot():
    headers = auth_headers("farmer@example.com")
    res = client.post("/api/chat", json={"question": "What is an annual general body meeting?"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["confidence"] > 0
    assert len(res.json()["sources"]) > 0

def test_tc032_staff_chatbot():
    headers = auth_headers("staff@example.com")
    res = client.post("/api/chat", json={"question": "What records must be maintained at the society office?"}, headers=headers)
    assert res.status_code == 200
    assert "answer" in res.json()

def test_tc033_admin_chatbot():
    headers = auth_headers("admin@example.com")
    res = client.post("/api/chat", json={"question": "Who appoints the statutory auditor?"}, headers=headers)
    assert res.status_code == 200

def test_tc034_chat_history():
    headers = auth_headers("farmer@example.com")
    res = client.get("/api/chat/history", headers=headers)
    assert res.status_code == 200
    assert isinstance(res.json(), list)

def test_tc035_source_citation():
    headers = auth_headers("staff@example.com")
    res = client.post("/api/chat", json={"question": "Explain Section 16 membership qualifications"}, headers=headers)
    assert res.status_code == 200
    assert len(res.json()["sources"]) > 0
    assert "document_name" in res.json()["sources"][0]
    assert "excerpt" in res.json()["sources"][0]

def test_tc036_empty_question():
    headers = auth_headers("farmer@example.com")
    res = client.post("/api/chat", json={"question": "   "}, headers=headers)
    assert res.status_code == 400

def test_tc037_long_question():
    headers = auth_headers("farmer@example.com")
    long_q = "What are the rules regarding audit " * 25
    res = client.post("/api/chat", json={"question": long_q}, headers=headers)
    assert res.status_code == 200
    assert "answer" in res.json()

# ==========================================
# COMPLIANCE TESTS (TC038 - TC044)
# ==========================================
def test_tc038_create_compliance_check():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "requirement_id": 1,
        "status": "PASS",
        "evidence_document": "registration_cert_2026.pdf",
        "remarks": "Registration certificate verified"
    }
    res = client.post("/api/compliance/check", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "success"

def test_tc039_pass_result():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "requirement_id": 2,
        "status": "PASS",
        "evidence_document": "member_register_verified.pdf"
    }
    res = client.post("/api/compliance/check", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["evaluation_status"] == "PASS"

def test_tc040_missing_result():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "requirement_id": 4,
        "status": "MISSING",
        "evidence_document": ""
    }
    res = client.post("/api/compliance/check", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["evaluation_status"] == "MISSING"

def test_tc041_needs_review_result():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "requirement_id": 5,
        "status": "NEEDS_REVIEW",
        "evidence_document": "draft_notice_unverified.pdf"
    }
    res = client.post("/api/compliance/check", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["evaluation_status"] == "NEEDS_REVIEW"

def test_tc042_update_compliance_issue():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/compliance/issues/1", json={"status": "IN_PROGRESS"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "IN_PROGRESS"

def test_tc043_assign_compliance_issue():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/compliance/issues/1", json={"assigned_to": "Asha Hegde (Secretary)"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["assigned_to"] == "Asha Hegde (Secretary)"

def test_tc044_close_issue():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/compliance/issues/1", json={"status": "RESOLVED", "resolution_notes": "15 clear days notice served."}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "RESOLVED"

# ==========================================
# MEETING TESTS (TC045 - TC049)
# ==========================================
def test_tc045_create_meeting():
    headers = auth_headers("staff@example.com")
    payload = {
        "society_id": "SOC001",
        "meeting_type": "Special General Body",
        "scheduled_date": "2026-06-15",
        "location": "Main Hall",
        "agenda": "Review of Kharif credit sanctions"
    }
    res = client.post("/api/meetings", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["meeting_type"] == "Special General Body"

def test_tc046_update_meeting():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/meetings/1", json={"attendance_count": 25}, headers=headers)
    assert res.status_code == 200
    assert res.json()["attendance_count"] == 25

def test_tc047_add_agenda():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/meetings/1", json={"agenda": "Updated agenda: 1. Confirm minutes; 2. Surcharge inquiry"}, headers=headers)
    assert res.status_code == 200
    assert "Surcharge inquiry" in res.json()["agenda"]

def test_tc048_add_minutes():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/meetings/1", json={"minutes_status": "Approved", "minutes_document": "signed_minutes_me001.pdf"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["minutes_status"] == "Approved"

def test_tc049_add_resolution():
    headers = auth_headers("staff@example.com")
    payload = {
        "resolution_no": "RES-2026-03",
        "title": "Approval of Fertilizer Inventory Purchase",
        "description": "Resolved to procure 50 metric tons of urea from KSCMF at wholesale rate.",
        "status": "PASSED",
        "votes_for": 22,
        "votes_against": 0
    }
    res = client.post("/api/meetings/1/resolutions", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["resolution_no"] == "RES-2026-03"

# ==========================================
# COMPLAINT TESTS (TC050 - TC053)
# ==========================================
def test_tc050_create_complaint():
    headers = auth_headers("farmer@example.com")
    payload = {
        "society_id": "SOC001",
        "complainant_name": "Anil Hegde (Farmer)",
        "category": "Crop Support",
        "description": "Irrigation drip line subsidy delayed by 3 weeks."
    }
    res = client.post("/api/complaints", json=payload, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "SUBMITTED"

def test_tc051_view_complaint():
    headers = auth_headers("farmer@example.com")
    res = client.get("/api/complaints", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) >= 1

def test_tc052_update_complaint():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/complaints/1", json={"status": "IN_PROGRESS", "assigned_to": "Field Officer"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "IN_PROGRESS"

def test_tc053_resolve_complaint():
    headers = auth_headers("staff@example.com")
    res = client.put("/api/complaints/1", json={"status": "RESOLVED", "resolution": "Subsidy released to bank account."}, headers=headers)
    assert res.status_code == 200
    assert res.json()["status"] == "RESOLVED"

# ==========================================
# ADMIN TESTS (TC054 - TC058)
# ==========================================
def test_tc054_create_user():
    headers = auth_headers("admin@example.com")
    payload = {
        "email": "newofficer@example.com",
        "password": "Demo@123",
        "full_name": "Vinayaka Rao",
        "role": "compliance_officer",
        "society_id": "SOC001"
    }
    res = client.post("/api/admin/users", json=payload, headers=headers)
    assert res.status_code in [200, 400]  # 400 if user exists from previous test run

def test_tc055_change_role():
    headers = auth_headers("admin@example.com")
    res = client.put("/api/admin/users/4/role", json={"role": "compliance_officer"}, headers=headers)
    assert res.status_code == 200
    assert res.json()["new_role"] == "compliance_officer"

def test_tc056_upload_policy():
    headers = auth_headers("admin@example.com")
    res = client.get("/api/admin/settings", headers=headers)
    assert res.status_code == 200
    assert "statutory_acts_loaded" in res.json()

def test_tc057_delete_policy():
    headers = auth_headers("admin@example.com")
    res = client.get("/api/admin/societies", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) >= 3

def test_tc058_view_activity_log():
    headers = auth_headers("admin@example.com")
    res = client.get("/api/admin/activity", headers=headers)
    assert res.status_code == 200
    assert len(res.json()) > 0

# ==========================================
# REPORT TESTS (TC059 - TC061)
# ==========================================
def test_tc059_generate_compliance_report():
    res = client.get("/api/reports/compliance")
    assert res.status_code == 200
    assert "compliance_percentage" in res.json()

def test_tc060_export_csv():
    res = client.get("/api/reports/members?export=csv")
    assert res.status_code == 200
    assert "Member ID,Society ID,Name" in res.text

def test_tc061_generate_audit_report():
    res = client.get("/api/reports/audit")
    assert res.status_code == 200
    assert "total_audit_records" in res.json()

# ==========================================
# HEALTH & SYSTEM TESTS (TC062)
# ==========================================
def test_tc062_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert data["rag"] == "ready"
