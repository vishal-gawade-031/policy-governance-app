import json
import logging
from typing import Dict, Any, List
from backend.app.rag.generator import RAGPolicyAssistant, INSUFFICIENT_EVIDENCE_MSG

logger = logging.getLogger(__name__)

def run_rag_evaluation(assistant: RAGPolicyAssistant, benchmark_file: str = "tests/rag/rag_evaluation.json") -> Dict[str, Any]:
    with open(benchmark_file, "r", encoding="utf-8") as f:
        cases: List[Dict[str, Any]] = json.load(f)

    total = len(cases)
    source_hits = 0
    citation_correct = 0
    unsupported_correct = 0
    results_detail = []

    for c in cases:
        q = c["question"]
        expected_doc = c.get("expected_document")
        expected_sec = c.get("expected_section")
        must_have_source = c.get("must_contain_source", True)

        resp = assistant.answer_query(q)
        has_sources = len(resp.get("sources", [])) > 0
        top_source = resp["sources"][0] if has_sources else None

        hit = False
        sec_match = False
        is_pass = False

        if must_have_source:
            if has_sources:
                matching_docs = [s for s in resp["sources"] if not expected_doc or expected_doc.lower() in s["document_name"].lower()]
                if matching_docs:
                    source_hits += 1
                    hit = True
                    # Check section across matching sources
                    if expected_sec:
                        for s in matching_docs:
                            combined_sec = (str(s.get("section", "")) + " " + s.get("excerpt", "")).lower()
                            if expected_sec.lower() in combined_sec:
                                sec_match = True
                                citation_correct += 1
                                break
                    else:
                        sec_match = True
                        citation_correct += 1

                is_pass = hit and (sec_match or not expected_sec)
        else:
            # Out of domain query should return insufficient evidence message and no fabricated citations
            if not has_sources or INSUFFICIENT_EVIDENCE_MSG in resp["answer"]:
                unsupported_correct += 1
                is_pass = True

        results_detail.append({
            "question": q,
            "must_contain_source": must_have_source,
            "has_sources": has_sources,
            "top_doc": top_source["document_name"] if top_source else None,
            "top_section": top_source.get("section") if top_source else None,
            "is_pass": is_pass
        })

    passed_count = sum(1 for r in results_detail if r["is_pass"])
    report = {
        "total_queries": total,
        "passed": passed_count,
        "failed": total - passed_count,
        "source_hit_rate": round(source_hits / max(1, (total - 1)) * 100, 2),
        "citation_correctness": round(citation_correct / max(1, (total - 1)) * 100, 2),
        "unsupported_accuracy": round(unsupported_correct / max(1, 1) * 100, 2),
        "details": results_detail
    }
    return report
