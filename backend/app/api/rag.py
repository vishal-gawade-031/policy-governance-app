from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from backend.app.database.session import get_db
from backend.app.models.models import LegalDocument, LegalChunk, User, Role
from backend.app.auth.security import get_current_user, require_role
from backend.app.schemas.schemas import RAGSearchRequest
from backend.app.rag.pipeline import DocumentIngestionPipeline
from backend.app.rag.vector_store import HybridVectorStore
from backend.app.rag.intent_classifier import IntentClassifier
from backend.app.rag.generator import RAGPolicyAssistant
from backend.app.rag.evaluation import run_rag_evaluation

router = APIRouter(prefix="/api/rag", tags=["RAG & Knowledge Base"])

vector_store = HybridVectorStore()
intent_classifier = IntentClassifier()
assistant = RAGPolicyAssistant(vector_store, intent_classifier)

@router.post("/ingest")
def trigger_ingest(
    current_user: User = Depends(require_role([Role.ADMIN])),
    db: Session = Depends(get_db)
):
    pipeline = DocumentIngestionPipeline()
    chunks = pipeline.ingest_all_authoritative_documents()
    vector_store.build_index(chunks)

    # Sync chunks to DB
    for c in chunks:
        existing = db.query(LegalChunk).filter(LegalChunk.chunk_id == c["chunk_id"]).first()
        if not existing:
            chunk_rec = LegalChunk(
                chunk_id=c["chunk_id"],
                source_id=c["source_id"],
                document_name=c["document_name"],
                section_or_rule=c.get("section_or_rule"),
                page_number=c.get("page_number"),
                topic=c.get("topic"),
                text=c["text"],
                source_url=c.get("source_url"),
                version=c.get("version", "1.0"),
                reviewer_status="Verified"
            )
            db.add(chunk_rec)
    db.commit()

    return {
        "status": "success",
        "total_chunks_indexed": len(chunks),
        "message": "Authoritative documents successfully ingested and indexed into RAG vector store."
    }

@router.post("/search")
def search_rag(req: RAGSearchRequest):
    results = vector_store.search(
        query=req.query,
        top_k=req.top_k,
        threshold=req.threshold if req.threshold is not None else 0.25
    )
    return {
        "query": req.query,
        "count": len(results),
        "results": results
    }

@router.get("/stats")
def rag_stats():
    return {
        "status": "ready",
        "indexed_chunks_count": len(vector_store.chunks),
        "storage_path": vector_store.storage_dir,
        "similarity_threshold": assistant.similarity_threshold,
        "top_k": assistant.top_k,
        "is_llm_configured": bool(assistant.llm_api_key)
    }

@router.post("/evaluate")
def evaluate_rag(current_user: User = Depends(require_role([Role.ADMIN]))):
    report = run_rag_evaluation(assistant)
    return report
