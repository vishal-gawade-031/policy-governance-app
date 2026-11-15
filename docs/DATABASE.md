# Database Schema & Data Dictionary

## Overview
The application uses an enterprise relational database structure implemented via SQLAlchemy ORM. In development and local demonstration mode, it uses SQLite (`backend/cooperative_governance.db`). In production, it connects seamlessly to PostgreSQL via `DATABASE_URL`.

---

## Entity Relationship Summary

```
                      +-------------------+
                      |     societies     |
                      +---------+---------+
                                | 1
                                |
                +---------------+---------------+
                | n                             | n
        +-------v-------+               +-------v-------+
        |     users     |               |   meetings    |
        +-------+-------+               +-------+-------+
                | 1                             | 1
        +-------v-------+               +-------v-------+
        |    members    |               |  resolutions  |
        +-------+-------+               +---------------+
                | 1
    +-----------+-----------+
    | n                     | n
+---v---+               +---v---+
| loans |               | crops |
+-------+               +-------+
```

---

## Table Definitions

### 1. `societies`
Stores cooperative society profiles.
- `id` (VARCHAR, PK)
- `registration_number` (VARCHAR, Unique, Indexed)
- `name` (VARCHAR)
- `society_type` (VARCHAR) - PACS, FPO, Souharda Sahakari
- `district`, `taluk`, `state` (VARCHAR)
- `registered_date` (DATETIME)
- `status` (VARCHAR) - ACTIVE, INACTIVE

### 2. `users`
System user accounts for authentication and RBAC.
- `id` (VARCHAR, PK)
- `email` (VARCHAR, Unique, Indexed)
- `hashed_password` (VARCHAR)
- `full_name` (VARCHAR)
- `phone` (VARCHAR)
- `role` (VARCHAR) - `farmer`, `staff`, `admin`, `compliance_officer`
- `society_id` (VARCHAR, FK -> `societies.id`)
- `is_active` (BOOLEAN)
- `created_at` (DATETIME)

### 3. `members`
Farmer member registry with landholding and cooperative share details.
- `id` (VARCHAR, PK)
- `user_id` (VARCHAR, FK -> `users.id`, Nullable)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `member_number` (VARCHAR, Unique, Indexed)
- `full_name`, `phone`, `village` (VARCHAR)
- `land_holding_acres` (FLOAT)
- `shares_count` (INTEGER)
- `membership_status` (VARCHAR) - ACTIVE, PENDING, SUSPENDED

### 4. `crop_activities`
Seasonal crop and cultivation records.
- `id` (VARCHAR, PK)
- `member_id` (VARCHAR, FK -> `members.id`)
- `crop_season` (VARCHAR) - Kharif, Rabi, Summer
- `crop_name` (VARCHAR) - Paddy, Sugarcane, Ragi, Maize
- `area_acres` (FLOAT)
- `input_support_status` (VARCHAR)

### 5. `loans`
Cooperative credit and KCC loan records.
- `id` (VARCHAR, PK)
- `member_id` (VARCHAR, FK -> `members.id`)
- `loan_type` (VARCHAR) - Short Term Crop Loan, Medium Term Agri
- `amount` (FLOAT)
- `sanction_date` (DATETIME)
- `repayment_status` (VARCHAR) - CURRENT, OVERDUE, REPAID

### 6. `membership_applications`
Scrutiny workflow for aspiring members.
- `id` (VARCHAR, PK)
- `applicant_name`, `phone`, `village` (VARCHAR)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `land_holding_acres` (FLOAT)
- `status` (VARCHAR) - SUBMITTED, UNDER_REVIEW, APPROVED, REJECTED
- `submitted_date`, `reviewed_date` (DATETIME)
- `remarks` (TEXT)

### 7. `member_documents`
Verification checklist documents uploaded by members.
- `id` (VARCHAR, PK)
- `application_id` (VARCHAR, FK -> `membership_applications.id`)
- `document_name` (VARCHAR) - Aadhaar, RTC Pahani, Photo
- `file_path` (VARCHAR)
- `verification_status` (VARCHAR) - VERIFIED, MISSING, REJECTED

### 8. `legal_documents`
Registry of authoritative laws, circulars, and bye-laws.
- `id` (VARCHAR, PK)
- `document_name` (VARCHAR)
- `document_type` (VARCHAR) - STATUTE, RULES, BYELAWS, CIRCULAR
- `jurisdiction` (VARCHAR) - Karnataka
- `effective_date` (VARCHAR)
- `file_path` (VARCHAR)

### 9. `legal_chunks`
Vector knowledge-base index storage.
- `id` (VARCHAR, PK)
- `document_id` (VARCHAR, FK -> `legal_documents.id`)
- `chunk_id` (VARCHAR, Unique, Indexed)
- `chapter`, `section`, `subsection` (VARCHAR)
- `page_number` (INTEGER)
- `topic` (VARCHAR)
- `text_content` (TEXT)

### 10. `compliance_requirements`
Catalogue of statutory obligations under Karnataka Co-operative Societies Act 1959.
- `id` (VARCHAR, PK)
- `category` (VARCHAR) - Registration, Meetings, Audit, Records
- `title`, `description` (TEXT)
- `statutory_reference` (VARCHAR) - E.g. "KCS Act 1959, Section 27"
- `frequency` (VARCHAR) - ANNUAL, MONTHLY, EVENT_BASED

### 11. `compliance_checks`
Society-level compliance status assessments.
- `id` (VARCHAR, PK)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `requirement_id` (VARCHAR, FK -> `compliance_requirements.id`)
- `status` (VARCHAR) - PASS, NEEDS_REVIEW, MISSING, PENDING
- `evidence_text` (TEXT)
- `evaluated_at` (DATETIME)

### 12. `compliance_issues`
Remediation and corrective action tracker.
- `id` (VARCHAR, PK)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `category` (VARCHAR)
- `description` (TEXT)
- `severity` (VARCHAR) - LOW, MEDIUM, HIGH
- `assigned_to` (VARCHAR, FK -> `users.id`)
- `due_date` (DATETIME)
- `status` (VARCHAR) - OPEN, IN_PROGRESS, RESOLVED, CLOSED

### 13. `meetings`
Governance meetings log (AGM, SGBM, Board).
- `id` (VARCHAR, PK)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `meeting_type` (VARCHAR) - ANNUAL_GENERAL_BODY, BOARD_MEETING
- `scheduled_date` (DATETIME)
- `location`, `status` (VARCHAR) - SCHEDULED, COMPLETED, CANCELLED
- `notice_days` (INTEGER) - Checked against 15-day statutory rule

### 14. `resolutions`
Board resolutions passed during meetings.
- `id` (VARCHAR, PK)
- `meeting_id` (VARCHAR, FK -> `meetings.id`)
- `resolution_number` (VARCHAR)
- `subject`, `resolution_text` (TEXT)
- `status` (VARCHAR) - PASSED, TABLED, REJECTED

### 15. `audit_records`
Statutory audit logs under Section 63 of KCS Act 1959.
- `id` (VARCHAR, PK)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `financial_year` (VARCHAR) - 2024-2025
- `audit_type` (VARCHAR) - STATUTORY_AUDIT
- `auditor_name` (VARCHAR)
- `audit_classification` (VARCHAR) - CLASS_A, CLASS_B
- `status` (VARCHAR) - COMPLETED, IN_PROGRESS, PENDING

### 16. `audit_issues`
Audit observations and auditor remarks.
- `id` (VARCHAR, PK)
- `audit_id` (VARCHAR, FK -> `audit_records.id`)
- `category`, `description` (TEXT)
- `severity` (VARCHAR)
- `remediation_due_date` (DATETIME)
- `status` (VARCHAR)

### 17. `complaints`
Grievance redressal ticketing system.
- `id` (VARCHAR, PK)
- `society_id` (VARCHAR, FK -> `societies.id`)
- `member_id` (VARCHAR, FK -> `members.id`)
- `category` (VARCHAR) - Credit, Inputs, Election, General
- `description` (TEXT)
- `status` (VARCHAR) - SUBMITTED, UNDER_REVIEW, ASSIGNED, IN_PROGRESS, RESOLVED, CLOSED
- `resolution_text` (TEXT)

### 18. `notifications`
Alerts and system notices.
- `id` (VARCHAR, PK)
- `user_id` (VARCHAR, FK -> `users.id`)
- `title`, `message` (TEXT)
- `type` (VARCHAR) - MEETING, AUDIT, COMPLIANCE, APPLICATION
- `is_read` (BOOLEAN)
- `created_at` (DATETIME)

### 19. `chat_sessions` & 20. `chat_messages`
Stores user queries, RAG context, and AI answers.
- `session_id`, `role`, `query`, `response`, `confidence`

### 21. `chat_sources`
Retrieved chunk citations and evidence linked to every chat message.

### 22. `activity_logs`
Immutable audit trail recording administrative actions, logins, role changes, and compliance updates.
