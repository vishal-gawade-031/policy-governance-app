import os
import shutil
import re
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database.session import get_db
from backend.app.models.models import LegalDocument, LegalChunk, User, Role, ActivityLog
from backend.app.auth.security import get_current_user, require_role
from backend.app.services.document_analyzer import DocumentAnalyzer
from backend.app.services.policy_comparator import PolicyComparator
from backend.app.rag.pipeline import DocumentIngestionPipeline
from backend.app.rag.vector_store import HybridVectorStore

router = APIRouter(prefix="/api/documents", tags=["Documents & Review"])

UPLOAD_DIR = "knowledge_base/documents"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

def get_safe_filename(filename: str) -> str:
    cleaned = re.sub(r'[^a-zA-Z0-9_\-\.]', '_', filename)
    return cleaned

@router.get("")
def list_documents(
    source_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    q = db.query(LegalDocument)
    if source_type:
        q = q.filter(LegalDocument.source_type == source_type)
    docs = q.all()
    return [
        {
            "id": d.id,
            "source_id": d.source_id,
            "title": d.title,
            "source_type": d.source_type,
            "jurisdiction": d.jurisdiction,
            "version_date": d.version_date,
            "ingestion_status": d.ingestion_status,
            "review_status": d.review_status,
            "total_chunks": d.total_chunks,
            "source_url": d.source_url,
            "file_path": d.file_path,
            "has_file": bool(d.file_path and os.path.exists(os.path.normpath(d.file_path))),
            "filename": os.path.basename(d.file_path) if d.file_path else ""
        }
        for d in docs
    ]

@router.get("/{id}")
def get_document(id: int, db: Session = Depends(get_db)):
    doc = db.query(LegalDocument).filter(LegalDocument.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return {
        "id": doc.id,
        "source_id": doc.source_id,
        "title": doc.title,
        "source_type": doc.source_type,
        "jurisdiction": doc.jurisdiction,
        "version_date": doc.version_date,
        "ingestion_status": doc.ingestion_status,
        "review_status": doc.review_status,
        "total_chunks": doc.total_chunks,
        "chunks": [
            {
                "chunk_id": c.chunk_id,
                "section": c.section_or_rule,
                "page": c.page_number,
                "topic": c.topic,
                "text": c.text[:300] + "..." if len(c.text) > 300 else c.text
            }
            for c in doc.chunks[:20]
        ]
    }

@router.get("/{id}/view")
def view_document_file(id: int, db: Session = Depends(get_db)):
    doc = db.query(LegalDocument).filter(LegalDocument.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = os.path.normpath(doc.file_path) if doc.file_path else None
    if not file_path or not os.path.exists(file_path):
        # Fallback check in UPLOAD_DIR
        fallback = os.path.join(UPLOAD_DIR, get_safe_filename(doc.title + ".pdf"))
        if os.path.exists(fallback):
            file_path = fallback
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Document file for '{doc.title}' not found on server disk. Please ensure PDF is placed in {UPLOAD_DIR}."
            )

    media_type = "application/pdf" if file_path.lower().endswith(".pdf") else "text/plain"
    filename = os.path.basename(file_path)
    return FileResponse(
        path=file_path,
        media_type=media_type,
        headers={"Content-Disposition": f'inline; filename="{filename}"'}
    )

@router.get("/{id}/download")
def download_document_file(id: int, db: Session = Depends(get_db)):
    doc = db.query(LegalDocument).filter(LegalDocument.id == id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = os.path.normpath(doc.file_path) if doc.file_path else None
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(
            status_code=404,
            detail=f"Document file for '{doc.title}' not found on server disk. Please ensure PDF is placed in {UPLOAD_DIR}."
        )

    filename = os.path.basename(file_path)
    return FileResponse(
        path=file_path,
        media_type="application/octet-stream",
        filename=filename
    )

@router.get("/source/{source_id}/view")
def view_document_by_source(source_id: str, db: Session = Depends(get_db)):
    doc = db.query(LegalDocument).filter(LegalDocument.source_id == source_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail=f"Document with source_id '{source_id}' not found")
    return view_document_file(doc.id, db)

@router.get("/source/{source_id}/download")
def download_document_by_source(source_id: str, db: Session = Depends(get_db)):
    doc = db.query(LegalDocument).filter(LegalDocument.source_id == source_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail=f"Document with source_id '{source_id}' not found")
    return download_document_file(doc.id, db)

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(...),
    source_type: str = Form("Society Bye-Laws"),
    jurisdiction: str = Form("Karnataka"),
    version_date: str = Form("2026"),
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN])),
    db: Session = Depends(get_db)
):
    # Validation
    if not file.filename.lower().endswith(('.pdf', '.txt', '.doc', '.docx')):
        raise HTTPException(status_code=400, detail="Invalid file type. Allowed: .pdf, .txt, .doc, .docx")

    safe_name = get_safe_filename(file.filename)
    dest_path = os.path.join(UPLOAD_DIR, safe_name)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Read and check size
    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds maximum allowed size of 10MB")

    with open(dest_path, "wb") as f:
        f.write(contents)

    count = db.query(LegalDocument).count() + 1
    source_id = f"SRC_CUSTOM_{count:03d}"

    doc_record = LegalDocument(
        source_id=source_id,
        title=title,
        source_type=source_type,
        jurisdiction=jurisdiction,
        version_date=version_date,
        file_path=dest_path,
        ingestion_status="In Progress",
        review_status="Needs legal review"
    )
    db.add(doc_record)
    db.commit()
    db.refresh(doc_record)

    # Auto ingest into RAG pipeline if PDF
    chunks_created = 0
    if safe_name.lower().endswith(".pdf"):
        pipeline = DocumentIngestionPipeline()
        chunks = pipeline.process_pdf(dest_path, title, source_id)
        chunks_created = len(chunks)
        for c in chunks:
            chunk_rec = LegalChunk(
                chunk_id=c["chunk_id"],
                source_id=source_id,
                document_name=title,
                section_or_rule=c.get("section_or_rule"),
                page_number=c.get("page_number"),
                topic=c.get("topic"),
                text=c["text"],
                source_url="",
                version=version_date,
                reviewer_status="Pending Verification"
            )
            db.add(chunk_rec)

        # Update vector store
        vector_store = HybridVectorStore()
        all_chunks = vector_store.chunks + chunks
        vector_store.build_index(all_chunks)

        doc_record.ingestion_status = "Ingested"
        doc_record.total_chunks = chunks_created
        db.commit()

    return {
        "status": "success",
        "document_id": doc_record.id,
        "source_id": doc_record.source_id,
        "title": doc_record.title,
        "chunks_indexed": chunks_created,
        "message": "Document successfully uploaded and indexed into knowledge base."
    }

@router.post("/review")
async def review_document(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN]))
):
    safe_name = get_safe_filename(file.filename)
    temp_path = os.path.join("knowledge_base/processed", f"temp_{safe_name}")
    contents = await file.read()
    with open(temp_path, "wb") as f:
        f.write(contents)

    analysis = DocumentAnalyzer.analyze_pdf_file(temp_path)
    if os.path.exists(temp_path):
        os.remove(temp_path)

    return analysis

@router.post("/compare-byelaws")
async def compare_byelaws(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role([Role.STAFF, Role.ADMIN]))
):
    safe_name = get_safe_filename(file.filename)
    temp_path = os.path.join("knowledge_base/processed", f"temp_{safe_name}")
    contents = await file.read()
    with open(temp_path, "wb") as f:
        f.write(contents)

    import pymupdf
    try:
        doc = pymupdf.open(temp_path)
        full_text = " ".join([page.get_text("text") for page in doc])
    except Exception:
        full_text = contents.decode("utf-8", errors="ignore")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    results = PolicyComparator.compare_bye_laws(full_text)
    return {
        "society_name": current_user.society_id or "Registered Society",
        "analyzed_provisions": len(results),
        "results": results
    }
