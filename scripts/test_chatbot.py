import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def get_token(email, password="Demo@123"):
    res = requests.post(f"{BASE_URL}/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}"
    return res.json()["access_token"]

farmer_token = get_token("farmer@example.com")
staff_token = get_token("staff@example.com")
admin_token = get_token("admin@example.com")

farmer_headers = {"Authorization": f"Bearer {farmer_token}"}
staff_headers = {"Authorization": f"Bearer {staff_token}"}
admin_headers = {"Authorization": f"Bearer {admin_token}"}

farmer_tests = [
    ("Greeting", "Hello"),
    ("Suggested Q1", "What documents are required for membership?"),
    ("Suggested Q2", "How can I check my membership status?"),
    ("Suggested Q3", "What is an annual general body meeting?"),
    ("Suggested Q4", "How can I submit a complaint?"),
    ("Suggested Q5", "Where can I find society notices?"),
    ("Suggested Q6", "What are the qualifications to join as a member?"),
    ("Farmer Q7", "What is AGM?"),
    ("Farmer Q8", "How do I get a crop loan?"),
    ("Farmer Q9", "What is PACS?"),
    ("Farmer Q10", "What is an RTC or Pahani?"),
    ("Farmer Q11", "Can a member vote in society meetings?"),
]

staff_tests = [
    ("Staff Q1", "What records should the society maintain at its registered office?"),
    ("Staff Q2", "What is the statutory notice period for general body meetings?"),
    ("Staff Q3", "Which rule applies to preparation of the panel of auditors?"),
    ("Staff Q4", "What are the disqualifications for directors under Section 29C?"),
    ("Staff Q5", "What are the rules regarding loan sanctioning and first charge under Section 32?"),
    ("Staff Q6", "How should surcharge proceedings under Section 69 be handled?"),
    ("Staff Q7", "What is the procedure for an inquiry by the Registrar under Section 64?"),
    ("Staff Q8", "How are disputes resolved under Section 70?"),
    ("Staff Q9", "What is the quorum for a general body meeting?"),
    ("Staff Q10", "What are the rules regarding creation of a reserve fund under Section 57?"),
]

admin_tests = [
    ("Admin Q1", "Who is the Registrar of Co-operative Societies?"),
    ("Admin Q2", "What powers does the Registrar possess for supersession under Section 30?"),
    ("Admin Q3", "What are the cooperative principles under Souharda Sahakari Act?"),
    ("Admin Out of Domain", "How to synthesize rocket propellant in a Martian greenhouse?"),
]

print("=" * 70)
print("TESTING FARMER CHATBOT")
print("=" * 70)
farmer_passed = 0
for tag, q in farmer_tests:
    res = requests.post(f"{BASE_URL}/api/chat", headers=farmer_headers, json={"question": q})
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data and len(data["answer"]) > 20
    assert "**Question:**" in data["answer"] or "greeting" in data.get("intent", "").lower()
    farmer_passed += 1
    print(f"[PASS] {tag}: {q}")
    print(f"       Intent: {data.get('intent')}, Conf: {data.get('confidence')}, Sources: {len(data.get('sources', []))}")
    print(f"       Answer preview: {data['answer'][:110].replace(chr(10), ' ')}...")
    print()

print("=" * 70)
print("TESTING STAFF CHATBOT")
print("=" * 70)
staff_passed = 0
for tag, q in staff_tests:
    res = requests.post(f"{BASE_URL}/api/chat", headers=staff_headers, json={"question": q})
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data and len(data["answer"]) > 20
    assert "**Question:**" in data["answer"]
    staff_passed += 1
    print(f"[PASS] {tag}: {q}")
    print(f"       Intent: {data.get('intent')}, Conf: {data.get('confidence')}, Sources: {len(data.get('sources', []))}")
    print(f"       Answer preview: {data['answer'][:110].replace(chr(10), ' ')}...")
    print()

print("=" * 70)
print("TESTING ADMIN CHATBOT & SAFETY")
print("=" * 70)
admin_passed = 0
for tag, q in admin_tests:
    res = requests.post(f"{BASE_URL}/api/chat", headers=admin_headers, json={"question": q})
    assert res.status_code == 200
    data = res.json()
    if tag == "Admin Out of Domain":
        assert len(data.get("sources", [])) == 0
        assert "could not find sufficient supporting information" in data["answer"].lower()
    else:
        assert "**Question:**" in data["answer"]
    admin_passed += 1
    print(f"[PASS] {tag}: {q}")
    print(f"       Intent: {data.get('intent')}, Conf: {data.get('confidence')}, Sources: {len(data.get('sources', []))}")
    print(f"       Answer preview: {data['answer'][:110].replace(chr(10), ' ')}...")
    print()

# Chat History verification
hist_res = requests.get(f"{BASE_URL}/api/chat/history", headers=farmer_headers)
assert hist_res.status_code == 200
print(f"[PASS] Chat History: {len(hist_res.json())} sessions recorded for Farmer")

print("=" * 70)
print(f"SUMMARY: Farmer: {farmer_passed}/{len(farmer_tests)}, Staff: {staff_passed}/{len(staff_tests)}, Admin: {admin_passed}/{len(admin_tests)} PASSED!")
print("ALL CHATBOT TESTS SUCCESSFUL!")
print("=" * 70)
