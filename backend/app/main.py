import os
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.database.session import engine, Base
from backend.app.models.models import *  # Import all models for table creation
from backend.app.api import (
    health, auth, members, applications, documents,
    rag, chat, compliance, meetings, complaints, reports, admin, crop_loans
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title="Karnataka Co-operative Policy Intelligence & Governance Compliance API",
    description="AI/RAG-driven policy intelligence and compliance system for Karnataka Cooperative Societies",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS setup
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all during development and browser testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
Base.metadata.create_all(bind=engine)
logger.info("Database tables initialized.")

# Mount routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(members.router)
app.include_router(applications.router)
app.include_router(documents.router)
app.include_router(rag.router)
app.include_router(chat.router)
app.include_router(compliance.router)
app.include_router(meetings.router)
app.include_router(complaints.router)
app.include_router(reports.router)
app.include_router(admin.router)
app.include_router(crop_loans.router)

@app.get("/")
def root():
    return {
        "message": "AI-Powered Policy Intelligence and Governance Compliance System for Karnataka Cooperative Societies",
        "status": "operational",
        "docs": "/docs",
        "health": "/health"
    }
