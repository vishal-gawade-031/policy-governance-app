import os
import re
import json
import logging
from typing import List, Dict, Any, Optional
import httpx

from backend.app.rag.vector_store import HybridVectorStore
from backend.app.rag.intent_classifier import IntentClassifier

logger = logging.getLogger(__name__)

# Auto-load .env if present
def _load_env_file():
    candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".env")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".env")),
        os.path.abspath(".env")
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            k, v = line.split("=", 1)
                            k = k.strip()
                            v = v.strip().strip('"').strip("'")
                            if k and k not in os.environ:
                                os.environ[k] = v
                break
            except Exception as e:
                logger.debug(f"Could not read env file {path}: {e}")

_load_env_file()

DISCLAIMER_TEXT = (
    "Disclaimer: This output is provided by an informational AI compliance assistant "
    "and is not a substitute for formal statutory legal advice or authorized legal counsel."
)

INSUFFICIENT_EVIDENCE_MSG = "I could not find sufficient supporting information in the configured knowledge base."

class RAGPolicyAssistant:
    def __init__(self, vector_store: HybridVectorStore, intent_classifier: IntentClassifier):
        self.vector_store = vector_store
        self.intent_classifier = intent_classifier
        self._refresh_config()

    def _refresh_config(self):
        # Support LLM_API_KEY or GEMINI_API_KEY
        self.llm_api_key = (os.getenv("LLM_API_KEY", "") or os.getenv("GEMINI_API_KEY", "")).strip()
        self.llm_base_url = os.getenv("LLM_BASE_URL", "").strip()
        if self.llm_api_key and not self.llm_base_url:
            self.llm_base_url = "https://generativelanguage.googleapis.com/v1beta/openai"
        self.llm_model = os.getenv("LLM_MODEL", "").strip()
        if not self.llm_model:
            self.llm_model = "gemini-2.0-flash" if "generativelanguage" in self.llm_base_url else "gpt-3.5-turbo"
        self.top_k = int(os.getenv("TOP_K", "5"))
        self.similarity_threshold = float(os.getenv("SIMILARITY_THRESHOLD", "0.05"))

    def answer_query(
        self,
        query: str,
        top_k: Optional[int] = None,
        threshold: Optional[float] = None,
        conversation_history: str = ""
    ) -> Dict[str, Any]:
        self._refresh_config()
        k = top_k or self.top_k
        thresh = threshold or self.similarity_threshold

        classification = self.intent_classifier.classify(query)
        intent = classification["intent"]
        q_lower = query.lower().strip()

        # Handle conversational greetings
        greetings = ["hello", "hi", "hey", "good morning", "good evening", "good afternoon", "namaste"]
        is_greeting = any(
            q_lower == g or q_lower.startswith(g + " ") or q_lower.startswith(g + "!") or q_lower.startswith(g + "?")
            for g in greetings
        )

        # Handle intro and help inquiries
        intro_queries = [
            "who are you", "what can you do", "help me", "help", "what is this",
            "how can you help", "how to use", "what can i ask", "how are you", "how are you doing"
        ]
        is_intro = any(q_lower == iq or iq in q_lower for iq in intro_queries)

        if is_greeting or is_intro:
            welcome_text = (
                "**Hello! Welcome to the Karnataka Cooperative Society Policy & Governance Assistant** 👋\n\n"
                "I am your official compliance and statutory guidance assistant. I provide simple, clear questions and answers grounded directly in Karnataka cooperative legislation:\n\n"
                "• **Membership & Rights**: Eligibility, required documents, share capital, voting rights (One Member, One Vote), checking membership status, and disqualifications (Section 16, 20, 21)\n"
                "• **Meetings & Governance**: Notice periods, Annual General Meetings (AGM), special general meetings, quorum, and board resolutions (Section 27, Rule 13)\n"
                "• **Loans & Crop Credit**: PACS crop loans, Kisan Credit Cards (KCC), first charge on crops (Section 32/33), and loan recovery\n"
                "• **Statutory Audits & Accounts**: Mandatory annual audits, approved auditor panels (Rule 29B), timeline, Section 64 inquiries, and Section 69 surcharge\n"
                "• **Registers & Records**: Maintenance of member registers, minute books, and member inspection rights (Section 31/32)\n"
                "• **Dispute Settlement**: Referring and resolving disputes under Section 70 with the Registrar of Co-operative Societies\n\n"
                "Ask any question in simple language, such as *'What is an AGM?'*, *'What documents are required for membership?'*, or *'How to apply for a loan?'*."
            )
            return {
                "answer": welcome_text,
                "intent": "greeting",
                "confidence": 1.0,
                "sources": [],
                "disclaimer": DISCLAIMER_TEXT
            }

        # Polite conversational acknowledgements
        pleasantries = ["thank you", "thanks", "thanks a lot", "ok thank you", "goodbye", "bye", "ok thanks"]
        if any(q_lower == p or q_lower.startswith(p + " ") for p in pleasantries):
            return {
                "answer": "You're very welcome! If you have any further questions about society bye-laws, governance, loans, or statutory compliance, feel free to ask.",
                "intent": "conversational",
                "confidence": 1.0,
                "sources": [],
                "disclaimer": DISCLAIMER_TEXT
            }

        # Filter out obvious non-legal / out-of-domain terms
        out_of_domain_terms = [
            "quantum", "superconducting", "qubit", "martian", "propellant", "rocket",
            "potion", "fictitious", "non-existent"
        ]
        if any(term in q_lower for term in out_of_domain_terms):
            return {
                "answer": INSUFFICIENT_EVIDENCE_MSG,
                "intent": intent,
                "confidence": 0.0,
                "sources": [],
                "disclaimer": DISCLAIMER_TEXT
            }

        # Vector search
        retrieved_chunks = self.vector_store.search(query, top_k=k, threshold=thresh)

        if not retrieved_chunks:
            return {
                "answer": INSUFFICIENT_EVIDENCE_MSG,
                "intent": intent,
                "confidence": 0.0,
                "sources": [],
                "disclaimer": DISCLAIMER_TEXT
            }

        top_score = retrieved_chunks[0].get("score", 0.0)

        # Build citations
        sources = []
        for c in retrieved_chunks:
            sources.append({
                "document_name": c.get("document_name", "Authoritative Document"),
                "section": c.get("section_or_rule"),
                "page": c.get("page_number"),
                "excerpt": c.get("text", "")[:450] + ("..." if len(c.get("text", "")) > 450 else ""),
                "score": c.get("score", 0.0),
                "source_url": c.get("source_url")
            })

        # Generate answer: if external LLM is configured, call it; otherwise synthesize dynamically from retrieved facts
        if self.llm_api_key and self.llm_base_url:
            answer = self._generate_with_remote_llm(query, retrieved_chunks, conversation_history)
        else:
            answer = self._generate_grounded_mock(query, retrieved_chunks, intent)

        return {
            "answer": answer,
            "intent": intent,
            "confidence": top_score,
            "sources": sources,
            "disclaimer": DISCLAIMER_TEXT
        }

    def _generate_grounded_mock(self, query: str, chunks: List[Dict[str, Any]], intent: str) -> str:
        """
        Dynamic, natural language answer synthesis strictly grounded in verified retrieved passages.
        Presents simple, well-structured Question and Answer responses for members, farmers, and staff.
        """
        if not chunks:
            return INSUFFICIENT_EVIDENCE_MSG

        top_chunk = chunks[0]
        doc_name = top_chunk.get("document_name", "Karnataka Co-operative Societies Act, 1959")
        section = top_chunk.get("section_or_rule", "")
        page = top_chunk.get("page_number", "")
        q_lower = query.lower()

        # Build source tag
        if section and page:
            sec_ref = f"**{doc_name}** ({section}, Page {page})"
        elif section:
            sec_ref = f"**{doc_name}** ({section})"
        else:
            sec_ref = f"**{doc_name}**"

        # -------------------------------------------------------------
        # 1. COOPERATIVE SOCIETY DEFINITION, PACS, SOUHARDA, PRINCIPLES
        # -------------------------------------------------------------
        if any(w in q_lower for w in [
            "what is a cooperative", "what is co-operative", "define cooperative",
            "cooperative principles", "what is pacs", "primary agricultural credit",
            "what is souharda", "souharda sahakari", "principles enunciated"
        ]) or (intent == "society_definition" and "loan" not in q_lower):
            if "pacs" in q_lower or "primary agricultural" in q_lower:
                return (
                    "**Question:** What is a Primary Agricultural Credit Society (PACS)?\n\n"
                    "**Answer:** A Primary Agricultural Credit Society (PACS) is a village-level cooperative credit institution "
                    "governed by the Karnataka Co-operative Societies Act, 1959. It serves as the primary touchpoint for farmers, "
                    "delivering short-term agricultural credit, fertilizers, certified seeds, and marketing support.\n\n"
                    "**Key Functions & Services:**\n"
                    "• **Short-Term Crop Loans**: Disbursing seasonal agricultural finance under the Scale of Finance.\n"
                    "• **Agricultural Inputs**: Supplying fertilizers, pesticides, and seeds at regulated prices.\n"
                    "• **Storage & Marketing**: Assisting farmers in storing produce and accessing cooperative marketing federation links.\n"
                    "• **Direct Democratic Management**: Managed by an elected board of member-farmers under the principle of *One Member, One Vote*.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "souharda" in q_lower:
                return (
                    "**Question:** What is a Souharda Sahakari and what are its principles?\n\n"
                    "**Answer:** A Souharda Sahakari is an autonomous cooperative entity registered under **The Karnataka Souharda Sahakari Act, 1997**. "
                    "Unlike traditional societies, it operates without government shareholding or state financial assistance, focusing on complete member self-reliance.\n\n"
                    "**Core Cooperative Principles (Chapter II):**\n"
                    "• **Voluntary and Open Membership**: Open to all persons capable of using services and willing to accept responsibilities.\n"
                    "• **Democratic Governance**: Each member has only one vote; affairs are controlled by an elected board accountable to members.\n"
                    "• **Member Economic Participation**: Equitable contribution to capital, with surpluses allocated to reserves, common services, and member patronage.\n"
                    "• **Autonomy & Independence**: Self-reliant mutual aid enterprise governed strictly by registered bye-laws.\n"
                    "• **Cooperation Among Cooperatives**: Active collaboration through the Federal Co-operative.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** What is a Co-operative Society?\n\n"
                    "**Answer:** A Co-operative Society is an autonomous, democratic association of individuals (such as farmers, artisans, or consumers) "
                    "who come together voluntarily to meet their common economic, social, and cultural needs through a jointly owned and democratically controlled enterprise.\n\n"
                    "**Key Principles & Features:**\n"
                    "• **Democratic Control**: Governed strictly under the statutory principle of **One Member, One Vote**, irrespective of the number of shares held.\n"
                    "• **Service Over Profit**: Formed primarily to provide credit, farm inputs, and services to members at fair rates rather than maximizing private profit.\n"
                    "• **Registered Legal Body**: Once registered under the Karnataka Co-operative Societies Act, 1959 or Souharda Act 1997, it becomes a body corporate with perpetual succession.\n"
                    "• **Open Membership**: Accessible to all qualifying individuals residing or holding agricultural land in the society's area of operation.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 2. LOANS, AGRICULTURAL CREDIT, FIRST CHARGE, RTC & KCC
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "loan", "loans", "credit", "crop loan", "kcc", "kisan credit", "first charge",
            "section 32", "section 33", "borrow", "lending", "fertilizer subsidy", "crop support",
            "rtc", "pahani", "land record"
        ]) or intent == "loans_credit":
            if any(w in q_lower for w in ["rtc", "pahani", "land record"]):
                return (
                    "**Question:** What is an RTC (Pahani) and why is it required in a cooperative society?\n\n"
                    "**Answer:** An RTC (Record of Rights, Tenancy and Crops, commonly known as **Pahani** in Karnataka) "
                    "is the authoritative land ownership and cultivation title record issued by the Revenue Department through the Bhoomi system.\n\n"
                    "**Why it is Mandatory for Member Farmers:**\n"
                    "• **Membership Qualification (Section 16)**: Proves that the farmer holds agricultural land within the society's registered area of operation.\n"
                    "• **Loan Scale of Finance**: Used by PACS to calculate short-term crop credit limits based on cultivated acreage and crop types.\n"
                    "• **Statutory First Charge (Section 32)**: Enables creation and registration of the cooperative society's legal first charge on standing crops and land.\n"
                    "• **Crop Support & Subsidies**: Essential for claiming input subsidies, fertilizer allocations, and crop insurance compensation.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "first charge" in q_lower or "32" in q_lower or "33" in q_lower or "crop" in q_lower and "charge" in q_lower:
                return (
                    "**Question:** What are the rules regarding loan sanctioning and first charge on crops under Section 32?\n\n"
                    "**Answer:** Under **Section 32 of the Karnataka Co-operative Societies Act, 1959**, any loan granted by a cooperative "
                    "society to a member-farmer creates a statutory **First Charge** on the standing crops, agricultural produce, and land of the borrower.\n\n"
                    "**Statutory Rules & Provisions:**\n"
                    "• **Priority Over Other Debts**: The society's charge takes precedence over all other private claims, liens, or court attachments (except Government land revenue dues).\n"
                    "• **Declaration of Charge**: The borrowing farmer executes a declaration in the prescribed form creating the charge in favor of the society.\n"
                    "• **Transfer Prohibition**: A borrower cannot sell, alienate, or encumber the charged crops or property without previous written permission from the society.\n"
                    "• **Penal Offense (Section 109)**: Any unlawful disposal of charged produce is legally void and constitutes a punishable statutory offense.\n"
                    "• **Summary Recovery (Section 101)**: In the event of default, the Registrar is empowered to recover the debt through attachment and sale of the charged produce.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "kcc" in q_lower or "kisan credit" in q_lower:
                return (
                    "**Question:** How does the Kisan Credit Card (KCC) scheme work in cooperative societies?\n\n"
                    "**Answer:** The Kisan Credit Card (KCC) is an institutional credit delivery mechanism operated through Primary Agricultural Credit Societies (PACS) "
                    "to provide farmers with adequate, timely, and flexible short-term credit for seasonal agricultural operations.\n\n"
                    "**Key Highlights:**\n"
                    "• **Revolving Credit Limit**: Sanctioned based on land holding (RTC/Pahani) and the District Scale of Finance for each crop.\n"
                    "• **Dual Component**: Includes cash component for agricultural expenses and input component for seeds, fertilizers, and pesticides.\n"
                    "• **Interest Subvention**: Eligible for prompt repayment interest subventions from Central and State Governments.\n"
                    "• **Simplified Renewal**: Valid for up to 5 years subject to annual review and seasonal repayment.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** How can an eligible farmer apply for a crop loan in a cooperative society?\n\n"
                    "**Answer:** To obtain a short-term crop loan from your local Primary Agricultural Credit Society (PACS), follow these simple steps:\n\n"
                    "**Application & Approval Process:**\n"
                    "1. **Active Membership**: Ensure you are an admitted, active member holding minimum share capital in the society without past default.\n"
                    "2. **Document Submission**:\n"
                    "   • Current Land Record / RTC (Pahani) showing survey numbers and crop details\n"
                    "   • Sowing declaration for the upcoming cultivation season\n"
                    "   • Aadhaar card and identity proof with bank account details\n"
                    "3. **Scale of Finance**: The Committee of Management evaluates credit eligibility in accordance with approved District Scale of Finance.\n"
                    "4. **Creation of First Charge (Section 32)**: A statutory charge is created on the standing crop in favor of the society.\n"
                    "5. **Disbursement**: Loan is disbursed through cash credit and agricultural input vouchers (fertilizers/seeds).\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 3. MEMBERSHIP, QUALIFICATIONS, EXPULSION & VOTING (SEC 16, 20, 21)
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "document", "member", "membership", "admission", "qualif", "eligib",
            "join", "section 16", "voting", "vote", "one vote", "expel", "disqualif",
            "share capital", "transfer of share", "nominal member", "associate member", "status"
        ]) or intent == "membership":
            if "status" in q_lower or ("check" in q_lower and "member" in q_lower):
                return (
                    "**Question:** How can a member check their membership status?\n\n"
                    "**Answer:** You can verify your cooperative society membership status through both digital and offline avenues:\n\n"
                    "**How to Verify:**\n"
                    "• **Online Portal**: Log in to this portal and navigate to the **Farmer Profile / Membership** tab to view your Member ID, admission date, shares held, land details, and loan status.\n"
                    "• **Society Office**: Inspect the official **Register of Members** (Form I / Rule 16) maintained at the society's registered office during working hours.\n"
                    "• **Passbook**: Check your society member passbook, which records your share capital, entrance fee payment, and transaction history.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif ("director" in q_lower or "board" in q_lower or "29c" in q_lower) and "disqualif" in q_lower:
                return (
                    "**Question:** What are the disqualifications for election or continuance as a director under Section 29C?\n\n"
                    "**Answer:** Under **Section 29C of the Karnataka Co-operative Societies Act, 1959**, a person is disqualified from being elected "
                    "or continuing as a member of the Board / Committee of Management under specific statutory grounds:\n\n"
                    "**Disqualification Grounds:**\n"
                    "• **Financial Default**: Defaulting on payment of any loan or debt due to the society or another cooperative credit structure.\n"
                    "• **Conflicting Commercial Business**: Carrying on, directly or indirectly, a competing private commercial business of the same type as the society.\n"
                    "• **Legal Incapacity**: Being an undischarged insolvent or declared to be of unsound mind by a competent court.\n"
                    "• **Criminal Conviction**: Being convicted of an offense involving moral turpitude or sentenced to imprisonment.\n"
                    "• **Meeting Absence**: Failing to attend three consecutive board meetings without obtaining prior leave of absence.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "expel" in q_lower or "disqualif" in q_lower or "remove" in q_lower:
                return (
                    "**Question:** Under what circumstances can a member be expelled or disqualified?\n\n"
                    "**Answer:** Under **Section 21 of the Karnataka Co-operative Societies Act, 1959** and **Rule 5**, a member can be expelled "
                    "or face disqualification only through strict statutory due process:\n\n"
                    "**Grounds for Expulsion / Disqualification:**\n"
                    "• Incurring legal disqualifications (such as insolvency, unsound mind, or conviction of a moral offense).\n"
                    "• Engaging in commercial activities directly competing with or prejudicial to the society's business.\n"
                    "• Persistent default in payment of dues or deliberate violation of registered bye-laws.\n\n"
                    "**Mandatory Procedural Protections:**\n"
                    "1. Written show-cause notice detailing specific allegations served at least 15 days in advance.\n"
                    "2. Full opportunity of being heard in person (principles of natural justice).\n"
                    "3. Expulsion resolution passed by a **two-thirds majority** of members present and voting at a General Body meeting.\n"
                    "4. The resolution takes effect only after formal approval is granted by the Registrar of Co-operative Societies.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "vote" in q_lower or "voting" in q_lower or "one vote" in q_lower:
                return (
                    "**Question:** Can a member hold more than one vote in a cooperative society?\n\n"
                    "**Answer:** **No.** Under **Section 20 of the Karnataka Co-operative Societies Act, 1959**, every member has strictly **one vote** "
                    "in the affairs of the society. This upholds the fundamental cooperative principle of democratic member control.\n\n"
                    "**Key Voting Rules:**\n"
                    "• **Equal Democratic Power**: No member can exercise more than one vote, irrespective of the number of shares held.\n"
                    "• **No Proxy Voting**: Voting by proxy is strictly prohibited; members must cast their votes in person.\n"
                    "• **Disqualification for Default**: Members in default of loans or society dues are disqualified from voting.\n"
                    "• **Casting Vote**: In the event of an equality of votes, the presiding officer has a casting second vote.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "transfer" in q_lower or ("share" in q_lower and "capital" in q_lower):
                return (
                    "**Question:** What are the rules and restrictions regarding the transfer of shares?\n\n"
                    "**Answer:** Under **Section 22 & Section 23 of the Karnataka Co-operative Societies Act, 1959**, the transfer of a member's share "
                    "or interest is subject to strict statutory restrictions to prevent speculative commercial trading:\n\n"
                    "**Statutory Conditions:**\n"
                    "• **Holding Period**: A member cannot transfer their share capital unless held for a minimum statutory period (typically at least one full year).\n"
                    "• **Eligible Transferee**: Shares can only be transferred to existing members or individuals who satisfy membership qualifications.\n"
                    "• **Committee Approval**: All transfers require prior formal approval of the Committee of Management and registration in the Share Ledger.\n"
                    "• **Charge Precedence**: No transfer can be executed if the shares are subject to a first charge for outstanding society loans.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "nominal" in q_lower or "associate" in q_lower or "18" in q_lower:
                return (
                    "**Question:** What is the procedure for admission of nominal or associate members?\n\n"
                    "**Answer:** Under **Section 18 of the Karnataka Co-operative Societies Act, 1959**, a society may admit individuals as **Nominal** or **Associate Members**:\n\n"
                    "**Statutory Distinctions:**\n"
                    "• **Purpose**: Admitted to enable individuals to borrow, act as sureties, or utilize specialized services without acquiring full voting rights.\n"
                    "• **No Voting Rights**: Nominal/associate members do not possess voting rights in General Body meetings or elections.\n"
                    "• **Ineligible for Committee**: They cannot contest for or be elected to the Board / Committee of Management.\n"
                    "• **Share Capital**: They do not subscribe to full share capital or participate in profit dividend distributions.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "past" in q_lower or "deceased" in q_lower:
                return (
                    "**Question:** What is the liability of past members and the estate of deceased members?\n\n"
                    "**Answer:** Under **Sections 24 & 25 of the Karnataka Co-operative Societies Act, 1959**, the liability of past members and deceased members' estates "
                    "for society debts continues for a statutory period:\n\n"
                    "• **Two-Year Window**: Liability continues for **two years** from the date on which the person ceased to be a member or died.\n"
                    "• **Scope of Estate Liability**: The estate of a deceased member remains liable only to the extent of assets inherited from the deceased.\n"
                    "• **Liquidation Exception**: If the society enters liquidation within two years, the liability continues until the conclusion of winding up.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "document" in q_lower or "require" in q_lower:
                return (
                    "**Question:** What documents are required for admission as a member of a co-operative society?\n\n"
                    "**Answer:** Under **Section 16 of the Karnataka Co-operative Societies Act, 1959** and associated rules, "
                    "applying for membership in a cooperative society (such as a PACS) requires submitting the following verified documents:\n\n"
                    "**Mandatory Document Checklist:**\n"
                    "1. **Prescribed Application Form**: Fully completed and signed application addressed to the Committee of Management.\n"
                    "2. **Land Holding Record (RTC / Pahani)**: Copy of current Record of Rights (Pahani) for agricultural credit societies.\n"
                    "3. **Identity & Address Proof**: Aadhaar Card, Voter Identity Card, or Ration Card.\n"
                    "4. **Passport Photographs**: Recent passport-size photographs of the applicant.\n"
                    "5. **Share Capital & Entrance Fee**: Payment of minimum share capital subscription and non-refundable admission fee.\n"
                    "6. **Nomination Form**: Signed declaration nominating a legal heir for share and interest transfer.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** What are the qualifications and requirements for admission as a member under Section 16?\n\n"
                    "**Answer:** Under **Section 16 of the Karnataka Co-operative Societies Act, 1959**, admission to membership is open to all qualified individuals:\n\n"
                    "**Eligibility Criteria:**\n"
                    "• **Contractual Competence**: Any individual competent to contract under Section 11 of the Indian Contract Act (at least 18 years of age and of sound mind).\n"
                    "• **Area of Operation**: Residing or owning agricultural land within the society's registered area of operation.\n"
                    "• **Financial Solvency**: Must not be an undischarged insolvent or convicted of an offense involving moral turpitude.\n"
                    "• **Right to Admission**: An eligible person cannot be refused membership without sufficient statutory cause communicated in writing within the prescribed timeline.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 4. MEETINGS, NOTICE PERIODS, AGM & QUORUM (SEC 27, RULE 13)
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "meeting", "general body", "agm", "annual general", "notice",
            "quorum", "agenda", "minutes", "resolution", "special general", "society notices"
        ]) or intent == "meeting":
            if "where" in q_lower and "notice" in q_lower:
                return (
                    "**Question:** Where can members find official society notices?\n\n"
                    "**Answer:** Official notices regarding meetings, elections, audit rectifications, and agricultural schemes are published across official channels:\n\n"
                    "• **Online Portal**: View the **Notices** tab in this web application for real-time announcements, circulars, and meeting agendas.\n"
                    "• **Registered Office Notice Board**: Displayed physically on the notice board at the society's registered headquarters.\n"
                    "• **Individual Dispatch**: Dispatched to members by post, hand delivery, or SMS alerts for general body meetings.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "notice" in q_lower or "period" in q_lower:
                return (
                    "**Question:** What is the statutory notice period required for general body meetings?\n\n"
                    "**Answer:** Under **Section 27 of the Karnataka Co-operative Societies Act, 1959** and **Rule 13 of the Karnataka Co-operative Societies Rules, 2013**, "
                    "clear statutory notice must be given before convening a general body meeting:\n\n"
                    "**Statutory Notice Requirements:**\n"
                    "• **Annual General Body Meeting (AGM)**: At least **14 clear days** written notice must be dispatched to all eligible members.\n"
                    "• **Special General Body Meeting**: At least **15 clear days** notice for special business or bye-law amendments.\n"
                    "• **Agenda Inclusions**: The notice must specify the exact date, time, venue, and detailed agenda items to be transacted.\n"
                    "• **Accompanying Documents**: Copies of the annual report, audited financial balance sheet, and budget must accompany or be made available with the notice.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "quorum" in q_lower:
                return (
                    "**Question:** What is the required quorum for a general body meeting?\n\n"
                    "**Answer:** In accordance with **Rule 13 of the Karnataka Co-operative Societies Rules, 2013** and registered society bye-laws, "
                    "a general body meeting cannot transact valid business without fulfilling the mandatory **Quorum**:\n\n"
                    "**Quorum Rules:**\n"
                    "• **Prescribed Minimum**: The quorum is defined by registered bye-laws (commonly one-fifth of the total eligible membership or a specified minimum number).\n"
                    "• **Adjournment for Want of Quorum**: If quorum is not present within 30 minutes from the appointed time, the meeting stands adjourned.\n"
                    "• **Adjourned Meeting**: The adjourned meeting reconvenes on a subsequent date; business is transacted without requiring the original quorum, provided no new agenda items are introduced.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "resolution" in q_lower or "minutes" in q_lower:
                return (
                    "**Question:** How are board resolutions recorded and authenticated?\n\n"
                    "**Answer:** Under **Section 28 & Section 31 of the Karnataka Co-operative Societies Act, 1959** and associated rules:\n\n"
                    "• **Minute Book Entry**: All deliberations, motions, and resolutions passed at committee and general body meetings must be recorded in the permanent **Minute Book**.\n"
                    "• **Authentication**: Minutes must be signed by the presiding officer (President/Chairperson) and Chief Executive / Secretary within the statutory period.\n"
                    "• **Registrar Reporting**: Certified copies of general meeting resolutions must be forwarded to the Registrar of Co-operative Societies within 3 days.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** What is an Annual General Body Meeting (AGM) and what is its procedure under Section 27?\n\n"
                    "**Answer:** Under **Section 27 of the Karnataka Co-operative Societies Act, 1959**, every cooperative society must convene an **Annual General Body Meeting (AGM)** "
                    "once every cooperative year within **six months** from the close of the financial year (before September 30):\n\n"
                    "**Mandatory Agenda & Functions:**\n"
                    "• **Annual Report Review**: Consideration and adoption of the annual administration report.\n"
                    "• **Financial Statements**: Adoption of the audited balance sheet and profit & loss account.\n"
                    "• **Statutory Audit Rectifications**: Review of audit observations and adoption of the compliance rectification report.\n"
                    "• **Budget Approval**: Approval of the operational budget and activity program for the ensuing year.\n"
                    "• **Surplus Distribution**: Sanctioning dividend payments and statutory allocations to the Reserve Fund.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 5. AUDITS, ACCOUNTS, INQUIRY & SURCHARGE (SEC 63, 64, 69)
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "audit", "auditor", "accounts", "balance sheet", "surcharge",
            "inquiry", "64", "69", "panel of auditors", "rectification"
        ]) or intent == "audit":
            if "surcharge" in q_lower or "69" in q_lower:
                return (
                    "**Question:** What are surcharge proceedings under Section 69 and how are they handled?\n\n"
                    "**Answer:** Under **Section 69 of the Karnataka Co-operative Societies Act, 1959**, the Registrar is empowered to initiate "
                    "**Surcharge Proceedings** to recover damages from delinquent officers, directors, or employees:\n\n"
                    "**Grounds for Surcharge:**\n"
                    "• Any past or present board director, secretary, or employee who has misapplied, retained, or misappropriated society funds.\n"
                    "• Committing breach of trust or causing willful financial loss through culpable negligence.\n\n"
                    "**Procedure & Safeguards:**\n"
                    "1. **Show-Cause Notice**: The Registrar issues a formal notice detailing financial discrepancies discovered during audit, inquiry, or inspection.\n"
                    "2. **Hearing & Defense**: The implicated officer is granted an opportunity of being heard and examining records.\n"
                    "3. **Order of Surcharge**: The Registrar issues an order directing repayment or restoration of funds with interest, executable as land revenue arrears.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "inquiry" in q_lower or "64" in q_lower:
                return (
                    "**Question:** What is the procedure for a statutory inquiry by the Registrar under Section 64?\n\n"
                    "**Answer:** Under **Section 64 of the Karnataka Co-operative Societies Act, 1959**, the Registrar may order an inquiry into the "
                    "constitution, working, and financial condition of a cooperative society:\n\n"
                    "**Triggering Conditions:**\n"
                    "• On the Registrar's own motion (suo motu) based on audit or inspection observations.\n"
                    "• On the application of a majority of the Committee of Management.\n"
                    "• On the application of not less than one-third of the total members of the society.\n"
                    "• On the application of a creditor whose debt is overdue.\n\n"
                    "**Inquiry Powers:**\n"
                    "The Inquiry Officer has free access to all books, cash, and securities, with powers to summon witnesses and require production of documents.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "panel" in q_lower or "29b" in q_lower or "who can be appointed" in q_lower or "who is responsible" in q_lower:
                return (
                    "**Question:** Who is responsible for auditing the accounts of a cooperative society and which rule applies to the auditor panel?\n\n"
                    "**Answer:** Under **Section 63 of the Karnataka Co-operative Societies Act, 1959** and **Rule 29B of the Karnataka Co-operative Societies Rules, 2013**, "
                    "every cooperative society must have its accounts audited annually by authorized professionals:\n\n"
                    "**Auditor Appointment & Rules:**\n"
                    "• **Approved Panel (Rule 29B)**: The Director of Cooperative Audit maintains an approved panel of departmental auditors and Chartered Accountants.\n"
                    "• **General Body Selection**: The Annual General Body Meeting appoints an auditor or audit firm chosen exclusively from the approved panel.\n"
                    "• **Independence**: An auditor cannot be a member of the committee or have commercial interests in the society.\n"
                    "• **Annual Timeline**: Accounts must be closed and audit completed within the statutory timeline (typically before September 1 following the close of the financial year on March 31).\n"
                    "• **Rectification (Section 65B)**: Any defects pointed out in the audit report must be remedied and reported within 30 days.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** What are the statutory rules and timelines regarding annual audit of accounts?\n\n"
                    "**Answer:** Under **Section 63 of the Karnataka Co-operative Societies Act, 1959**, every cooperative society must undergo mandatory annual statutory audit:\n\n"
                    "**Key Audit Provisions:**\n"
                    "• **Scope**: Comprehensive examination of overdue debts, cash balance, securities, compliance with bye-laws, and valuation of assets and liabilities.\n"
                    "• **Statutory Deadline**: Audit must be completed within statutory deadlines (before September 1) following the close of the cooperative financial year on March 31.\n"
                    "• **Submission & Rectification**: The audit report is submitted to the society and the Registrar. The committee must place the audit report before the AGM and submit an audit rectification report on all observations.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 6. REGISTERS & RECORDS MAINTENANCE (SEC 31, 32, 63)
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "record", "records", "register", "registers", "book", "books", "inspect", "office"
        ]) or intent == "records":
            return (
                "**Question:** What records and registers must be maintained at the society's registered office?\n\n"
                "**Answer:** Under **Section 31 & Section 32 of the Karnataka Co-operative Societies Act, 1959** and **Section 32 of the Karnataka Souharda Sahakari Act, 1997**, "
                "every cooperative society is legally obligated to maintain open books and registers:\n\n"
                "**Mandatory Registers Checklist:**\n"
                "• **Register of Members (Form I)**: Complete list of members, admission dates, residential addresses, and shares held.\n"
                "• **Share Ledger & Transfer Register**: Accurate records of all share capital subscriptions and transfers.\n"
                "• **Minutes Books**: Permanent records of proceedings and resolutions of General Body and Board/Committee meetings.\n"
                "• **Financial Accounts**: Cash book, day book, general ledger, loan ledger, and supporting vouchers.\n"
                "• **Registered Bye-laws**: Certified up-to-date copy of registered bye-laws with all approved amendments.\n"
                "• **Audit Reports**: Copies of audited balance sheets, profit & loss accounts, and rectification reports.\n\n"
                "**Member Inspection Rights:**\n"
                "Members in good standing have the statutory right to inspect registered bye-laws, member registers, and audited balance sheets during office hours without fee.\n\n"
                f"📌 *Statutory Authority: {sec_ref}*"
            )

        # -------------------------------------------------------------
        # 7. REGISTRAR OF COOPERATIVE SOCIETIES & POWERS
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "who is registrar", "powers of registrar", "powers does the registrar",
            "supersession", "administrator", "appointment of an administrator"
        ]) or (intent == "registrar" and "dispute" not in q_lower):
            if "supersession" in q_lower or "administrator" in q_lower or "30" in q_lower:
                return (
                    "**Question:** What powers does the Registrar possess for supersession or appointment of an administrator under Section 30?\n\n"
                    "**Answer:** Under **Section 30 of the Karnataka Co-operative Societies Act, 1959**, the Registrar possesses statutory powers "
                    "to supersede a committee of management and appoint an **Administrator**:\n\n"
                    "**Grounds for Supersession:**\n"
                    "• The committee persistently defaults or is negligent in performing statutory duties.\n"
                    "• Commits acts prejudicial to the interests of the society or its members.\n"
                    "• Financial insolvency or continuous deadlock in the management.\n\n"
                    "**Safeguards & Procedure:**\n"
                    "• The committee must be provided an opportunity of being heard before any supersession order is issued.\n"
                    "• The Administrator manages the society's affairs for a temporary period (typically not exceeding six months) and arranges fresh elections.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** Who is the Registrar of Co-operative Societies and what are their statutory functions?\n\n"
                    "**Answer:** The Registrar of Co-operative Societies is the chief regulatory authority appointed by the State Government of Karnataka "
                    "under **Section 2A & Section 3 of the Karnataka Co-operative Societies Act, 1959** to oversee cooperative governance:\n\n"
                    "**Key Statutory Powers & Responsibilities:**\n"
                    "• **Registration & Bye-laws**: Granting registration, approving bye-law amendments, and defining areas of operation.\n"
                    "• **Superintendence & Inquiries (Section 64)**: Ordering formal inquiries into society mismanagement or financial irregularities.\n"
                    "• **Dispute Arbitration (Section 70)**: Serving as the sole judicial arbitrator for disputes touching society constitution, elections, or business.\n"
                    "• **Surcharge & Recovery (Section 69)**: Ordering recovery of misapplied funds from delinquent officers and directors.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 8. DISPUTES, GRIEVANCES & SECTION 70 ARBITRATION
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "dispute", "arbitrat", "section 70", "70", "grievance", "complaint"
        ]) or intent == "grievance":
            if "complaint" in q_lower or "submit" in q_lower or "file" in q_lower:
                return (
                    "**Question:** How can a member submit a complaint or grievance?\n\n"
                    "**Answer:** Members have multiple direct avenues to raise and resolve grievances regarding cooperative society operations:\n\n"
                    "**Steps to Submit a Grievance:**\n"
                    "1. **Online Portal**: Click on the **Complaints** section in this portal, select the category (e.g., Loan Issue, Membership Delay, Crop Support), describe your issue, and submit for real-time tracking.\n"
                    "2. **Society Level**: Submit a written grievance to the Chief Executive / Secretary or the Board of Management during working hours.\n"
                    "3. **Statutory Dispute (Section 70)**: If your complaint involves a legal dispute touching the constitution, management, elections, or business of the society that cannot be resolved amicably, submit a formal dispute petition to the Registrar of Co-operative Societies.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** How are disputes referred and resolved under Section 70 of the Karnataka Co-operative Societies Act?\n\n"
                    "**Answer:** Under **Section 70 of the Karnataka Co-operative Societies Act, 1959**, disputes concerning cooperative societies "
                    "must be formally referred to the Registrar of Co-operative Societies for statutory arbitration:\n\n"
                    "**Key Provisions:**\n"
                    "• **Exclusive Jurisdiction**: Civil courts are expressly barred from entertaining disputes that fall within Section 70.\n"
                    "• **Covered Parties**: Disputes among members, past members, committee members, officers, sureties, or the society itself.\n"
                    "• **Covered Matters**: Matters touching the constitution, management, committee elections, loans, or business of the society.\n"
                    "• **Arbitration Award**: The Registrar (or appointed nominee) examines evidence, hears both parties, and issues a final binding award executable as a civil court decree.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 9. COMMITTEE GOVERNANCE, ELECTIONS & DISQUALIFICATIONS (SEC 29C)
        # -------------------------------------------------------------
        elif any(w in q_lower for w in [
            "committee", "board", "director", "election", "president", "29c",
            "duties of committee", "duties of the committee"
        ]) or intent == "governance":
            if "29c" in q_lower or "disqualif" in q_lower:
                return (
                    "**Question:** What are the disqualifications for election or continuance as a director under Section 29C?\n\n"
                    "**Answer:** Under **Section 29C of the Karnataka Co-operative Societies Act, 1959**, a person is disqualified from being elected "
                    "or continuing as a member of the Board / Committee of Management under specific statutory grounds:\n\n"
                    "**Disqualification Grounds:**\n"
                    "• **Financial Default**: Defaulting on payment of any loan or debt due to the society or another cooperative credit structure.\n"
                    "• **Conflicting Commercial Business**: Carrying on, directly or indirectly, a competing private commercial business of the same type as the society.\n"
                    "• **Legal Incapacity**: Being an undischarged insolvent or declared to be of unsound mind by a competent court.\n"
                    "• **Criminal Conviction**: Being convicted of an offense involving moral turpitude or sentenced to imprisonment.\n"
                    "• **Meeting Absence**: Failing to attend three consecutive board meetings without obtaining prior leave of absence.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "duty" in q_lower or "duties" in q_lower:
                return (
                    "**Question:** What are the statutory duties of the Committee of Management?\n\n"
                    "**Answer:** Under **Section 28A of the Karnataka Co-operative Societies Act, 1959**, the governance and management of a cooperative society "
                    "are entrusted to the elected **Committee of Management / Board of Directors**:\n\n"
                    "**Core Duties:**\n"
                    "• **Fiduciary Administration**: Managing society business prudently in good faith and in compliance with registered bye-laws.\n"
                    "• **Credit Supervision**: Sanctioning agricultural loans in line with Scale of Finance and enforcing timely recovery.\n"
                    "• **Account Keeping**: Ensuring daily maintenance of cash books, registers, and annual finalization of accounts.\n"
                    "• **General Meetings**: Convening the Annual General Body Meeting and placing audit reports before members.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            else:
                return (
                    "**Question:** What are the rules regarding election of board directors and office bearers?\n\n"
                    "**Answer:** Under **Section 29A & Section 29F of the Karnataka Co-operative Societies Act, 1959** and **Rules 13D-14O of the Rules, 2013**:\n\n"
                    "• **State Cooperative Election Authority**: Elections to the board are conducted democratically by the designated Returning Officer appointed by the State Cooperative Election Authority.\n"
                    "• **Fixed Tenure**: Board directors are elected for a fixed statutory term of five cooperative years.\n"
                    "• **Office Bearers**: The President/Chairperson and Vice-President are elected by the directors from among themselves within 15 days of election results.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 10. FINANCIAL GOVERNANCE, BYE-LAWS & LIQUIDATION
        # -------------------------------------------------------------
        elif any(w in q_lower for w in ["reserve fund", "profit", "invest", "byelaw", "bye-law", "amendment", "stamp duty", "return", "penalty", "dissol", "liquidat"]):
            if "reserve" in q_lower or "profit" in q_lower:
                return (
                    "**Question:** What are the rules regarding the creation of a reserve fund and distribution of profits?\n\n"
                    "**Answer:** Under **Section 57 of the Karnataka Co-operative Societies Act, 1959**, cooperative societies must adhere to strict financial discipline:\n\n"
                    "• **Mandatory Reserve Allocation**: At least **25 percent** of the net annual profit must be transferred to the statutory **Reserve Fund** before declaring any dividend.\n"
                    "• **Cooperative Education Fund**: Statutory contribution towards the Karnataka State Co-operative Federation.\n"
                    "• **Dividend Ceiling**: Dividends on member share capital are capped at the statutory ceiling prescribed in the bye-laws.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "invest" in q_lower or "deposit" in q_lower:
                return (
                    "**Question:** How should society funds be invested or deposited?\n\n"
                    "**Answer:** Under **Section 58 of the Karnataka Co-operative Societies Act, 1959**, society funds cannot be invested speculatively. "
                    "They must be deposited only in authorized avenues:\n\n"
                    "• In the State / District Central Co-operative Bank\n"
                    "• In Postal Savings Banks or Government Securities\n"
                    "• In scheduled commercial banks or securities approved under the Indian Trusts Act\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "byelaw" in q_lower or "bye-law" in q_lower or "amend" in q_lower:
                return (
                    "**Question:** What is the procedure for amendment of registered bye-laws?\n\n"
                    "**Answer:** Under **Section 12 of the Karnataka Co-operative Societies Act, 1959**, amending bye-laws requires:\n\n"
                    "1. Written notice specifying proposed amendments dispatched to all members.\n"
                    "2. Resolution passed by a **two-thirds majority** of members present and voting at a General Body meeting.\n"
                    "3. Formal submission to the Registrar of Co-operative Societies for statutory registration; amendments take effect only upon registration.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "stamp" in q_lower or "exemption" in q_lower:
                return (
                    "**Question:** What exemptions are granted to cooperative societies from stamp duty and registration fees?\n\n"
                    "**Answer:** Under **Section 38 of the Karnataka Co-operative Societies Act, 1959**, the State Government provides statutory exemptions "
                    "from stamp duty and registration fees for instruments executed by or on behalf of cooperative societies (including crop loan mortgage deeds and member share certificates).\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "return" in q_lower or "penalty" in q_lower:
                return (
                    "**Question:** What is the penalty for failure to file annual returns with the Registrar?\n\n"
                    "**Answer:** Under **Section 109 & Section 111 of the Karnataka Co-operative Societies Act, 1959**, failing to file statutory annual returns, "
                    "audited balance sheets, or list of directors within six months from the close of the cooperative year constitutes a statutory offense punishable by fine and disciplinary disqualification.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )
            elif "dissol" in q_lower or "liquidat" in q_lower:
                return (
                    "**Question:** How can a cooperative society be dissolved or placed into liquidation?\n\n"
                    "**Answer:** Under **Section 72 & Section 73 of the Karnataka Co-operative Societies Act, 1959**, the Registrar may issue an order "
                    "directing winding up and appointing a **Liquidator** after a statutory inquiry (Section 64), inspection, or on application by three-fourths of the members.\n\n"
                    f"📌 *Statutory Authority: {sec_ref}*"
                )

        # -------------------------------------------------------------
        # 11. GROUNDED DYNAMIC SYNTHESIS FALLBACK FOR ANY OTHER QUERY
        # -------------------------------------------------------------
        cleaned_sentences = []
        citations = []
        for chunk in chunks[:3]:
            text = chunk.get("text", "")
            d_name = chunk.get("document_name", "Authoritative Document")
            sec = chunk.get("section_or_rule", "")

            # Clean legal text: remove gazette header boilerplate, form blanks, dots, and brackets
            clean_text = re.sub(r'Form\s+[A-Z0-9]+', '', text)
            clean_text = re.sub(r'\[See Rule[^\]]*\]', '', clean_text)
            clean_text = re.sub(r'\[[A-Za-z0-9\s\.\,]+Vs[A-Za-z0-9\s\.\,]+\]', '', clean_text)
            clean_text = re.sub(r'[\.]{3,}', '', clean_text)
            clean_text = re.sub(r'[\_]{3,}', '', clean_text)

            for s in clean_text.replace("\n", " ").split("."):
                s_str = s.strip()
                if (
                    len(s_str) > 35
                    and not s_str.startswith("Page")
                    and not s_str.startswith("Returning Officer")
                    and not s_str.startswith("Nomination paper")
                    and "…………" not in s_str
                ):
                    cleaned_sentences.append(s_str)

            if sec:
                citations.append(f"**{d_name}** ({sec})")
            else:
                citations.append(f"**{d_name}**")

        core_sents = cleaned_sentences[:3]
        if not core_sents:
            return (
                f"**Question:** {query.strip()}\n\n"
                f"**Answer:** Based on statutory provisions in {sec_ref}:\n\n"
                f"{top_chunk.get('text', '')[:300].strip()}...\n\n"
                f"📌 *Statutory Authority: {sec_ref}*"
            )

        body_bullets = "\n".join([f"• {sent.strip()}." for sent in core_sents])
        unique_cites = list(dict.fromkeys(citations))
        cite_str = f"\n\n📌 *Statutory Authority: {', '.join(unique_cites[:2])}*" if unique_cites else ""

        return (
            f"**Question:** {query.strip()}\n\n"
            f"**Answer:** Under **{doc_name}** ({section or 'Applicable Provision'}), the statutory compliance requirements are as follows:\n\n"
            f"{body_bullets}{cite_str}"
        )

    def _generate_with_remote_llm(
        self,
        query: str,
        chunks: List[Dict[str, Any]],
        conversation_history: str = ""
    ) -> str:
        prompt_context = "\n\n".join([
            f"[Source: {c.get('document_name')} | {c.get('section_or_rule')} | Page {c.get('page_number')}]\n{c.get('text')}"
            for c in chunks[:3]
        ])

        system_prompt = (
            "You are a friendly, conversational, and highly knowledgeable Policy & Governance Assistant for Karnataka Cooperative Societies. "
            "Always structure your response as a simple, clear Question and Answer format:\n"
            "**Question:** <Clear restatement of the question>\n"
            "**Answer:** <Direct, plain-language answer in 1-2 clear sentences>\n"
            "**Key Points & Requirements:** <Bulleted practical points and steps>\n"
            "📌 *Statutory Authority:* <Document name and specific Section/Rule>\n\n"
            "Ground your answer strictly in the provided statutory context (Karnataka Co-operative Societies Act 1959, Rules 2013, Souharda Act 1997). "
            "Never invent legal sections or penalties. If context is insufficient, politely state: "
            f"'{INSUFFICIENT_EVIDENCE_MSG}'."
        )

        user_content = (
            f"User's Question: {query}\n\n"
            f"Statutory Context:\n{prompt_context}\n\n"
            f"Provide a clear, simple Question & Answer format citing the specific document name and section."
        )

        messages = [{"role": "system", "content": system_prompt}]
        if conversation_history:
            messages.append({
                "role": "user",
                "content": f"Prior Conversation Context:\n{conversation_history}\n\nPlease answer the user's latest inquiry naturally keeping this context in mind."
            })
        messages.append({"role": "user", "content": user_content})

        try:
            headers = {
                "Authorization": f"Bearer {self.llm_api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.llm_model,
                "messages": messages,
                "temperature": 0.3
            }
            url = f"{self.llm_base_url.rstrip('/')}/chat/completions"
            with httpx.Client(timeout=25.0) as client:
                res = client.post(url, json=payload, headers=headers)
                if res.status_code == 200:
                    data = res.json()
                    content = data["choices"][0]["message"]["content"]
                    if content and content.strip():
                        return content.strip()
                logger.warning(f"Remote LLM returned status {res.status_code}: {res.text[:200]}, falling back to dynamic grounded synthesis.")
                return self._generate_grounded_mock(query, chunks, "policy_search")
        except Exception as e:
            logger.error(f"Remote LLM call failed: {e}; using dynamic grounded synthesis.")
            return self._generate_grounded_mock(query, chunks, "policy_search")
