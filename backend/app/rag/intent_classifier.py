import re
from typing import Dict, Any

class IntentClassifier:
    INTENT_KEYWORDS = {
        "membership": [
            "member", "membership", "join", "admission", "share capital", "disqualification",
            "qualify", "qualification", "expulsion", "expel", "nominee", "cessation",
            "eligibility", "documents required", "status", "check membership", "voting",
            "vote", "one vote", "nominal member", "associate member", "shares"
        ],
        "meeting": [
            "meeting", "general body", "board meeting", "notice", "notice period", "agenda",
            "minutes", "resolution", "quorum", "special general", "agm", "gb meeting",
            "annual general", "general meeting", "society notices"
        ],
        "audit": [
            "audit", "auditor", "accounts", "balance sheet", "surcharge", "inquiry",
            "financial year", "audit fee", "statutory audit", "audit observation",
            "rectification", "section 64", "section 69", "auditor panel", "panel of auditors"
        ],
        "loans_credit": [
            "loan", "loans", "credit", "crop loan", "kcc", "kisan credit card", "advance",
            "borrow", "borrowing", "lending", "interest rate", "first charge", "crop", "crops",
            "mortgage", "repay", "repayment", "recovery", "fertilizer", "subsidy", "land holding",
            "scale of finance", "section 32", "section 33"
        ],
        "governance": [
            "committee", "board", "director", "directors", "election", "term", "tenure",
            "president", "secretary", "management", "byelaw", "bye-law", "office bearer",
            "section 29c", "administrator", "supersession"
        ],
        "records": [
            "register", "record", "records", "books", "maintain", "inspection", "cash book",
            "minute book", "share register", "audit report record", "inspect records"
        ],
        "society_definition": [
            "cooperative society", "co-operative society", "what is a cooperative", "definition",
            "pacs", "souharda", "souharda sahakari", "cooperative principles", "objects", "federation"
        ],
        "registrar": [
            "registrar", "who is registrar", "powers of registrar", "appointment of registrar",
            "joint registrar", "deputy registrar", "assistant registrar"
        ],
        "compliance_check": [
            "compliance", "comply", "checklist", "penalty", "due date", "requirement",
            "mandatory", "statutory requirement", "annual returns", "filing"
        ],
        "policy_search": [
            "section", "rule", "act", "law", "provision", "clause", "kcs act", "souharda"
        ],
        "policy_compare": [
            "compare", "inconsistency", "conflict", "diff", "amendment"
        ],
        "document_review": [
            "review document", "verify document", "check document", "extract fields"
        ],
        "grievance": [
            "complaint", "grievance", "dispute", "section 70", "appeal", "registrar dispute",
            "delay", "harassment", "problem", "arbitration", "submit complaint", "file complaint"
        ],
        "reporting": [
            "report", "annual report", "returns", "filing", "export", "statement"
        ]
    }

    def classify(self, query: str) -> Dict[str, Any]:
        q_lower = query.lower()

        scores = {}
        for intent, kws in self.INTENT_KEYWORDS.items():
            score = 0
            for kw in kws:
                if re.search(r'\b' + re.escape(kw) + r'\b', q_lower):
                    score += 2
                elif kw in q_lower:
                    score += 1
            if score > 0:
                scores[intent] = score

        if not scores:
            return {"intent": "chatbot_general", "confidence": 0.5}

        best_intent = max(scores, key=scores.get)
        confidence = min(0.5 + (scores[best_intent] * 0.1), 0.98)
        return {"intent": best_intent, "confidence": round(confidence, 2)}
