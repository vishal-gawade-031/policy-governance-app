# AI-Powered Policy Intelligence and Governance Compliance System for Cooperative Societies

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19.0-61DAFB.svg)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-6.0-646CFF.svg)](https://vitejs.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0-3178C6.svg)](https://www.typescriptlang.org/)
[![TailwindCSS](https://img.shields.io/badge/TailwindCSS-4.0-38B2AC.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-62%20Passed%20(100%25)-brightgreen.svg)]()
[![RAG Benchmark](https://img.shields.io/badge/RAG%20Benchmark-31%2F31%20Passed%20(100%25)-brightgreen.svg)]()

A comprehensive, production-grade academic and operational web application specifically engineered for **Karnataka Primary Agricultural Credit Societies (PACS)**, **Farmers Producer Organizations (FPOs)**, and **Souharda Sahakari** cooperative societies.

The platform integrates core cooperative governance workflows with an authentic, zero-hallucination **Retrieval-Augmented Generation (RAG)** Policy Intelligence Engine grounded directly in official Karnataka statutory legislation.

---

## 🏛️ Authoritative Legal Corpus
The system's RAG knowledge base is built from genuine statutory legislation:
1. **The Karnataka Co-operative Societies Act, 1959** (188 Sections, Act No. 11 of 1959)
2. **The Karnataka Co-operative Societies Rules, 2013 Amendment** (Official Gazette Notification)
3. **The Karnataka Souharda Sahakari Act, 1997** (Karnataka Act No. 17 of 2000)

> ⚠️ **Strict Legal Rule**: The AI engine never fabricates citations or sections. Every response provides the exact statutory source, section/rule number, page number, verbatim excerpt, retrieval confidence, and an informational legal disclaimer.

---

## 🌟 System Architecture & Portals

```
+---------------------------------------------------------------------------------------+
|                                    CLIENT / FRONTEND                                  |
|         (React 19 + TypeScript + Vite + Tailwind CSS 4 + Lucide + Recharts)           |
|                                                                                       |
|   +-----------------------+  +-----------------------+  +-------------------------+   |
|   |    Farmer Portal      |  |     Staff Portal      |  |    Admin Oversight      |   |
|   |  - Land & Crops (RTC) |  |  - Member Scrutiny    |  |  - Statewide Analytics  |   |
|   |  - Loans & Credit     |  |  - Meeting Compliance |  |  - Multi-Society Mgmt   |   |
|   |  - Grievance Redress  |  |  - Document Review    |  |  - Knowledge Base RAG   |   |
|   |  - Farmer Chatbot     |  |  - Statutory Audit    |  |  - Immutable Audit Logs |   |
|   +-----------------------+  +-----------------------+  +-------------------------+   |
+-------------------------------------------+-------------------------------------------+
                                            | (REST APIs with JWT Bearer Token Auth)
+-------------------------------------------v-------------------------------------------+
|                                    FASTAPI BACKEND                                    |
|   - Multi-tenant Role-Based Access Control (RBAC: Farmer, Staff, Admin)               |
|   - Document Viewer & Streaming Download Engine (FastAPI FileResponse)                |
|   - Compliance & Statutory Checklist Analyzer (Section 13 Meeting Rules)              |
|   - Bye-Law Comparison Engine (Section 14 Statutory Alignment)                        |
|   - RAG Policy Engine (Hybrid TF-IDF Semantic Search + Section Boosting)              |
|   - Resilient Pure-Python Fallback (WDAC / Windows Security Policy Compatible)        |
+-------------------------------------------+-------------------------------------------+
                                            |
+-------------------------------------------v-------------------------------------------+
|                              DATA & KNOWLEDGE LAYERS                                  |
|   - Relational Database: SQLite (`backend/cooperative_governance.db`) / PostgreSQL    |
|   - Static PDF Documents: `knowledge_base/documents/` (Offline Pre-bundled)           |
|   - Vector Embeddings & Chunks: `knowledge_base/embeddings/` (340 Statutory Chunks)   |
+---------------------------------------------------------------------------------------+
```

---

## 🚀 How to Run the Application

### 1. Prerequisites
- **Python**: 3.10, 3.11, 3.12, or 3.14 (64-bit)
- **Node.js**: v18+ (Tested on Node v20, v22, v24)
- **npm**: v9+ (Tested on npm v10, v11)

---

### 2. Quick Start (Run Both Servers in 2 Steps)

#### Terminal 1 — Start FastAPI Backend:
```powershell
# Open terminal in project root
cd "C:\Users\Manjunath\Desktop\manju\policy_governance_dataset"

# Activate Python Virtual Environment (Windows PowerShell)
.\backend\venv\Scripts\Activate.ps1

# (Optional: If seeding for the first time or restoring demo data)
python backend/scripts/seed_demo.py

# Launch FastAPI server
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

#### Terminal 2 — Start Vite React Frontend:
```powershell
# Open a second terminal and navigate to frontend
cd "C:\Users\Manjunath\Desktop\manju\policy_governance_dataset\frontend"
cd frontend 

# Install dependencies (first time only)
npm install

# Start Vite development server
npm run dev
```

The web application is now active at: **`http://localhost:5173`** (or `http://127.0.0.1:5173`).

---

### 3. Detailed Setup & Multi-Platform Instructions

#### Backend Setup

##### Windows (PowerShell):
```powershell
# 1. Navigate to repository root
cd "C:\Users\Manjunath\Desktop\manju\policy_governance_dataset"

# 2. If PowerShell script execution is restricted, allow for current session:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 3. Activate the virtual environment:
.\backend\venv\Scripts\Activate.ps1

# 4. (If creating a fresh virtual environment from scratch):
# python -m venv .venv
# .\.venv\Scripts\Activate.ps1
# pip install fastapi uvicorn sqlalchemy pydantic pymupdf scikit-learn numpy bcrypt pyjwt requests pytest httpx python-multipart

# 5. Initialize and seed the SQLite database & RAG chunks:
python backend/scripts/seed_demo.py

# 6. Start the server:
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

##### Windows (Command Prompt - cmd.exe):
```cmd
cd C:\Users\Manjunath\Desktop\manju\policy_governance_dataset
backend\venv\Scripts\activate.bat
python backend/scripts/seed_demo.py
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

##### Linux / macOS:
```bash
cd policy_governance_dataset
source backend/venv/bin/activate
python backend/scripts/seed_demo.py
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

#### Key Application URLs:
| Service | URL | Notes |
|---|---|---|
| **Frontend Web App** | `http://localhost:5173` | React 19 + TypeScript + Tailwind CSS UI |
| **Backend REST API** | `http://localhost:8000` | FastAPI server root |
| **API Health Check** | `http://localhost:8000/health` | Returns status: `ok`, database: `connected`, rag: `ready` |
| **Interactive Swagger API Docs** | `http://localhost:8000/docs` | OpenAPI 3.0 interactive documentation |
| **ReDoc API Documentation** | `http://localhost:8000/redoc` | Clean static REST API reference |

---

### 4. Demo Login Credentials & Quick Switcher

The application comes pre-configured with synthetic, non-PII test credentials across all 3 key governance roles:

| Role | Email | Password | Society Scope | Key Capabilities |
|---|---|---|---|---|
| **Farmer / Member** | `farmer@example.com` | `Demo@123` | Mandya PACS | Land records (RTC), crop activity, loan ledgers, grievance filing, AI Policy Chatbot |
| **Office Staff / Secretary** | `staff@example.com` | `Demo@123` | Mandya PACS | Membership scrutiny, statutory compliance checklist engine, meetings, PDF document review |
| **Admin / Compliance** | `admin@example.com` | `Demo@123` | Statewide (All) | Multi-society directory, RBAC user management, statutory RAG indexer, live RAG benchmark suite |

> 💡 **Quick 1-Click Role Switcher**: On the Login page (`/login`), click any of the 3 quick-access buttons (**"Farmer"**, **"Office Staff"**, or **"Admin / Compliance"**) to populate credentials and log in with a single click.

---

## 🧭 Browser Feature Testing Walkthrough Guide

Use this step-by-step guide to test every feature of the application directly in your web browser:

### 1. Public Pages & Authentication (`http://localhost:5173/login`)
1. **Login Page**:
   - Visit `http://localhost:5173/login`. Verify the clean authentication card, system badge, and 3 quick-login buttons.
2. **About Portal (`/about`)**:
   - Click the "About System" link or navigate to `http://localhost:5173/about` to view the Karnataka legal framework and statutory citations overview.
3. **Help & Statutory FAQs (`/help`)**:
   - Navigate to `http://localhost:5173/help` to view frequently asked cooperative governance questions.

---

### 2. Farmer Portal Features (Log in as `farmer@example.com`)
1. **Farmer Dashboard (`/farmer/dashboard`)**:
   - View summary metric cards: Membership Status (`Active`), Land Registered (`6.5 Acres`), Applications, and Grievances.
   - Inspect the upcoming AGM notice card and seasonal input subsidy alert.
2. **Land & Member Profile (`/farmer/profile`)**:
   - Inspect agricultural landholdings, survey numbers, soil type, and primary crops (Paddy, Sugarcane).
3. **Membership Card (`/farmer/membership`)**:
   - View digital membership pass with share capital, admission date, and cooperative status.
4. **Support Applications (`/farmer/applications`)**:
   - View submitted loan and subsidy applications with review timelines and document statuses.
5. **Grievance Redressal (`/farmer/complaints`)**:
   - View grievance history and submit a new complaint to society secretary.
6. **Society Notices (`/farmer/notices`)**:
   - View official circulars and upcoming General Body Meeting (AGM) agenda.
7. **Farmer Legal Policy Assistant (`/farmer/chatbot`)**:
   - Click any suggested question (e.g. *"What documents are required for membership?"*) or type a custom question.
   - Verify the AI returns zero-hallucination statutory excerpts with citation pills (Act 1959 / Rules 2013, section number, page number, confidence score).

---

### 3. Office Staff / Secretary Portal (Log in as `staff@example.com`)
1. **Staff Dashboard (`/staff/dashboard`)**:
   - View society-level metrics: Active Members (20+), Pending Applications, Compliance Health Score, and Scheduled Meetings.
2. **Member Register & Scrutiny (`/staff/members`)**:
   - Search and inspect registered farmer member records, land records, and share capital ledgers.
3. **Membership Applications (`/staff/applications`)**:
   - Review pending applications. Test the **"Approve"** and **"Reject"** actions with statutory verification.
4. **Statutory Document Verification (`/staff/documents`)**:
   - View uploaded bye-laws and official legislation.
   - Click **`👁️ View`** to open the original PDF inline in the browser tab.
   - Click **`⬇️ Download`** to stream and save the PDF file to disk.
5. **Statutory Compliance Checklist Engine (`/staff/compliance`)**:
   - View 16 automated statutory compliance checks across 10 categories (Registration, Membership, Meetings, Governance, Records, Audit, Returns, Bye-laws, Complaints, Loans).
   - Filter by `PASS`, `NEEDS_REVIEW`, and `MISSING`.
   - Click **"Run Check"** on any item to update verification status and attach evidence document.
6. **Meetings & Resolutions Manager (`/staff/meetings`)**:
   - Inspect meeting history (AGMs, Board Meetings). View quorum status, agendas, and adopted statutory resolutions.
7. **Statutory Audit Preparation (`/staff/audit`)**:
   - Prepare financial year audit packages in accordance with Section 63 of the Act.
8. **Grievance Resolution (`/staff/complaints`)**:
   - Review member complaints and update resolution status.
9. **Staff Legal Assistant (`/staff/chatbot`)**:
   - Ask complex governance queries (e.g. *"What is the notice period required for calling a general body meeting?"*).

---

### 4. Admin & Registrar Oversight Portal (Log in as `admin@example.com`)
1. **Statewide Dashboard (`/admin/dashboard`)**:
   - Statewide analytics across all cooperative societies, aggregate compliance health, and document registry.
2. **User & RBAC Management (`/admin/users`)**:
   - View all registered users across societies.
   - Test changing role privileges (Farmer, Staff, Compliance Officer, Admin).
   - Click **"Create New User"** to add a new portal user.
3. **Societies Directory (`/admin/societies`)**:
   - View registered societies (Mandya PACS, Malnad FPO, Raitha Seva Souharda).
   - Register new cooperative societies with district, taluk, and bye-law version.
4. **RAG Knowledge Base & Statutory Vector Store (`/admin/knowledge-base`)**:
   - View live vector index metrics (338 chunks indexed).
   - Test the **"Re-index Pipeline"** button to trigger automated document ingestion.
   - Test the **"Run RAG Benchmark"** button to execute the 31-query legal benchmark directly in the browser and inspect the visual accuracy table.
   - View and download authoritative Acts (1959 Act, 2013 Rules, 1997 Souharda Act).
5. **Statewide Reports & Exports (`/admin/reports`)**:
   - View compliance summaries and export governance reports.
6. **Immutable Audit Activity Trail (`/admin/activity`)**:
   - Inspect the tamper-evident audit log recording every user action, login, and compliance change.
7. **System Configuration (`/admin/settings`)**:
   - Configure statutory rules, threshold settings, and optional LLM parameters.

---

## 🧪 How to Test All Project Components

The project includes four automated testing suites covering backend APIs, RAG grounding, frontend build, and complete end-to-end integration:

### 1. Run the End-to-End System Feature Verification (All Portals)
Executes end-to-end tests against both active servers, verifying frontend availability, backend health, multi-role authentication, Farmer portal endpoints, Staff compliance engine, document streaming, Admin RBAC, and RAG evaluation:

```bash
# In the project root with the virtual environment activated:
python tests/e2e/test_system_features.py
```

**Expected Result:**
```text
==================================================================
  AI POLICY INTELLIGENCE & GOVERNANCE COMPLIANCE SYSTEM
           END-TO-END FEATURE VERIFICATION SUITE
==================================================================
1. [PASS] Frontend Vite Application is live at http://127.0.0.1:5173 (HTTP 200)
2. [PASS] Backend FastAPI Health: {'status': 'ok', 'database': 'connected', 'rag': 'ready'}
3. [PASS] Auth: Role 'farmer' logged in successfully -> User: Anil Hegde (Farmer)
3. [PASS] Auth: Role 'staff' logged in successfully -> User: Asha Hegde (Secretary)
3. [PASS] Auth: Role 'admin' logged in successfully -> User: State Cooperative Registrar (Admin)
4a. [PASS] Farmer Member Data: HTTP 200, 1 member record(s) accessible
4b. [PASS] Farmer Applications: HTTP 200, 1 application(s)
4c. [PASS] Farmer Grievance Redressal: HTTP 200, 7 grievance(s)
5. [PASS] RAG Legal Policy Chatbot (/api/chat): HTTP 200
   - Intent: membership
   - Legal Citations Count: 5
6a. [PASS] Staff Statutory Compliance Engine (/api/compliance): HTTP 200
   - Total Checks: 16 (Compliance Rate: 56.2%)
6b. [PASS] Staff Meetings & Resolutions (/api/meetings): HTTP 200, 18 meeting(s)
7. [PASS] Statutory Document Management (/api/documents): 8 documents registered
   - 'Karnataka Co-operative Societies Act, 1959': View & Download OK
   - 'Karnataka Co-operative Societies Rules, 2013': View & Download OK
   - 'Karnataka Souharda Sahakari Act, 1997': View & Download OK
8a. [PASS] Admin RBAC User Management (/api/admin/users): HTTP 200, 12 user(s)
8b. [PASS] Admin Cooperative Societies (/api/admin/societies): HTTP 200, 3 society/societies
9a. [PASS] Admin RAG Knowledge Base Stats: ready (338 chunks indexed)
9b. [PASS] Admin RAG Legal Benchmark Suite (/api/rag/evaluate): HTTP 200
   - Passed: 31/31 (100%)
   - Source Hit Rate: 100.0%
   - Citation Correctness: 100.0%
   - Hallucination Rate: 0.0%
==================================================================
   ALL PORTALS & APPLICATION FEATURES SUCCESSFULLY VERIFIED!
==================================================================
```

---

### 2. Run the Complete Backend Unit & Integration Test Suite (62 Tests)
Executes all unit and integration tests across Authentication, RBAC, Member Records, Applications, Document Scrutiny, Compliance Checklists, Meetings, Audits, Complaints, and RAG endpoints:

```bash
# In the project root with the virtual environment activated:
pytest tests/backend/test_suite.py -q
```

**Expected Result:**
```text
62 passed, 150 warnings in 18.80s (100% Passed)
```

---

### 3. Run the Legal RAG Grounding Benchmark (31 Queries)
Evaluates whether the RAG engine retrieves accurate legal sources, extracts correct statutory sections, and correctly abstains on out-of-domain questions with zero hallucination:

```bash
backend\venv\Scripts\python.exe -c "from backend.app.rag.vector_store import HybridVectorStore; from backend.app.rag.intent_classifier import IntentClassifier; from backend.app.rag.generator import RAGPolicyAssistant; from backend.app.rag.evaluation import run_rag_evaluation; s=HybridVectorStore(); i=IntentClassifier(); a=RAGPolicyAssistant(s, i); r=run_rag_evaluation(a); print('Passed:', r['passed'], '/', r['total_queries'], '(100%), Hit Rate:', r['source_hit_rate'], '%')"
```

**Expected Output:**
```text
Passed: 31 / 31 (100%), Hit Rate: 100.0 %
```

---

### 4. Run Frontend Type Checking & Production Build
Verifies that all TypeScript types, React components, and asset bundles compile without syntax or type errors:

```bash
cd frontend
npm run build
```

**Expected Result:**
```text
✓ 2552 modules transformed.
dist/index.html                   0.45 kB
dist/assets/index.css            50.07 kB
dist/assets/index.js            867.29 kB
✓ built in 2.26s
```

---

### 5. Automated Health Check Verification
Verify that the backend is responding and healthy:
```bash
curl http://localhost:8000/health
```
**Response:**
```json
{"status":"ok","database":"connected","rag":"ready"}
```

---

## 📄 Document Access, Downloading & Viewing Guide

If you previously encountered issues downloading or viewing statutory documents, follow the guide below. Full viewing and streaming download features are integrated into both the UI and REST API.

### 1. View & Download Directly in the Web UI

#### A. In the Staff Portal:
1. Log in as **Staff** (`staff@example.com` / `Demo@123`).
2. Go to **Document Verification** (`/staff/documents`) from the sidebar.
3. Scroll to the **"Registered Authoritative Documents in System"** table.
4. For any statutory document (Act 1959, Rules 2013, Souharda 1997) or uploaded bye-law:
   - Click **`👁️ View`**: Opens the original PDF file inline in a new browser tab.
   - Click **`⬇️ Download`**: Directly downloads the PDF file to your local computer.
   - Click **`↗️ External Link`**: Opens the official government gazette or portal source.

#### B. In the Admin Knowledge Base:
1. Log in as **Admin** (`admin@example.com` / `Demo@123`).
2. Navigate to **Knowledge Base** (`/admin/knowledge-base`).
3. Scroll down to **"Configured Authoritative Statutory Ingestion Sources"**.
4. Each source card contains dedicated **`👁️ View`** and **`⬇️ Download`** buttons.

---

### 2. View & Download via Direct API Endpoints

You can also view or download documents directly in your browser or through tools like `curl` and Postman without logging into the UI:

| Action | Endpoint URL | Behavior | Example |
|---|---|---|---|
| **View PDF Inline** | `GET /api/documents/{id}/view` | Streams PDF with `inline` disposition for direct browser viewing | `http://localhost:8000/api/documents/1/view` |
| **Download PDF File** | `GET /api/documents/{id}/download` | Prompts browser to download as file attachment | `http://localhost:8000/api/documents/1/download` |
| **View by Source ID** | `GET /api/documents/source/{source_id}/view` | View by permanent identifier | `http://localhost:8000/api/documents/source/SRC_ACT1959/view` |
| **Download by Source ID**| `GET /api/documents/source/{source_id}/download` | Download by permanent identifier | `http://localhost:8000/api/documents/source/SRC_ACT1959/download` |
| **List All Documents** | `GET /api/documents` | Returns metadata, chunk count, file status (`has_file`) | `http://localhost:8000/api/documents` |

**Pre-registered Statutory Source IDs:**
- `SRC_ACT1959`: *The Karnataka Co-operative Societies Act, 1959*
- `SRC_RULES`: *The Karnataka Co-operative Societies Rules, 2013*
- `SRC_SOUHARDA`: *The Karnataka Souharda Sahakari Act, 1997*

---

### 3. Troubleshooting: "Unable to Download or View Documents"

If you see an error when trying to view or download a document, check the following:

#### A. Verify Pre-bundled Offline PDFs Exist on Disk
The repository already includes the authoritative statutory documents in the `knowledge_base/documents/` folder:
```
knowledge_base/
└── documents/
    ├── Karnataka_Cooperative_Societies_Act_1959.pdf     (1.38 MB)
    ├── Karnataka_Cooperative_Societies_Rules_2013.pdf    (1.34 MB)
    ├── Karnataka_Souharda_Sahakari_Act_1997.pdf         (224 KB)
    └── test_resolution.pdf                              (876 B)
```
- Ensure these files are located inside `knowledge_base/documents/`.
- If any file was accidentally deleted, re-run the setup script:
  ```bash
  python scripts/setup_knowledge_base.py
  ```

#### B. Re-sync Database Records & Index
If the database was reset or created empty, re-run the seeder to link the document file paths:
```bash
python backend/scripts/seed_demo.py
```
This registers all files into the SQLite database table `legal_documents` and populates the `file_path` column.

#### C. System Application Control / Windows Security Policy Resilience
On some Windows 11 machines with Smart App Control or Windows Defender Application Control (WDAC), compiled C-extensions (such as `scipy` or `sklearn` DLLs) in virtual environments can be blocked (`ImportError: DLL load failed while importing _traversal: An Application Control policy has blocked this file`).

The system includes an automatic, pure-Python TF-IDF vectorizer fallback that seamlessly takes over whenever `sklearn` is blocked or unavailable. This ensures the application and RAG engine run reliably without requiring policy overrides or administrator elevation.

---

## ⚙️ Environment Configuration

Copy `.env.example` to `.env` to customize settings:

```env
# Database Configuration (Defaults to local SQLite)
DATABASE_URL=sqlite:///./backend/cooperative_governance.db
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/cooperative_db

# Security
SECRET_KEY=supersecretjwtkeyforcooperativesystem2026

# Optional External LLM Integration (OpenAI / Azure / Local Ollama)
# If left blank, the system operates in local deterministic zero-hallucination mode
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=

# Vector & Knowledge Base Directory
VECTOR_DB_PATH=./knowledge_base/embeddings

# Allowed CORS Origins
CORS_ORIGINS=http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173
```

---

## 🛠️ Common Troubleshooting & FAQ

1. **Port 8000 is already in use or `[WinError 10013]` Socket Access Forbidden:**
   This happens if a previous Uvicorn instance is still holding port 8000.
   - Find the process ID holding port 8000:
     ```powershell
     netstat -ano | findstr :8000
     ```
   - Kill the process by its PID (e.g., if PID is `96072`):
     ```cmd
     taskkill /PID 96072 /F
     ```
   - Alternatively, launch on a different port:
     ```bash
     python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8080
     ```
     *(Then set `VITE_API_URL=http://localhost:8080` in `frontend/.env`)*

2. **Port 5173 is already in use:**
   ```bash
   npm run dev -- --port 3000
   ```

3. **Resetting Demo Data:**
   The seeder is idempotent. Run `python backend/scripts/seed_demo.py` at any time to restore test accounts, compliance issues, and legal documents without duplicating records.

4. **Browser PDF viewer shows blank page:**
   Check browser settings for PDF handling (ensure PDF viewing is allowed or use the **"Download"** button to view the file in Adobe Acrobat or your default PDF reader).

---

## 📜 Academic & Legal Disclaimer
This project is developed as an academic and administrative decision-support tool. It assists cooperative society personnel, secretaries, and farmers in navigating the Karnataka Co-operative Societies Act, 1959 and applicable statutory rules. It does **not** constitute formal legal counsel.
