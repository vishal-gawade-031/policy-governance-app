import os
import re
import json
import logging
import shutil
from typing import Dict, Any, List, Optional, Tuple
import pymupdf
from PIL import Image

try:
    import pytesseract
    TESSERACT_PY_AVAILABLE = True
except Exception:
    pytesseract = None
    TESSERACT_PY_AVAILABLE = False

logger = logging.getLogger(__name__)

# Required document types for a complete crop loan application
REQUIRED_DOC_TYPES = [
    ("aadhaar_card", "Aadhaar Card"),
    ("rtc_pahani", "RTC / Pahani"),
    ("mutation_document", "Mutation Document"),
    ("bank_passbook", "Bank Passbook"),
    ("crop_details", "Crop Details"),
]
OPTIONAL_DOC_TYPES = [
    ("other", "Other Supporting Documents"),
]
ALLOWED_DOC_TYPE_KEYS = {k for k, _ in REQUIRED_DOC_TYPES + OPTIONAL_DOC_TYPES}

MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}


def _configure_tesseract_cmd() -> Optional[str]:
    env_cmd = os.getenv("TESSERACT_CMD", "").strip()
    if env_cmd and os.path.exists(env_cmd):
        if pytesseract:
            pytesseract.pytesseract.tesseract_cmd = env_cmd
        return env_cmd
    which_cmd = shutil.which("tesseract")
    if which_cmd:
        return which_cmd
    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for p in common_paths:
        if os.path.exists(p):
            if pytesseract:
                pytesseract.pytesseract.tesseract_cmd = p
            return p
    return None


def mask_aadhaar(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) >= 4:
        return f"XXXX-XXXX-{digits[-4:]}"
    return "XXXX-XXXX-XXXX"


def mask_bank_account(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) >= 4:
        return f"XXXXXX{digits[-4:]}"
    return "XXXXXX0000"


class DocumentOCRService:
    """
    OCR-based Document Intelligence using Tesseract OCR + PyMuPDF.
    Uncertain extractions or unavailable OCR binaries are explicitly flagged for human review.
    """

    @staticmethod
    def extract_text_from_file(file_path: str) -> Tuple[str, str, float, Optional[str]]:
        """
        Returns (raw_text, engine_used, base_confidence, review_note).
        """
        ext = os.path.splitext(file_path)[1].lower()
        tess_cmd = _configure_tesseract_cmd()

        if ext == ".pdf":
            try:
                doc = pymupdf.open(file_path)
                embedded_parts = []
                for page in doc:
                    txt = (page.get_text("text") or "").strip()
                    if txt:
                        embedded_parts.append(txt)
                embedded_text = "\n".join(embedded_parts).strip()

                if len(embedded_text) >= 25:
                    return (
                        embedded_text,
                        "pymupdf_text_layer",
                        0.88,
                        "Text extracted from PDF text layer; staff verification required before legal reliance.",
                    )

                # Scanned PDF fallback to Tesseract OCR on rendered pages
                if TESSERACT_PY_AVAILABLE and tess_cmd:
                    ocr_pages = []
                    confs = []
                    for page in doc[:3]:
                        pix = page.get_pixmap(dpi=200)
                        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                        text = pytesseract.image_to_string(img)
                        ocr_pages.append(text)
                        try:
                            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
                            valid = [int(c) for c in data.get("conf", []) if str(c).lstrip("-").isdigit() and int(c) > 0]
                            if valid:
                                confs.append(sum(valid) / len(valid) / 100.0)
                        except Exception:
                            pass
                    full_ocr = "\n".join(ocr_pages).strip()
                    avg_conf = round(sum(confs) / len(confs), 2) if confs else (0.72 if full_ocr else 0.2)
                    note = (
                        "OCR extracted from scanned PDF via Tesseract; uncertain fields require manual review."
                        if full_ocr
                        else "No readable text detected in scanned PDF; manual review mandatory."
                    )
                    return full_ocr, "pytesseract_pdf_ocr", avg_conf, note

                return (
                    embedded_text,
                    "tesseract_unavailable_fallback",
                    0.25,
                    "Tesseract OCR binary not installed on host and PDF contains no text layer; manual verification required.",
                )
            except Exception as exc:
                logger.warning("PDF extraction error for %s: %s", file_path, exc)
                return "", "pdf_error", 0.0, f"Could not parse PDF ({exc}); manual review required."

        # Image file (.png, .jpg, .jpeg)
        try:
            img = Image.open(file_path)
            if TESSERACT_PY_AVAILABLE and tess_cmd:
                text = pytesseract.image_to_string(img).strip()
                avg_conf = 0.75 if text else 0.2
                try:
                    data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
                    valid = [int(c) for c in data.get("conf", []) if str(c).lstrip("-").isdigit() and int(c) > 0]
                    if valid:
                        avg_conf = round(sum(valid) / len(valid) / 100.0, 2)
                except Exception:
                    pass
                note = (
                    "OCR extracted via Tesseract; staff must verify uncertain or low-confidence values."
                    if avg_conf >= 0.65
                    else "Low OCR confidence; manual review and correction required."
                )
                return text, "pytesseract", avg_conf, note

            return (
                "",
                "tesseract_unavailable_fallback",
                0.2,
                "Tesseract OCR binary is not installed on host; image flagged for manual staff entry and verification.",
            )
        except Exception as exc:
            logger.warning("Image OCR error for %s: %s", file_path, exc)
            return "", "image_error", 0.0, f"Image read error ({exc}); manual review required."

    @staticmethod
    def parse_structured_fields(raw_text: str, doc_type: str) -> Dict[str, Any]:
        """Parse applicant name, survey no, land area, masked Aadhaar, masked account, and crop."""
        text = raw_text or ""
        fields: Dict[str, Any] = {
            "extracted_name": None,
            "extracted_survey_no": None,
            "extracted_land_area": None,
            "extracted_aadhaar_masked": None,
            "extracted_account_masked": None,
            "extracted_crop": None,
        }

        if not text.strip():
            return fields

        # 1. Applicant Name
        name_patterns = [
            r"(?:Applicant\s*Name|Farmer\s*Name|Name|Holder|Account\s*Holder|Khatedar)\s*[:\-]\s*([A-Za-z][A-Za-z\s\.]{2,50})",
            r"(?:Sri\/Smt|Mr\.|Mrs\.|Ms\.)\s+([A-Za-z][A-Za-z\s\.]{2,45})",
        ]
        for pat in name_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                candidate = re.split(r"[\n\r,;]", m.group(1))[0].strip()
                if len(candidate) >= 3:
                    fields["extracted_name"] = candidate
                    break

        # 2. Survey Number
        survey_patterns = [
            r"(?:Survey\s*(?:No|Number|#)|Sy\.?\s*No\.?|S\.?\s*No\.?)\s*[:\-]?\s*([A-Za-z0-9\/\-]{1,20})",
        ]
        for pat in survey_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                fields["extracted_survey_no"] = m.group(1).strip()
                break

        # 3. Land Area (Acres)
        area_patterns = [
            r"(?:Land\s*Area|Extent|Area|Cultivated\s*Area)\s*[:\-]?\s*(\d+(?:\.\d+)?)\s*(?:acres?|ac\.?)?",
            r"(\d+(?:\.\d+)?)\s*(?:acres?|acre)\b",
        ]
        for pat in area_patterns:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                try:
                    val = float(m.group(1))
                    if 0 < val <= 500:
                        fields["extracted_land_area"] = round(val, 2)
                        break
                except ValueError:
                    pass

        # 4. Aadhaar Number (12 digits, masked immediately)
        aadhaar_match = re.search(r"\b(\d{4}[\s\-]?\d{4}[\s\-]?\d{4})\b", text)
        if aadhaar_match:
            fields["extracted_aadhaar_masked"] = mask_aadhaar(aadhaar_match.group(1))

        # 5. Bank Account Number (9-18 digits near account keyword, masked immediately)
        acct_match = re.search(
            r"(?:Account\s*(?:No|Number)|A\/C\s*No\.?)\s*[:\-]?\s*([X\*\d\-]{6,20})",
            text,
            re.IGNORECASE,
        )
        if acct_match:
            fields["extracted_account_masked"] = mask_bank_account(acct_match.group(1))

        # 6. Crop type
        crop_match = re.search(
            r"(?:Crop\s*(?:Type|Name)?|Cultivating)\s*[:\-]?\s*(Paddy|Sugarcane|Ragi|Maize|Areca\s*Nut|Coffee|Cotton|Groundnut|Wheat|Pulses|Jowar)",
            text,
            re.IGNORECASE,
        )
        if crop_match:
            fields["extracted_crop"] = crop_match.group(1).strip().title()
        else:
            for known in ["Paddy", "Sugarcane", "Ragi", "Maize", "Areca Nut", "Coffee", "Cotton", "Groundnut"]:
                if re.search(r"\b" + re.escape(known) + r"\b", text, re.IGNORECASE):
                    fields["extracted_crop"] = known
                    break

        return fields

    @classmethod
    def process_document(cls, file_path: str, doc_type: str) -> Dict[str, Any]:
        raw_text, engine, base_conf, review_note = cls.extract_text_from_file(file_path)
        parsed = cls.parse_structured_fields(raw_text, doc_type)

        populated_count = sum(1 for v in parsed.values() if v is not None)
        if engine == "tesseract_unavailable_fallback":
            final_conf = 0.2
        elif populated_count == 0 and raw_text:
            final_conf = round(min(base_conf, 0.55), 2)
        elif populated_count > 0:
            final_conf = round(min(0.95, max(base_conf, 0.72 + populated_count * 0.04)), 2)
        else:
            final_conf = round(base_conf, 2)

        needs_review = final_conf < 0.75 or populated_count == 0 or engine in {
            "tesseract_unavailable_fallback",
            "pdf_error",
            "image_error",
        }
        if not review_note:
            review_note = (
                "Uncertain OCR extraction — human staff verification required."
                if needs_review
                else "OCR fields extracted; staff must cross-verify before approval."
            )

        return {
            "ocr_engine": engine,
            "raw_text": raw_text[:6000],
            "extracted_name": parsed["extracted_name"],
            "extracted_survey_no": parsed["extracted_survey_no"],
            "extracted_land_area": parsed["extracted_land_area"],
            "extracted_aadhaar_masked": parsed["extracted_aadhaar_masked"],
            "extracted_account_masked": parsed["extracted_account_masked"],
            "extracted_crop": parsed["extracted_crop"],
            "extracted_json": json.dumps(parsed),
            "confidence_score": final_conf,
            "needs_human_review": needs_review,
            "review_reason": review_note,
        }


def run_application_verification(application, documents, extractions, crop_details) -> Dict[str, Any]:
    """
    Cross-check uploaded documents and OCR extractions against loan application details.
    Detects missing required documents and field mismatches. Never treats OCR as final legal proof.
    """
    uploaded_types = {d.document_type for d in documents}
    missing_docs = [
        {"document_type": key, "label": label}
        for key, label in REQUIRED_DOC_TYPES
        if key not in uploaded_types
    ]

    mismatches: List[Dict[str, Any]] = []
    matched_fields: List[Dict[str, Any]] = []
    confidences: List[float] = []
    any_uncertain = False

    app_name_norm = re.sub(r"[^a-z]", "", (application.applicant_name or "").lower())
    app_survey_norm = re.sub(r"[\s\-]+", "", (application.survey_number or "").lower())
    app_area = float(application.land_area_acres or 0.0)
    primary_crop = crop_details[0].crop_type if crop_details else None
    cultivated_area = float(crop_details[0].cultivated_area_acres or app_area) if crop_details else app_area
    doc_type_by_id = {d.id: d.document_type for d in documents}

    for ext in extractions:
        confidences.append(float(ext.confidence_score or 0.0))
        if ext.needs_human_review:
            any_uncertain = True
        doc_type = doc_type_by_id.get(ext.loan_document_id, "")

        # Name comparison
        if ext.extracted_name and app_name_norm:
            ext_name_norm = re.sub(r"[^a-z]", "", ext.extracted_name.lower())
            if app_name_norm not in ext_name_norm and ext_name_norm not in app_name_norm:
                mismatches.append({
                    "field": "Applicant Name",
                    "application_value": application.applicant_name,
                    "extracted_value": ext.extracted_name,
                    "severity": "HIGH",
                    "note": "Applicant name in uploaded document differs from application form.",
                })
            else:
                matched_fields.append({
                    "field": "Applicant Name",
                    "value": ext.extracted_name,
                    "confidence": ext.confidence_score,
                })

        # Survey Number comparison
        if ext.extracted_survey_no and app_survey_norm:
            ext_survey_norm = re.sub(r"[\s\-]+", "", ext.extracted_survey_no.lower())
            if ext_survey_norm != app_survey_norm:
                mismatches.append({
                    "field": "Survey Number",
                    "application_value": application.survey_number,
                    "extracted_value": ext.extracted_survey_no,
                    "severity": "HIGH",
                    "note": "Survey number mismatch between RTC/document and application.",
                })
            else:
                matched_fields.append({
                    "field": "Survey Number",
                    "value": ext.extracted_survey_no,
                    "confidence": ext.confidence_score,
                })

        # Land Area comparison (crop_details checks cultivated_area; land records check total land_area)
        expected_area = cultivated_area if doc_type == "crop_details" else app_area
        if ext.extracted_land_area is not None and expected_area > 0:
            diff = abs(float(ext.extracted_land_area) - expected_area)
            if diff > 0.25:
                mismatches.append({
                    "field": "Cultivated Area (Acres)" if doc_type == "crop_details" else "Land Area (Acres)",
                    "application_value": expected_area,
                    "extracted_value": ext.extracted_land_area,
                    "severity": "MEDIUM",
                    "note": f"Area differs by {diff:.2f} acres; verify supporting records.",
                })
            else:
                matched_fields.append({
                    "field": "Cultivated Area (Acres)" if doc_type == "crop_details" else "Land Area (Acres)",
                    "value": ext.extracted_land_area,
                    "confidence": ext.confidence_score,
                })

        # Crop comparison
        if ext.extracted_crop and primary_crop:
            if ext.extracted_crop.strip().lower() != primary_crop.strip().lower():
                mismatches.append({
                    "field": "Crop Type",
                    "application_value": primary_crop,
                    "extracted_value": ext.extracted_crop,
                    "severity": "MEDIUM",
                    "note": "Extracted crop differs from declared crop details.",
                })
            else:
                matched_fields.append({
                    "field": "Crop Type",
                    "value": ext.extracted_crop,
                    "confidence": ext.confidence_score,
                })

    avg_conf = round(sum(confidences) / len(confidences), 2) if confidences else 0.0
    requires_human_review = bool(missing_docs or mismatches or any_uncertain or avg_conf < 0.75 or not documents)

    if missing_docs:
        overall_status = "MISSING_DOCUMENTS"
    elif mismatches:
        overall_status = "MISMATCH_DETECTED"
    elif any_uncertain or avg_conf < 0.75:
        overall_status = "NEEDS_HUMAN_REVIEW"
    else:
        overall_status = "VERIFIED"

    report_lines = [
        f"AI Document Verification Report for {application.application_id}",
        f"Overall AI Status: {overall_status} (Average OCR Confidence: {round(avg_conf * 100)}%)",
        f"Documents Uploaded: {len(documents)} | Missing Mandatory Documents: {len(missing_docs)} | Mismatches: {len(mismatches)}",
    ]
    if missing_docs:
        report_lines.append("Missing Documents: " + ", ".join(m["label"] for m in missing_docs))
    if mismatches:
        for mm in mismatches:
            report_lines.append(
                f"Mismatch [{mm['severity']}] {mm['field']}: Application='{mm['application_value']}' vs Document='{mm['extracted_value']}'"
            )
    report_lines.append(
        "Advisory Notice: OCR extractions are assistive indicators only and are NOT legally verified facts. Authorized staff review is mandatory."
    )

    return {
        "overall_status": overall_status,
        "missing_documents": missing_docs,
        "mismatches": mismatches,
        "matched_fields": matched_fields,
        "confidence_score": avg_conf,
        "requires_human_review": requires_human_review,
        "verification_report_text": "\n".join(report_lines),
    }
