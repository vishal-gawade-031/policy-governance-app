import sys
sys.path.insert(0, ".")

from backend.app.rag.vector_store import HybridVectorStore
from backend.app.rag.intent_classifier import IntentClassifier
from backend.app.rag.generator import RAGPolicyAssistant
from backend.app.rag.evaluation import run_rag_evaluation

vs = HybridVectorStore()
ic = IntentClassifier()
asst = RAGPolicyAssistant(vs, ic)
report = run_rag_evaluation(asst)

print("Passed:", report["passed"], "Failed:", report["failed"])
for idx, d in enumerate(report["details"]):
    if not d["is_pass"]:
        print(f"[{idx+1}] Fail: {d['question']}")
        print(f"     Has sources: {d['has_sources']}, Top doc: {d['top_doc']}, Sec: {d['top_section']}")
