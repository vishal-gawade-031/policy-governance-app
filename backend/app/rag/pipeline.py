import os
import re
import json
import logging
from typing import List, Dict, Any, Optional
import pymupdf

logger = logging.getLogger(__name__)

class DocumentIngestionPipeline:
    def __init__(self, base_dir: str = "knowledge_base"):
        self.base_dir = base_dir
        self.doc_dir = os.path.join(base_dir, "documents")
        self.processed_dir = os.path.join(base_dir, "processed")
        self.chunks_dir = os.path.join(base_dir, "chunks")
        self.embeddings_dir = os.path.join(base_dir, "embeddings")

        os.makedirs(self.doc_dir, exist_ok=True)
        os.makedirs(self.processed_dir, exist_ok=True)
        os.makedirs(self.chunks_dir, exist_ok=True)
        os.makedirs(self.embeddings_dir, exist_ok=True)

    def clean_text(self, text: str) -> str:
        # Normalize whitespace and strange characters
        text = re.sub(r'[\r\f]', ' ', text)
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()

    def detect_section(self, text: str) -> Optional[str]:
        # Match common section or rule patterns in Karnataka statutory acts
        m = re.search(r'(?:Section\s+)?(\d+[A-Z]?)\.\s+([A-Z][A-Za-z0-9\s,\-\(\)]+)', text)
        if m:
            sec_num = m.group(1)
            title = m.group(2).strip().split('\n')[0][:60]
            return f"Section {sec_num}: {title}"
        m_rule = re.search(r'Rule\s+(\d+[A-Z]?)\.?\s*([A-Za-z0-9\s,\-\(\)]+)?', text, re.IGNORECASE)
        if m_rule:
            rule_num = m_rule.group(1)
            title = (m_rule.group(2) or "").strip().split('\n')[0][:50]
            return f"Rule {rule_num}: {title}" if title else f"Rule {rule_num}"
        return None

    def detect_topic(self, text: str, section: Optional[str]) -> str:
        t_lower = (text + " " + (section or "")).lower()
        if any(w in t_lower for w in ["member", "admission", "share", "cessation", "disqualification"]):
            return "Membership & Rights"
        if any(w in t_lower for w in ["general body", "general meeting", "special general", "quorum", "minutes"]):
            return "Meetings & Resolutions"
        if any(w in t_lower for w in ["audit", "auditor", "accounts", "balance sheet", "surcharge"]):
            return "Audit & Accounts"
        if any(w in t_lower for w in ["committee", "board", "director", "election", "president", "secretary"]):
            return "Management & Governance"
        if any(w in t_lower for w in ["dispute", "arbitration", "registrar", "appeal", "tribunal"]):
            return "Disputes & Settlement"
        if any(w in t_lower for w in ["loan", "credit", "charge", "mortgage"]):
            return "Loans & Credit"
        if any(w in t_lower for w in ["registration", "bye-law", "amendment"]):
            return "Registration & Bye-laws"
        return "General Governance"

    def process_pdf(
        self,
        pdf_path: str,
        doc_name: str,
        source_id: str,
        source_url: str = "",
        chunk_size: int = 700,
        chunk_overlap: int = 150
    ) -> List[Dict[str, Any]]:
        """
        Extracts pages, splits into semantic chunks with full citation metadata.
        """
        if not os.path.exists(pdf_path):
            logger.warning(f"File not found: {pdf_path}")
            return []

        doc = pymupdf.open(pdf_path)
        chunks = []
        chunk_idx = 1
        current_section = None

        for page_num in range(len(doc)):
            page_text = doc[page_num].get_text("text")
            cleaned = self.clean_text(page_text)
            if not cleaned or len(cleaned) < 40:
                continue

            # Check if this page introduces a new section
            detected_sec = self.detect_section(cleaned)
            if detected_sec:
                current_section = detected_sec

            # Paragraph-aware chunking
            paragraphs = cleaned.split("\n\n")
            buffer = ""
            for p in paragraphs:
                p = p.strip()
                if not p:
                    continue
                if len(buffer) + len(p) < chunk_size:
                    buffer = (buffer + "\n\n" + p).strip() if buffer else p
                else:
                    if buffer:
                        sec = self.detect_section(buffer) or current_section or f"Page {page_num + 1}"
                        topic = self.detect_topic(buffer, sec)
                        chunk_id = f"{source_id}_CH_{chunk_idx:04d}"
                        chunks.append({
                            "chunk_id": chunk_id,
                            "source_id": source_id,
                            "document_name": doc_name,
                            "section_or_rule": sec,
                            "page_number": page_num + 1,
                            "topic": topic,
                            "text": buffer,
                            "source_url": source_url,
                            "version": "1.0",
                            "reviewer_status": "Verified"
                        })
                        chunk_idx += 1
                        # Retain overlap
                        buffer = buffer[-chunk_overlap:] + " " + p
                    else:
                        buffer = p

            if buffer:
                sec = self.detect_section(buffer) or current_section or f"Page {page_num + 1}"
                topic = self.detect_topic(buffer, sec)
                chunk_id = f"{source_id}_CH_{chunk_idx:04d}"
                chunks.append({
                    "chunk_id": chunk_id,
                    "source_id": source_id,
                    "document_name": doc_name,
                    "section_or_rule": sec,
                    "page_number": page_num + 1,
                    "topic": topic,
                    "text": buffer,
                    "source_url": source_url,
                    "version": "1.0",
                    "reviewer_status": "Verified"
                })
                chunk_idx += 1

        logger.info(f"Processed '{doc_name}': {len(chunks)} chunks generated.")
        return chunks

    def ingest_all_authoritative_documents(self) -> List[Dict[str, Any]]:
        all_chunks = []
        files = [
            {
                "file": "Karnataka_Cooperative_Societies_Act_1959.pdf",
                "name": "Karnataka Co-operative Societies Act, 1959",
                "source_id": "SRC_ACT1959",
                "source_url": "https://mysocietyclub.com/assets/bye-laws/THE-KARNATAKA-CO-OPERATIVE-SOCIETIES-ACT-1959.pdf"
            },
            {
                "file": "Karnataka_Cooperative_Societies_Rules_2013.pdf",
                "name": "Karnataka Co-operative Societies Rules, 2013",
                "source_id": "SRC_RULES",
                "source_url": "https://www.karnatakadht.org/english/pdf/KCS-RULES-2013.pdf"
            },
            {
                "file": "Karnataka_Souharda_Sahakari_Act_1997.pdf",
                "name": "Karnataka Souharda Sahakari Act, 1997",
                "source_id": "SRC_SOUHARDA",
                "source_url": "https://souharda.coop/download/Act%20English.pdf"
            }
        ]

        for item in files:
            path = os.path.join(self.doc_dir, item["file"])
            if os.path.exists(path):
                chunks = self.process_pdf(
                    pdf_path=path,
                    doc_name=item["name"],
                    source_id=item["source_id"],
                    source_url=item["source_url"]
                )
                all_chunks.extend(chunks)

        # Save all chunks to JSON
        output_file = os.path.join(self.chunks_dir, "master_chunks.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(all_chunks, f, indent=2, ensure_ascii=False)
        logger.info(f"Saved total {len(all_chunks)} chunks to {output_file}")
        return all_chunks
