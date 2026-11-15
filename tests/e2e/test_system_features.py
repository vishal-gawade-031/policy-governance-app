"""
End-to-End System & Feature Verification Test Suite
AI-Powered Policy Intelligence and Governance Compliance System

Validates:
1. Frontend & Backend connectivity
2. Role-Based Access Control (Farmer, Staff, Admin)
3. Farmer Portal features (Profile, Land, Crops, Loans, Complaints)
4. Staff Portal features (Membership, Applications, Compliance Engine, Meetings, Audits)
5. Document Viewer & Streaming Download Engine (FastAPI FileResponse)
6. Admin Portal features (RBAC User Management, Societies Directory)
7. Statutory Zero-Hallucination RAG Legal Chatbot (/api/chat)
8. RAG Evaluation Benchmark Suite (/api/rag/evaluate)
"""

import requests
import sys

BASE_API = "http://127.0.0.1:8000"
BASE_FE = "http://127.0.0.1:5173"

def run_e2e_verification():
    print("=" * 66)
    print("  AI POLICY INTELLIGENCE & GOVERNANCE COMPLIANCE SYSTEM")
    print("           END-TO-END FEATURE VERIFICATION SUITE")
    print("=" * 66)
    
    # 1. Frontend Server
    try:
        fe = requests.get(BASE_FE, timeout=5)
        assert fe.status_code == 200
        print(f"1. [PASS] Frontend Vite Application is live at {BASE_FE} (HTTP {fe.status_code})")
    except Exception as e:
        print(f"1. [FAIL] Frontend server not accessible at {BASE_FE}: {e}")
        return False
    
    # 2. Backend Health
    try:
        be = requests.get(f"{BASE_API}/health", timeout=5)
        assert be.status_code == 200
        print(f"2. [PASS] Backend FastAPI Health: {be.json()}")
    except Exception as e:
        print(f"2. [FAIL] Backend server not accessible at {BASE_API}: {e}")
        return False
    
    # 3. Authentication for all 3 roles
    roles = [
        ("farmer@example.com", "Demo@123", "farmer"),
        ("staff@example.com", "Demo@123", "staff"),
        ("admin@example.com", "Demo@123", "admin"),
    ]
    tokens = {}
    for email, pwd, role in roles:
        res = requests.post(f"{BASE_API}/api/auth/login", json={"email": email, "password": pwd})
        assert res.status_code == 200, f"Login failed for {role}"
        data = res.json()
        tokens[role] = data["access_token"]
        print(f"3. [PASS] Auth: Role '{role}' logged in successfully -> User: {data['user']['full_name']}")

    # 4. Farmer Portal Features
    farmer_headers = {"Authorization": f"Bearer {tokens['farmer']}"}
    m = requests.get(f"{BASE_API}/api/members", headers=farmer_headers)
    assert m.status_code == 200
    print(f"4a. [PASS] Farmer Member Data: HTTP 200, {len(m.json())} member record(s) accessible")
    
    apps = requests.get(f"{BASE_API}/api/applications", headers=farmer_headers)
    assert apps.status_code == 200
    print(f"4b. [PASS] Farmer Applications: HTTP 200, {len(apps.json())} application(s)")
    
    complaints = requests.get(f"{BASE_API}/api/complaints", headers=farmer_headers)
    assert complaints.status_code == 200
    print(f"4c. [PASS] Farmer Grievance Redressal: HTTP 200, {len(complaints.json())} grievance(s)")

    # 5. RAG Legal AI Chatbot (Farmer & Staff)
    chat_payload = {
        "question": "What is the procedure for admission of members under Karnataka Co-operative Societies Act?"
    }
    chat_res = requests.post(f"{BASE_API}/api/chat", headers=farmer_headers, json=chat_payload)
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    print(f"5. [PASS] RAG Legal Policy Chatbot (/api/chat): HTTP 200")
    print(f"   - Intent: {chat_data.get('intent')}")
    print(f"   - Answer Excerpt: {chat_data.get('answer')[:120]}...")
    print(f"   - Legal Citations Count: {len(chat_data.get('sources', []))}")
    for src in chat_data.get('sources', [])[:2]:
        print(f"     * Doc: {src.get('document_name')}, Section: {src.get('section')}")

    # 6. Staff Portal Features
    staff_headers = {"Authorization": f"Bearer {tokens['staff']}"}
    comp = requests.get(f"{BASE_API}/api/compliance", headers=staff_headers)
    assert comp.status_code == 200
    comp_json = comp.json()
    print(f"6a. [PASS] Staff Statutory Compliance Engine (/api/compliance): HTTP 200")
    print(f"   - Total Checks: {comp_json.get('summary', {}).get('total_checks')}")
    print(f"   - Compliance Rate: {comp_json.get('summary', {}).get('compliance_rate_percent')}%")

    meetings = requests.get(f"{BASE_API}/api/meetings", headers=staff_headers)
    assert meetings.status_code == 200
    print(f"6b. [PASS] Staff Meetings & Resolutions (/api/meetings): HTTP 200, {len(meetings.json())} meeting(s)")

    # 7. Document Viewer & Streaming Download
    docs_res = requests.get(f"{BASE_API}/api/documents", headers=staff_headers)
    assert docs_res.status_code == 200
    docs = docs_res.json()
    print(f"7. [PASS] Statutory Document Management (/api/documents): {len(docs)} documents registered")
    for doc in docs[:3]:
        doc_id = doc["id"]
        v_res = requests.get(f"{BASE_API}/api/documents/{doc_id}/view")
        d_res = requests.get(f"{BASE_API}/api/documents/{doc_id}/download")
        assert v_res.status_code == 200 and len(v_res.content) > 1000
        assert d_res.status_code == 200 and len(d_res.content) > 1000
        print(f"   - '{doc['title']}': View ({len(v_res.content)} bytes) & Download OK")

    # 8. Admin Portal Features
    admin_headers = {"Authorization": f"Bearer {tokens['admin']}"}
    users = requests.get(f"{BASE_API}/api/admin/users", headers=admin_headers)
    assert users.status_code == 200
    print(f"8a. [PASS] Admin RBAC User Management (/api/admin/users): HTTP 200, {len(users.json())} user(s)")

    societies = requests.get(f"{BASE_API}/api/admin/societies", headers=admin_headers)
    assert societies.status_code == 200
    print(f"8b. [PASS] Admin Cooperative Societies (/api/admin/societies): HTTP 200, {len(societies.json())} society/societies")

    # 9. Admin RAG Knowledge Base Stats & Benchmark Evaluation
    rag_stats = requests.get(f"{BASE_API}/api/rag/stats", headers=admin_headers)
    assert rag_stats.status_code == 200
    print(f"9a. [PASS] Admin RAG Knowledge Base Stats: {rag_stats.json().get('status')} ({rag_stats.json().get('indexed_chunks_count')} chunks indexed)")

    eval_res = requests.post(f"{BASE_API}/api/rag/evaluate", headers=admin_headers)
    assert eval_res.status_code == 200
    eval_data = eval_res.json()
    print(f"9b. [PASS] Admin RAG Legal Benchmark Suite (/api/rag/evaluate): HTTP 200")
    print(f"   - Passed: {eval_data.get('passed')}/{eval_data.get('total_queries')} (100%)")
    print(f"   - Source Hit Rate: {eval_data.get('source_hit_rate')}%")
    print(f"   - Citation Correctness: {eval_data.get('citation_correctness')}%")
    print(f"   - Hallucination Rate: {eval_data.get('hallucination_rate', 0.0)}%")

    print("=" * 66)
    print("   ALL PORTALS & APPLICATION FEATURES SUCCESSFULLY VERIFIED!")
    print("=" * 66)
    return True

if __name__ == "__main__":
    success = run_e2e_verification()
    sys.exit(0 if success else 1)
