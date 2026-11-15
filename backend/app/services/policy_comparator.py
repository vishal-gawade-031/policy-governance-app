from typing import Dict, Any, List
from backend.app.rag.vector_store import HybridVectorStore

class PolicyComparator:
    STANDARD_PROVISIONS = [
        {
            "topic": "Membership Eligibility & Disqualification",
            "statutory_source": "Karnataka Co-operative Societies Act, 1959, Section 16 & 17",
            "statutory_text": "An individual competent to contract residing in the area of operation or holding agricultural land may be admitted. No person disqualified by moral turpitude or insolvency shall continue as a member.",
            "test_terms": ["eligible", "disqualif", "member", "contract"]
        },
        {
            "topic": "General Body Meeting Notice Period",
            "statutory_source": "Karnataka Co-operative Societies Rules, 2013, Rule 14",
            "statutory_text": "The annual general meeting of a cooperative society shall be called by giving not less than fifteen clear days notice in writing to all members.",
            "test_terms": ["notice", "fifteen", "15 days", "general meeting", "agm"]
        },
        {
            "topic": "Annual Statutory Audit Requirement",
            "statutory_source": "Karnataka Co-operative Societies Act, 1959, Section 63",
            "statutory_text": "Accounts of every society shall be audited within six months of the close of cooperative year by an auditor appointed from the approved panel.",
            "test_terms": ["audit", "auditor", "accounts", "six months"]
        },
        {
            "topic": "Dispute Resolution & Jurisdiction",
            "statutory_source": "Karnataka Co-operative Societies Act, 1959, Section 70",
            "statutory_text": "Notwithstanding anything contained in any law for the time being in force, if any dispute touching the constitution, management or business of a co-operative society arises, such dispute shall be referred to the Registrar.",
            "test_terms": ["dispute", "registrar", "section 70", "arbitrat"]
        },
        {
            "topic": "Board of Directors Tenure and Reservation",
            "statutory_source": "Karnataka Co-operative Societies Act, 1959, Section 28A",
            "statutory_text": "The term of office of the elected members of the board shall be five co-operative years. Seats shall be reserved for SC/ST and women members in accordance with the Act.",
            "test_terms": ["tenure", "term", "reservation", "director", "committee"]
        }
    ]

    @classmethod
    def compare_bye_laws(cls, bye_law_text: str, vector_store: HybridVectorStore = None) -> List[Dict[str, Any]]:
        text_lower = bye_law_text.lower()
        results = []

        for prov in cls.STANDARD_PROVISIONS:
            matched_terms = [t for t in prov["test_terms"] if t in text_lower]
            ratio = len(matched_terms) / len(prov["test_terms"])

            if ratio >= 0.75:
                status = "MATCH"
                observation = "The submitted bye-law contains provisions that appear aligned with the statutory requirements. Formal administrative verification recommended."
            elif ratio >= 0.40:
                status = "NEEDS_HUMAN_REVIEW"
                observation = "Partial overlap detected. The wording or clauses may have variances that require careful examination by the legal / compliance officer."
            else:
                status = "POTENTIAL_INCONSISTENCY"
                observation = "Key statutory terms or mandates for this topic were not identified in the excerpt. Ensure the society bye-laws include the prescribed statutory clause."

            results.append({
                "topic": prov["topic"],
                "bye_law_text": bye_law_text[:200] + "...",
                "statutory_source": prov["statutory_source"],
                "statutory_text": prov["statutory_text"],
                "comparison_status": status,
                "observation": observation
            })

        return results
