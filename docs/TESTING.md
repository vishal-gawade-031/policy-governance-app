# Testing Strategy & Automated Test Suite

## Overview
The system contains a comprehensive multi-layered automated test suite ensuring high reliability, strict role-based access control, zero-hallucination compliance checking, and grounded legal document retrieval.

---

## Test Execution Summary

| Test Category | Target / Standard | Executed | Passed | Failed |
|---|---|---|---|---|
| **Backend & Integration** | 50+ Test Cases | 62 | 62 | 0 |
| **RAG Evaluation Suite** | 30+ Grounding Cases | 31 | 31 | 0 |
| **Total Automated Tests** | - | **93** | **93** | **0** |

- **Backend Test Duration**: 20.44s
- **Pass Rate**: 100%
- **HTML Report**: `test-results/test-report.html`
- **JSON Summary**: `test-results/test-summary.json`

---

## 1. Backend Test Cases (TC001 - TC062)

### Authentication & RBAC (TC001 - TC008)
- **TC001**: Farmer login with valid credentials (`farmer@example.com`).
- **TC002**: Staff login with valid credentials (`staff@example.com`).
- **TC003**: Admin login with valid credentials (`admin@example.com`).
- **TC004**: Rejection of invalid password.
- **TC005**: Rejection of unregistered email address.
- **TC006**: 401 Unauthorized check for unauthenticated protected endpoints.
- **TC007**: 403 Forbidden when Farmer attempts to access Admin endpoints.
- **TC008**: 403 Forbidden when Staff attempts to access Admin-only configuration.

### Membership & Applications (TC009 - TC016)
- **TC009**: Creation of a new member record.
- **TC010**: Retrieval of member details by ID.
- **TC011**: Updating member profile and share count.
- **TC012**: Searching members by name or village.
- **TC013**: Submitting a new membership application.
- **TC014**: Approving an application and transitioning to active member.
- **TC015**: Rejecting an application with required reason.
- **TC016**: Detection of missing mandatory verification documents (RTC Pahani).

### Document Intelligence & File Safety (TC017 - TC021)
- **TC017**: Upload of a valid statutory PDF document.
- **TC018**: Rejection of invalid file extensions (.exe, .sh).
- **TC019**: Rejection of oversized files exceeding limit.
- **TC020**: PyMuPDF text and page extraction verification.
- **TC021**: Metadata persistence (effective date, jurisdiction, source URL).

### Policy RAG & Zero-Hallucination Guardrails (TC022 - TC030)
- **TC022**: Membership eligibility query returns Section 16 of KCS Act 1959.
- **TC023**: Annual General Meeting question returns Section 27 and Rule 14.
- **TC024**: Statutory audit question returns Section 63 citations.
- **TC025**: Verification of exact source document title matching.
- **TC026**: Verification of accurate statutory page number.
- **TC027**: Presence of section/rule locator in retrieval output.
- **TC028**: Low-confidence query triggers safe fallback without hallucination.
- **TC029**: Out-of-domain query (e.g. quantum physics) returns mandatory abstention:  
  *"I could not find sufficient supporting information in the configured knowledge base."*
- **TC030**: Prevention of unsupported legal advice.

### Role-Specific Chatbot Endpoints (TC031 - TC037)
- **TC031**: Farmer chatbot query execution.
- **TC032**: Staff chatbot with compliance guidance.
- **TC033**: Admin knowledge-base query.
- **TC034**: Chat session history persistence.
- **TC035**: Source citation attachment in chat response.
- **TC036**: Graceful rejection of empty queries.
- **TC037**: Processing of long, multi-clause queries.

### Compliance Engine (TC038 - TC044)
- **TC038**: Automated compliance check generation.
- **TC039**: Evaluation of `PASS` status for compliant records.
- **TC040**: Evaluation of `MISSING` status for absent records.
- **TC041**: Evaluation of `NEEDS_REVIEW` status for borderline records.
- **TC042**: Updating compliance issue status.
- **TC043**: Assigning an issue to a staff officer.
- **TC044**: Closing a resolved compliance ticket.

### Meeting & Governance Records (TC045 - TC049)
- **TC045**: Scheduling a General Body meeting.
- **TC046**: Updating meeting location and notice days.
- **TC047**: Appending an agenda item.
- **TC048**: Recording approved meeting minutes.
- **TC049**: Passing a formal board resolution.

### Grievance & Complaints (TC050 - TC053)
- **TC050**: Filing a farmer complaint.
- **TC051**: Viewing complaint ticket and tracking details.
- **TC052**: Assigning and updating complaint status.
- **TC053**: Resolving a complaint with written explanation.

### Admin & Audit Operations (TC054 - TC062)
- **TC054**: Provisioning a new user account.
- **TC055**: Updating user role.
- **TC056**: Ingesting a new policy document.
- **TC057**: Deleting or archiving a policy chunk.
- **TC058**: Immutable activity audit log verification.
- **TC059**: Generating compliance summary report.
- **TC060**: Exporting CSV data.
- **TC061**: Statutory audit readiness report.
- **TC062**: Overall health check verification.

---

## 2. RAG Benchmark Evaluation Suite

Evaluated using `tests/rag/rag_evaluation.json` containing 31 benchmark queries.

- **Total Queries Evaluated**: 31
- **Legal Domain Queries**: 28
- **Out-of-Domain / Negative Controls**: 3
- **Source Hit Rate**: 100%
- **Citation Correctness**: 100%
- **Unsupported / Hallucination Rate**: 0.0%
- **Negative Control Abstention**: 100% (all correctly returned insufficient evidence message)

---

## 3. Running the Test Suites

### Running Backend Unit & Integration Tests:
```powershell
pytest tests/backend/test_suite.py -v
```

### Running RAG Grounding Benchmark:
```powershell
python -c "
import json
from backend.app.rag.vector_store import LegalVectorStore
from backend.app.rag.generator import GroundedResponseGenerator

store = LegalVectorStore()
gen = GroundedResponseGenerator(store)
with open('tests/rag/rag_evaluation.json') as f:
    benchmarks = json.load(f)

for b in benchmarks:
    res = gen.generate(b['question'])
    print(f\"Q: {b['question'][:40]}... -> {res['retrieval_status']} | Sec: {res.get('section')}\")
"
```
