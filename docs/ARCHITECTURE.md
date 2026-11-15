# System Architecture

## AI-Powered Policy Intelligence and Governance Compliance System for Cooperative Societies

### High-Level Architecture Overview

```
+-------------------------------------------------------------------------------+
|                             CLIENT / FRONTEND                                 |
|      (React 19 + TypeScript + Vite + Tailwind CSS + Lucide + Recharts)       |
|                                                                               |
|   +-------------------+  +-------------------+  +-------------------------+   |
|   |  Farmer Module    |  |  Staff Module     |  |  Admin Oversight Module |   |
|   |  - Land & Profile |  |  - Members Dir    |  |  - Multi-Society View   |   |
|   |  - Applications   |  |  - App Scrutiny   |  |  - RAG Knowledge Base   |   |
|   |  - Grievances     |  |  - Doc Analyzer   |  |  - Compliance Matrix    |   |
|   |  - Meeting Notice |  |  - Rule Check     |  |  - Audit Oversight      |   |
|   |  - Policy Chatbot |  |  - Resolution Log |  |  - CSV/Report Generator |   |
|   +-------------------+  +-------------------+  +-------------------------+   |
+---------------------------------------+---------------------------------------+
                                        | (REST APIs with JWT Bearer Auth)
+---------------------------------------v---------------------------------------+
|                             FASTAPI BACKEND                                   |
|                                                                               |
|   +-------------------+  +-------------------+  +-------------------------+   |
|   |  Auth & Security  |  |  Compliance Engine|  |  RAG Policy Assistant   |   |
|   |  - JWT Tokens     |  |  - Rules Evaluator|  |  - Query Preprocessor   |   |
|   |  - Direct Bcrypt  |  |  - Evidence Match |  |  - Intent Classifier    |   |
|   |  - RBAC Guards    |  |  - Remediation    |  |  - Zero-Hallucination   |   |
|   +-------------------+  +-------------------+  +-------------------------+   |
|                                                                               |
|   +-----------------------------------------------------------------------+   |
|   |                         Document Analysis Engine                      |   |
|   |  - PyMuPDF Page Text Extraction & Section Detection                   |   |
|   |  - Checklist Field Verification (Notice, Resolution, Membership)      |   |
|   |  - Bye-laws vs. KCS Act 1959 / Rules 2013 Comparative Engine         |   |
|   +-----------------------------------------------------------------------+   |
+---------------------------------------+---------------------------------------+
                                        |
+---------------------------------------v---------------------------------------+
|                         DATA & KNOWLEDGE LAYERS                               |
|                                                                               |
|   +------------------------------------+  +-------------------------------+   |
|   |        Relational Database         |  |      Hybrid Vector Store      |   |
|   |  - SQLite (Production PostgreSQL   |  |  - TF-IDF + Cosine Sim        |   |
|   |    Drop-in compatible)             |  |  - Section Number Boost       |   |
|   |  - 22 Tables (Members, Loans,      |  |  - Configurable Top-K (5)     |   |
|   |    Meetings, Compliance, Audits)   |  |  - 338 Verified Legal Chunks  |   |
|   +------------------------------------+  +-------------------------------+   |
|                                                                               |
|   +-----------------------------------------------------------------------+   |
|   |                     Authoritative Statutory Corpus                    |   |
|   |  1. Karnataka Co-operative Societies Act, 1959 (188 Sections)         |   |
|   |  2. Karnataka Co-operative Societies Rules, 2013 Amendment            |   |
|   |  3. Karnataka Souharda Sahakari Act, 1997                             |   |
|   +-----------------------------------------------------------------------+   |
+-------------------------------------------------------------------------------+
```

### RAG Ingestion & Grounding Pipeline

1. **PDF Acquisition & Parsing**: PyMuPDF (`pymupdf`) extracts text stream, page numbers, and structural headers from authentic statutory PDFs.
2. **Section Detection & Normalization**: Regex engine identifies sections, rules, chapters, and statutory headers. Text is normalized and cleaned.
3. **Chunking with Citation Metadata**: Chunks of 700 characters with 150 characters overlap retain full provenance (`source_id`, `document_name`, `section_or_rule`, `page_number`, `topic`, `source_url`).
4. **Vector Indexing**: TF-IDF n-gram vectorizer builds a persistent sparse matrix and vocabulary index stored in `knowledge_base/embeddings/`.
5. **Hybrid Search with Section Boosting**: Queries mentioning specific sections (e.g., "Section 16", "Section 70", "Rule 14") receive a deterministic boost alongside cosine similarity.
6. **Zero-Hallucination Synthesis**:
   - Queries with insufficient similarity (< 0.05) or out-of-domain terms return: *"I could not find sufficient supporting information in the configured knowledge base."*
   - Valid legal queries output the exact explanatory answer, source document, section/rule locator, page number, verbatim excerpt, and the statutory disclaimer.
