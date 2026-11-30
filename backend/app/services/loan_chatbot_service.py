import re
from typing import Dict, Any, Optional, List
from sqlalchemy.orm import Session
from backend.app.api.rag import vector_store
from backend.app.models.models import (
    LoanApplication,
    DocumentVerification,
    ScaleOfFinance,
    Role,
)


def _detect_kannada(text: str, requested_lang: str = "auto") -> bool:
    if requested_lang == "kn":
        return True
    if requested_lang == "en":
        return False
    # Check Unicode Kannada script range U+0C80..U+0CFF
    if any("\u0c80" <= ch <= "\u0cff" for ch in (text or "")):
        return True
    # Common Romanized Kannada words
    lowered = (text or "").lower()
    if any(w in lowered for w in ["kannada", "bele sala", "dakhalegalu", "arji", "sthiti"]):
        return True
    return False


class LoanChatbotService:
    """
    Multilingual (English & Kannada) AI Cooperative Crop Loan Assistant.
    Combines statutory RAG citations with live application/rule context.
    Advisory only: never promises loan approval or invents financial rates.
    """

    @staticmethod
    def answer_question(
        db: Session,
        user,
        question: str,
        language: str = "en",
        application_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        is_kn = False
        q_lower = (question or "").lower()

        # Retrieve live user loan application context if available
        latest_app: Optional[LoanApplication] = None
        if application_id:
            q_app = db.query(LoanApplication).filter(LoanApplication.application_id == application_id)
            if user.role == Role.FARMER:
                q_app = q_app.filter(LoanApplication.user_id == user.id)
            latest_app = q_app.first()
        elif user.role == Role.FARMER:
            latest_app = (
                db.query(LoanApplication)
                .filter(LoanApplication.user_id == user.id)
                .order_by(LoanApplication.submitted_at.desc())
                .first()
            )

        # Pull grounded statutory snippets from existing HybridVectorStore
        rag_hits = vector_store.search(query=question, top_k=3, threshold=0.12)
        sources: List[Dict[str, Any]] = [
            {
                "document_name": h.get("document_name", "KCS Statutory Knowledge Base"),
                "section": h.get("section_or_rule"),
                "page": h.get("page_number"),
                "excerpt": (h.get("text", "") or "")[:260],
                "score": round(float(h.get("score", 0.0)), 3),
                "source_url": h.get("source_url"),
            }
            for h in rag_hits
        ]

        disclaimer = (
            "ಸೂಚನೆ: ಇದು ಮಾಹಿತಿ ಸಹಾಯಕರ ಸಲಹೆ ಮಾತ್ರ. ಸಾಲದ ಮಂಜೂರಾತಿಗೆ ಅಧಿಕೃತ ಸಹಕಾರಿ ಸಂಘದ ಅಧಿಕಾರಿಯ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ ಮತ್ತು ಯಾವುದೇ ಸಾಲ ಮಂಜೂರಾತಿ ಭರವಸೆ ನೀಡಲಾಗುವುದಿಲ್ಲ."
            if is_kn
            else "Advisory Disclaimer: This assistant provides informational guidance only. Final loan eligibility and sanction require authorized officer verification; approval is never guaranteed."
        )

        # 1. Documents Required
        if any(
            k in q_lower
            for k in ["document", "documents", "upload", "aadhaar", "rtc", "pahani", "mutation", "passbook", "ದಾಖಲೆ", "ದಾಖಲೆಗಳು"]
        ):
            answer = (
                "### ಬೆಳೆ ಸಾಲಕ್ಕೆ ಅಗತ್ಯವಿರುವ ದಾಖಲೆಗಳು:\n"
                "1. **ಆಧಾರ್ ಕಾರ್ಡ್ (Aadhaar Card)** – ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ\n"
                "2. **ಆರ್‌ಟಿಸಿ / ಪಹಣಿ (RTC / Pahani)** – ಜಮೀನು ಮಾಲೀಕತ್ವ ಮತ್ತು ಸರ್ವೆ ನಂಬರ್ ವಿವರ\n"
                "3. **ಮ್ಯುಟೇಶನ್ ದಾಖಲೆ (Mutation Document)** – ಭೂ ದಾಖಲೆ ವರ್ಗಾವಣೆ ವಿವರ\n"
                "4. **ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್ (Bank Passbook)** – ಖಾತೆ ಮತ್ತು ಐಎಫ್‌ಎಸ್‌ಸಿ ವಿವರ\n"
                "5. **ಬೆಳೆ ವಿವರ ದಾಖಲೆ (Crop Details)** – ಬೆಳೆಯುವ ಬೆಳೆ ಮತ್ತು ವಿಸ್ತೀರ್ಣ\n"
                "6. **ಇತರೆ ಪೂರಕ ದಾಖಲೆಗಳು (Other Supporting Docs)** – ಐಚ್ಛಿಕ (ಉದಾ: ನೀರಾವರಿ ಪ್ರಮಾಣಪತ್ರ)\n\n"
                "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ನಂತರ ಸಿಬ್ಬಂದಿ AI OCR ವರದಿಯನ್ನು ಪರಿಶೀಲಿಸುತ್ತಾರೆ."
                if is_kn
                else "### Required Documents for a Crop Loan Application:\n"
                "1. **Aadhaar Card** – Farmer identity verification (stored masked)\n"
                "2. **RTC / Pahani** – Record of Rights, Tenancy, and Crops showing Survey Number & extent\n"
                "3. **Mutation Document** – Land ownership transfer extract\n"
                "4. **Bank Passbook** – Account details for verification\n"
                "5. **Crop Details Document** – Supporting record for cultivated crop and area\n"
                "6. **Other Supporting Documents** *(Optional)* – Irrigation certificate, lease/tax receipt\n\n"
                "Supported formats: **PDF, PNG, JPG, JPEG** (up to 5 MB each). Staff review all AI OCR extractions manually."
            )
            return {
                "answer": answer,
                "intent": "crop_loan_documents",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # 2. How to apply
        if any(k in q_lower for k in ["how do i apply", "how to apply", "apply", "new crop loan", "ಅರ್ಜಿ", "ಹೇಗೆ ಸಲ್ಲಿಸಬೇಕು"]):
            answer = (
                "### ಬೆಳೆ ಸಾಲಕ್ಕೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ:\n"
                "1. **Crop Loans** ಪುಟಕ್ಕೆ ಹೋಗಿ ಮತ್ತು **Apply for Crop Loan** ಬಟನ್ ಕ್ಲಿಕ್ ಮಾಡಿ.\n"
                "2. ನಿಮ್ಮ ಹೆಸರು, ಜಿಲ್ಲೆ, ತಾಲೂಕು, ಗ್ರಾಮ, ಸರ್ವೆ ನಂಬರ್, ಜಮೀನು ವಿಸ್ತೀರ್ಣ (ಎಕರೆ), ಬೆಳೆ ಪ್ರಕಾರ, ನೀರಾವರಿ ವಿವರ ಮತ್ತು ಕೇಳುವ ಸಾಲದ ಮೊತ್ತವನ್ನು ನಮೂದಿಸಿ.\n"
                "3. ಅರ್ಜಿ ಸಲ್ಲಿಸಿದ ನಂತರ ನಿಮಗೆ ವಿಶಿಷ್ಟ **Application ID (ಉದಾ: CL-2026-XXXX)** ಸಿಗುತ್ತದೆ.\n"
                "4. ಅಗತ್ಯವಿರುವ ಎಲ್ಲಾ ದಾಖಲೆಗಳನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. ತಕ್ಷಣವೇ AI ದಾಖಲೆ ಪರಿಶೀಲನೆ ಮತ್ತು ಅಂದಾಜು ಸಾಲದ ಅರ್ಹತೆ ಲೆಕ್ಕಾಚಾರ ಲಭ್ಯವಾಗುತ್ತದೆ."
                if is_kn
                else "### How to Apply for a Crop Loan:\n"
                "1. Open **Crop Loans** from your Farmer navigation menu and select **New Crop Loan Application**.\n"
                "2. Enter your personal details, **District, Taluk, Village**, **Survey Number**, total land area, **Crop Type**, cultivated area, irrigation type, existing loans (if any), and requested amount.\n"
                "3. Submit to receive a unique **Loan Application ID** (e.g., `CL-2026-XXXX`).\n"
                "4. Upload the 5 mandatory documents (+ optional supporting docs). The system runs indicative Scale of Finance eligibility calculation and AI OCR checks for staff review."
            )
            return {
                "answer": answer,
                "intent": "crop_loan_apply",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # 3 & 4. Check status OR Why pending
        if any(k in q_lower for k in ["status", "pending", "why", "track", "progress", "ಸ್ಥಿತಿ", "ಬಾಕಿ", "ಏಕೆ"]):
            live_line = ""
            if latest_app:
                latest_ver = (
                    db.query(DocumentVerification)
                    .filter(DocumentVerification.loan_application_id == latest_app.id)
                    .order_by(DocumentVerification.id.desc())
                    .first()
                )
                extra_reason = ""
                if latest_ver:
                    if latest_ver.overall_status == "MISSING_DOCUMENTS":
                        extra_reason = (
                            "\n- **ಕಾರಣ:** ಕೆಲವು ಕಡ್ಡಾಯ ದಾಖಲೆಗಳು ಅಪ್‌ಲೋಡ್ ಆಗಿಲ್ಲ."
                            if is_kn
                            else "\n- **Reason:** Mandatory documents are still missing."
                        )
                    elif latest_ver.overall_status == "MISMATCH_DETECTED":
                        extra_reason = (
                            "\n- **ಕಾರಣ:** ಅರ್ಜಿ ವಿವರಗಳು ಮತ್ತು ದಾಖಲೆಗಳಲ್ಲಿನ OCR ಮಾಹಿತಿಯಲ್ಲಿ ವ್ಯತ್ಯಾಸ ಕಂಡುಬಂದಿದೆ. ಸಿಬ್ಬಂದಿ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿದೆ."
                            if is_kn
                            else "\n- **Reason:** Mismatches were flagged between your form and uploaded document extractions; awaiting staff verification."
                        )
                    elif latest_ver.requires_human_review:
                        extra_reason = (
                            "\n- **ಕಾರಣ:** ದಾಖಲೆಗಳು ಸಹಕಾರಿ ಸಂಘದ ಸಿಬ್ಬಂದಿ ಮತ್ತು ಕ್ಷೇತ್ರ ಪರಿಶೀಲನೆಗಾಗಿ ಕಾಯುತ್ತಿವೆ."
                            if is_kn
                            else "\n- **Reason:** Application is awaiting manual staff verification / field inspection."
                        )
                live_line = (
                    f"\n\n**ನಿಮ್ಮ ಇತ್ತೀಚಿನ ಅರ್ಜಿ ({latest_app.application_id}):**\n"
                    f"- ಪ್ರಸ್ತುತ ಸ್ಥಿತಿ: **{latest_app.status}**\n"
                    f"- ಕೇಳಿದ ಮೊತ್ತ: ₹{latest_app.requested_amount:,.2f} | ಮಂಜೂರಾದ ಮೊತ್ತ: ₹{latest_app.sanctioned_amount:,.2f}"
                    f"{extra_reason}"
                    if is_kn
                    else f"\n\n**Your Latest Application (`{latest_app.application_id}`):**\n"
                    f"- Current Status: **{latest_app.status}**\n"
                    f"- Field Verification: **{latest_app.field_verification_status}**\n"
                    f"- Requested: ₹{latest_app.requested_amount:,.2f} | Sanctioned: ₹{latest_app.sanctioned_amount:,.2f}"
                    f"{extra_reason}"
                )

            answer = (
                "### ಸಾಲದ ಅರ್ಜಿಯ ಸ್ಥಿತಿ ಮತ್ತು ಬಾಕಿ ಇರಲು ಕಾರಣಗಳು:\n"
                "ನಿಮ್ಮ **Crop Loans** ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಅರ್ಜಿಯ ಸ್ಥಿತಿಯನ್ನು ನೇರವಾಗಿ ನೋಡಬಹುದು:\n"
                "- **Submitted / Under Verification**: ಸಿಬ್ಬಂದಿ ದಾಖಲೆಗಳನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದ್ದಾರೆ.\n"
                "- **Documents Required**: ಕಡ್ಡಾಯ ದಾಖಲೆಗಳು ಬಾಕಿ ಇವೆ ಅಥವಾ ಸ್ಪಷ್ಟವಾಗಿಲ್ಲ.\n"
                "- **Field Verification Pending**: ಜಮೀನು/ಬೆಳೆ ಕ್ಷೇತ್ರ ಪರಿಶೀಲನೆ ಬಾಕಿ ಇದೆ.\n"
                "- **Recommended for Approval**: ಅಧಿಕೃತ ಅಧಿಕಾರಿಯ ಅಂತಿಮ ಅನುಮೋದನೆಗೆ ಕಳಿಸಲಾಗಿದೆ.\n"
                "- **Approved / Disbursed**: ಮಂಜೂರಾದ ನಂತರ ಪ್ರತ್ಯೇಕವಾಗಿ ಹಣ ಜಮೆಯಾಗುತ್ತದೆ."
                f"{live_line}"
                if is_kn
                else "### Checking Loan Status & Common Reasons for Pending Applications:\n"
                "Open **Crop Loans** in the Farmer portal to track your real-time stage:\n"
                "1. **Submitted / Under Verification** – Society staff are reviewing your uploaded records & OCR report.\n"
                "2. **Documents Required** – One or more mandatory documents (Aadhaar, RTC, Mutation, Passbook, Crop Details) are missing or flagged for mismatch.\n"
                "3. **Field Verification Pending** – Physical land/crop check by society staff is in progress.\n"
                "4. **Recommended for Approval** – Verification completed; awaiting Society Manager / Authorized Officer decision.\n"
                "5. **Approved / Disbursed** – Sanctioned first charge recorded; disbursement happens separately upon release."
                f"{live_line}"
            )
            return {
                "answer": answer,
                "intent": "crop_loan_status",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # 5. What is Scale of Finance
        if any(k in q_lower for k in ["scale of finance", "sof", "dltc", "rate per acre", "ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್", "ದರ"]):
            sample_rules = (
                db.query(ScaleOfFinance)
                .filter(ScaleOfFinance.is_active == True)
                .order_by(ScaleOfFinance.district.asc())
                .limit(5)
                .all()
            )
            rules_md = ""
            if sample_rules:
                rows = [
                    f"- **{r.district} | {r.crop_type} ({r.season})**: ₹{r.base_amount_per_acre:,.0f}/acre (Rule `{r.rule_version}`, effective {r.effective_from})"
                    for r in sample_rules
                ]
                rules_md = (
                    "\n\n**ಪ್ರಸ್ತುತ ವ್ಯವಸ್ಥೆಯಲ್ಲಿರುವ ಕೆಲವು ನಿಯಮಗಳು:**\n" + "\n".join(rows)
                    if is_kn
                    else "\n\n**Sample Configured Rules in System:**\n" + "\n".join(rows)
                )

            answer = (
                "### ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್ (Scale of Finance) ಎಂದರೇನು?\n"
                "ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್ ಎಂದರೆ ಜಿಲ್ಲಾ ಮಟ್ಟದ ತಾಂತ್ರಿಕ ಸಮಿತಿ (DLTC) ಪ್ರತಿ ಬೆಳೆಗೆ ಮತ್ತು ಪ್ರತಿ ಎಕರೆಗೆ ನಿಗದಿಪಡಿಸುವ ಅಧಿಕೃತ ಕೃಷಿ ವೆಚ್ಚದ ಮಿತಿ.\n"
                "ಇದನ್ನು ಬೀಜ, ಗೊಬ್ಬರ, ಕಾರ್ಮಿಕ ವೆಚ್ಚ ಮತ್ತು ನೀರಾವರಿ ಆಧಾರದ ಮೇಲೆ ನಿರ್ಧರಿಸಲಾಗುತ್ತದೆ. ಈ ವ್ಯವಸ್ಥೆಯು ಕೇವಲ ಆಡಳಿತಾಧಿಕಾರಿಗಳು ಕಾನ್ಫಿಗರ್ ಮಾಡಿದ ದರಗಳನ್ನು ಮಾತ್ರ ಬಳಸುತ್ತದೆ."
                f"{rules_md}"
                if is_kn
                else "### What is the Scale of Finance?\n"
                "The **Scale of Finance** is the official per-acre crop cultivation credit benchmark fixed by the **District Level Technical Committee (DLTC)** for each district, crop type, and season.\n\n"
                "It reflects estimated cultivation costs (seeds, fertilizers, labor, irrigation) and KCC components. In this system, only **administrator-configured rates with effective dates and rule versions** are used—no arbitrary rates are invented."
                f"{rules_md}"
            )
            return {
                "answer": answer,
                "intent": "scale_of_finance",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # 6. How is indicative loan amount calculated
        if any(k in q_lower for k in ["indicative", "calculate", "calculated", "eligible", "eligibility", "amount", "ಲೆಕ್ಕ", "ಅರ್ಹತೆ", "ಮೊತ್ತ"]):
            answer = (
                "### ಅಂದಾಜು ಅರ್ಹತಾ ಮೊತ್ತವನ್ನು ಹೇಗೆ ಲೆಕ್ಕಹಾಕಲಾಗುತ್ತದೆ?\n"
                "1. **ಮೂಲ ಬೆಳೆ ಹಣಕಾಸು:** (ಅರ್ಹ ಎಕರೆ ವಿಸ್ತೀರ್ಣ) × (ಜಿಲ್ಲಾ ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್ ಪ್ರತಿ ಎಕರೆ ದರ)\n"
                "2. **ನೀರಾವರಿ ಘಟಕ:** ನೀರಾವರಿ ಜಮೀನಾಗಿದ್ದರೆ ಹೆಚ್ಚುವರಿ ಶೇಕಡಾವಾರು ಸೇರ್ಪಡೆ\n"
                "3. **KCC ಹೆಚ್ಚುವರಿ ಘಟಕ:** ಸುಗ್ಗಿಯ ನಂತರದ ನಿರ್ವಹಣೆ ಮತ್ತು ಆಕಸ್ಮಿಕ ವೆಚ್ಚದ ಶೇಕಡಾವಾರು\n"
                "4. **ಹಿಂದಿನ ಸಾಲದ ಕಡಿತ:** ಪ್ರಸ್ತುತ ಇರುವ ಕೃಷಿ ಸಾಲದ ಮೊತ್ತವನ್ನು ಕಳೆಯಲಾಗುತ್ತದೆ\n"
                "5. **ಶಿಫಾರಸು ಮೊತ್ತ:** ಕೇಳಿದ ಮೊತ್ತ ಮತ್ತು ಅಂದಾಜು ಅರ್ಹತಾ ಮೊತ್ತದಲ್ಲಿ ಕಡಿಮೆ ಇರುವ ಮೊತ್ತ.\n\n"
                "ಅಂತಿಮ ಮಂಜೂರಾತಿ ಮೊತ್ತವನ್ನು ಅಧಿಕೃತ ಅಧಿಕಾರಿಯೇ ನಿರ್ಧರಿಸುತ್ತಾರೆ."
                if is_kn
                else "### How Indicative Loan Eligibility is Calculated:\n"
                "1. **Basic Crop Finance:** `min(Cultivated Area, Acreage Cap) × District-Crop Scale of Finance`\n"
                "2. **Irrigation Bonus:** Added when the crop is irrigated (as per active rule %)\n"
                "3. **KCC Additional Components:** Farm maintenance / post-harvest & contingency % per rule\n"
                "4. **Existing Loan Deduction:** Declared active agricultural loan balances are subtracted\n"
                "5. **Recommended Assessment:** Minimum of your requested amount and net indicative eligible amount.\n\n"
                "**Note:** This is an indicative calculation only. An **Authorized Officer** determines and confirms the final sanctioned amount."
            )
            return {
                "answer": answer,
                "intent": "loan_calculation",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # 7. How to repay crop loan
        if any(k in q_lower for k in ["repay", "repayment", "interest", "due", "return", "ಮರುಪಾವತಿ", "ಬಡ್ಡಿ"]):
            answer = (
                "### ಬೆಳೆ ಸಾಲವನ್ನು ಹೇಗೆ ಮರುಪಾವತಿ ಮಾಡಬೇಕು?\n"
                "- ಮಂಜೂರಾತಿ ಪತ್ರದಲ್ಲಿ (Sanction Letter) ನಮೂದಿಸಿದ ಅವಧಿಯಲ್ಲಿ (ಸಾಮಾನ್ಯವಾಗಿ ಕೊಯ್ಲಿನ ನಂತರ 12 ತಿಂಗಳೊಳಗೆ) ನಿಮ್ಮ ಸಹಕಾರಿ ಸಂಘದ ಶಾಖೆ ಅಥವಾ ಅಧಿಕೃತ ಪಾವತಿ ಕೇಂದ್ರದ ಮೂಲಕ ಮರುಪಾವತಿ ಮಾಡಬಹುದು.\n"
                "- **ಸೆಕ್ಷನ್ 32 (KCS ಕಾಯ್ದೆ 1959):** ಬೆಳೆ ಸಾಲವು ಘೋಷಿತ ಬೆಳೆ ಮತ್ತು ಇಳುವರಿಯ ಮೇಲೆ ಮೊದಲ ಹಕ್ಕನ್ನು (First Charge) ಹೊಂದಿರುತ್ತದೆ.\n"
                "- ನಿಗದಿತ ಅವಧಿಯೊಳಗೆ ಮರುಪಾವತಿ ಮಾಡುವುದರಿಂದ ಬಡ್ಡಿ ಸಹಾಯಧನ (Interest Subvention) ಪ್ರಯೋಜನಗಳನ್ನು ಕಾಪಾಡಿಕೊಳ್ಳಲು ಸಹಾಯವಾಗುತ್ತದೆ."
                if is_kn
                else "### How to Repay Your Crop Loan:\n"
                "- Repayment schedules, applicable interest rate, and post-harvest due period (typically **12 months** for short-term KCC crop loans) are specified in your downloadable **Sanction Letter**.\n"
                "- Repay principal + interest directly at your Primary Agricultural Credit Cooperative Society (PACS) counter or authorized cooperative banking channel on or before the due date to retain applicable interest subvention benefits.\n"
                "- Under **Section 32 & 33 of the Karnataka Co-operative Societies Act, 1959**, crop loans carry a statutory first charge on the declared standing crops."
            )
            return {
                "answer": answer,
                "intent": "loan_repayment",
                "language": "kn" if is_kn else "en",
                "sources": sources,
                "disclaimer": disclaimer,
            }

        # Fallback: RAG evidence + helpful prompt menu
        if rag_hits:
            top_excerpt = (rag_hits[0].get("text") or "").strip()[:450]
            doc_name = rag_hits[0].get("document_name", "KCS Act 1959")
            sec = rag_hits[0].get("section_or_rule", "Statutory Provision")
            answer = (
                f"**{doc_name} ({sec}) ಆಧಾರಿತ ಮಾಹಿತಿ:**\n> {top_excerpt}\n\n"
                "ನೀವು ಬೆಳೆ ಸಾಲದ ದಾಖಲೆಗಳು, ಅರ್ಜಿ ವಿಧಾನ, ಅರ್ಜಿ ಸ್ಥಿತಿ, ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್, ಸಾಲದ ಲೆಕ್ಕಾಚಾರ ಅಥವಾ ಮರುಪಾವತಿ ಬಗ್ಗೆ ಕೇಳಬಹುದು."
                if is_kn
                else f"**Statutory Reference ({doc_name} — {sec}):**\n> {top_excerpt}\n\n"
                "You can also ask me specifically about:\n"
                "- Required crop loan documents\n"
                "- How to apply & check application status\n"
                "- Why an application is pending\n"
                "- Scale of Finance & indicative loan calculation\n"
                "- Repayment terms"
            )
        else:
            answer = (
                "ನಮಸ್ಕಾರ! ಬೆಳೆ ಸಾಲದ ದಾಖಲೆಗಳು, ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ವಿಧಾನ, ಸ್ಥಿತಿ ಪರಿಶೀಲನೆ, ಸ್ಕೇಲ್ ಆಫ್ ಫೈನಾನ್ಸ್, ಅಂದಾಜು ಮೊತ್ತದ ಲೆಕ್ಕಾಚಾರ ಮತ್ತು ಮರುಪಾವತಿ ಬಗ್ಗೆ ನಾನು ನಿಮಗೆ ಕನ್ನಡ ಅಥವಾ ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ."
                if is_kn
                else "Hello! I can help you in English or Kannada with crop loan required documents, how to apply, checking status, pending reasons, Scale of Finance, indicative eligibility calculation, and repayment rules."
            )

        return {
            "answer": answer,
            "intent": "general_loan_guidance",
            "language": "kn" if is_kn else "en",
            "sources": sources,
            "disclaimer": disclaimer,
        }
