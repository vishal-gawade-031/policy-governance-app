import re
import os
from typing import Dict, Any, List
import pymupdf

class DocumentAnalyzer:
    CHECKLISTS = {
        "Meeting Notice": {
            "required_fields": [
                {"name": "Date & Time", "pattern": r'\b(?:date|time|held on|scheduled)\b'},
                {"name": "Venue / Location", "pattern": r'\b(?:venue|place|office|registered office)\b'},
                {"name": "Agenda Items", "pattern": r'\b(?:agenda|business|transacted)\b'},
                {"name": "Signatory / Authority", "pattern": r'\b(?:secretary|president|convener|sd/-)\b'},
                {"name": "Notice Period Reference", "pattern": r'\b(?:notice|days|circulation)\b'},
            ],
            "applicable_source": "Karnataka Co-operative Societies Rules, 2013 / Section 27 KCS Act 1959",
            "applicable_section": "Rule 14 & Section 27",
            "base_recommendation": "Ensure 15 clear days notice is provided to all active members prior to the General Body meeting date."
        },
        "Board Resolution": {
            "required_fields": [
                {"name": "Resolution Number", "pattern": r'\b(?:resolution|res\s*no|item\s*no)\b'},
                {"name": "Meeting Date", "pattern": r'\b(?:dated|meeting held)\b'},
                {"name": "Subject / Title", "pattern": r'\b(?:subject|regarding|proposal)\b'},
                {"name": "Vote Record / Consensus", "pattern": r'\b(?:resolved|unanimously|majority|votes)\b'},
                {"name": "President / Secretary Signature", "pattern": r'\b(?:president|secretary|chairman)\b'},
            ],
            "applicable_source": "Karnataka Co-operative Societies Act, 1959",
            "applicable_section": "Section 29 & Rule 14-A",
            "base_recommendation": "Confirm entry into the official Board Minute Book authenticated by the presiding director."
        },
        "Membership Application": {
            "required_fields": [
                {"name": "Applicant Name", "pattern": r'\b(?:applicant|name|father|husband)\b'},
                {"name": "Land Holding / Residence Proof", "pattern": r'\b(?:land|acres|survey|village|resident|rtc)\b'},
                {"name": "Share Capital / Fee Commitment", "pattern": r'\b(?:share|rupees|inr|entrance fee|amount)\b'},
                {"name": "Declaration of Non-disqualification", "pattern": r'\b(?:declare|undertake|qualify|disqualification)\b'},
                {"name": "Applicant Signature / Thumb Impression", "pattern": r'\b(?:signature|thumb|applicant)\b'},
            ],
            "applicable_source": "Karnataka Co-operative Societies Act, 1959 & Society Bye-laws",
            "applicable_section": "Section 16 & Rule 13",
            "base_recommendation": "Verify land records (RTC) and village jurisdiction before committee approval."
        }
    }

    @classmethod
    def analyze_document_text(cls, text: str, file_name: str) -> Dict[str, Any]:
        text_lower = text.lower()

        # Identify document type
        doc_type = "Meeting Notice"
        if "resolution" in text_lower:
            doc_type = "Board Resolution"
        elif "application" in text_lower or "membership" in text_lower:
            doc_type = "Membership Application"

        checklist = cls.CHECKLISTS.get(doc_type, cls.CHECKLISTS["Meeting Notice"])
        missing_items = []
        extracted_fields = {}

        for req in checklist["required_fields"]:
            matched = bool(re.search(req["pattern"], text_lower))
            extracted_fields[req["name"]] = "Present" if matched else "Missing"
            if not matched:
                missing_items.append(req["name"])

        status = "PASS" if not missing_items else ("NEEDS_REVIEW" if len(missing_items) <= 2 else "MISSING")

        recommended_actions = []
        if missing_items:
            for item in missing_items:
                recommended_actions.append(f"Add required field: '{item}' to conform with standard governance norms.")
        recommended_actions.append(checklist["base_recommendation"])

        return {
            "document_name": file_name,
            "identified_type": doc_type,
            "status": status,
            "extracted_fields": extracted_fields,
            "missing_items": missing_items,
            "applicable_source": checklist["applicable_source"],
            "applicable_section": checklist["applicable_section"],
            "recommended_actions": recommended_actions
        }

    @classmethod
    def analyze_pdf_file(cls, pdf_path: str) -> Dict[str, Any]:
        file_name = os.path.basename(pdf_path)
        try:
            doc = pymupdf.open(pdf_path)
            full_text = " ".join([page.get_text("text") for page in doc])
            return cls.analyze_document_text(full_text, file_name)
        except Exception as e:
            return {
                "document_name": file_name,
                "identified_type": "Unknown Document",
                "status": "NEEDS_REVIEW",
                "extracted_fields": {},
                "missing_items": ["File Read Error: " + str(e)],
                "applicable_source": "General Verification",
                "applicable_section": "Rule Review",
                "recommended_actions": ["Upload uncorrupted PDF document."]
            }
