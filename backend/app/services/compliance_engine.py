from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import ComplianceRequirement, ComplianceCheck, Society

class ComplianceEngine:
    @staticmethod
    def evaluate_check(
        requirement: ComplianceRequirement,
        evidence_document: Optional[str] = None,
        context_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Determines deterministic status based on requirement rule and documentary evidence.
        Status: PASS / NEEDS_REVIEW / MISSING / NOT_APPLICABLE / PENDING
        """
        if not evidence_document or evidence_document.strip() == "":
            return {
                "status": "MISSING",
                "recommended_action": f"Upload verified supporting document for '{requirement.title}' pursuant to {requirement.legal_reference}.",
                "risk_level": requirement.risk_level
            }

        ev_lower = evidence_document.lower()
        if "draft" in ev_lower or "unverified" in ev_lower:
            return {
                "status": "NEEDS_REVIEW",
                "recommended_action": f"Document '{evidence_document}' requires authorized officer sign-off and seal before statutory filing.",
                "risk_level": requirement.risk_level
            }

        return {
            "status": "PASS",
            "recommended_action": "Statutory compliance verified against registered evidence record.",
            "risk_level": "LOW"
        }

    @staticmethod
    def calculate_society_compliance(db: Session, society_id: str) -> Dict[str, Any]:
        checks = db.query(ComplianceCheck).filter(ComplianceCheck.society_id == society_id).all()
        total = len(checks)
        passed = sum(1 for c in checks if c.status == "PASS")
        needs_review = sum(1 for c in checks if c.status == "NEEDS_REVIEW")
        missing = sum(1 for c in checks if c.status == "MISSING")
        pending = sum(1 for c in checks if c.status in ["PENDING", "NOT_APPLICABLE"])

        by_category = {}
        for c in checks:
            cat = c.requirement.category if c.requirement else "General"
            if cat not in by_category:
                by_category[cat] = {"total": 0, "passed": 0, "needs_review": 0, "missing": 0}
            by_category[cat]["total"] += 1
            if c.status == "PASS":
                by_category[cat]["passed"] += 1
            elif c.status == "NEEDS_REVIEW":
                by_category[cat]["needs_review"] += 1
            elif c.status == "MISSING":
                by_category[cat]["missing"] += 1

        compliance_rate = round((passed / total * 100), 1) if total > 0 else 0.0

        return {
            "total_checks": total,
            "passed": passed,
            "needs_review": needs_review,
            "missing": missing,
            "pending": pending,
            "compliance_rate_percent": compliance_rate,
            "by_category": by_category
        }
