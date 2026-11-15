"""
Setup script to download authoritative Karnataka Co-operative legal documents
and initialize directories.
"""
import os
import urllib.request
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

DIRS = [
    "backend/app/api",
    "backend/app/auth",
    "backend/app/database",
    "backend/app/models",
    "backend/app/schemas",
    "backend/app/services",
    "backend/app/rag",
    "backend/app/utils",
    "backend/scripts",
    "knowledge_base/documents",
    "knowledge_base/processed",
    "knowledge_base/chunks",
    "knowledge_base/embeddings",
    "tests/backend",
    "tests/frontend",
    "tests/e2e",
    "tests/rag",
    "docs",
]

SOURCES = [
    {
        "filename": "Karnataka_Cooperative_Societies_Act_1959.pdf",
        "url": "https://mysocietyclub.com/assets/bye-laws/THE-KARNATAKA-CO-OPERATIVE-SOCIETIES-ACT-1959.pdf",
        "title": "Karnataka Co-operative Societies Act, 1959",
    },
    {
        "filename": "Karnataka_Cooperative_Societies_Rules_2013.pdf",
        "url": "https://www.karnatakadht.org/english/pdf/KCS-RULES-2013.pdf",
        "title": "Karnataka Co-operative Societies Rules, 2013 Amendment",
    },
    {
        "filename": "Karnataka_Souharda_Sahakari_Act_1997.pdf",
        "url": "https://souharda.coop/download/Act%20English.pdf",
        "title": "Karnataka Souharda Sahakari Act, 1997",
    },
]

def init_directories():
    for d in DIRS:
        os.makedirs(d, exist_ok=True)
    logging.info("Directories initialized.")

def download_documents():
    dest_dir = "knowledge_base/documents"
    for item in SOURCES:
        target_path = os.path.join(dest_dir, item["filename"])
        if os.path.exists(target_path) and os.path.getsize(target_path) > 1000:
            logging.info(f"File already exists: {target_path} ({os.path.getsize(target_path)} bytes)")
            continue
        logging.info(f"Downloading {item['title']} from {item['url']}...")
        try:
            req = urllib.request.Request(item["url"], headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read()
                with open(target_path, "wb") as f:
                    f.write(data)
                logging.info(f"Successfully saved {target_path} ({len(data)} bytes)")
        except Exception as e:
            logging.error(f"Failed to download {item['filename']}: {e}")

if __name__ == "__main__":
    init_directories()
    download_documents()
