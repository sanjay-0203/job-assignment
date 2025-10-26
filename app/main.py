from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from prometheus_client import Counter, generate_latest
import uvicorn
from typing import List
from .database import get_db
from .models import *
from .services import PDFService, ExtractorService, QAService, AuditService
from .config import settings

app = FastAPI(
    title="Contract Intelligence API",
    description="API for contract analysis, extraction, and risk assessment",
    version="1.0.0"
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Metrics
INGEST_COUNTER = Counter('contract_ingest_total', 'Total number of ingested documents')
EXTRACT_COUNTER = Counter('contract_extract_total', 'Total number of extractions')
QUERY_COUNTER = Counter('contract_query_total', 'Total number of queries')
AUDIT_COUNTER = Counter('contract_audit_total', 'Total number of audits')

@app.post("/ingest", response_model=List[str])
async def ingest_documents(files: List[UploadFile] = File(...)):
    """
    Upload 1..n PDFs and return document IDs
    """
    try:
        pdf_service = PDFService()
        document_ids = []
        
        for file in files:
            if not file.filename.endswith('.pdf'):
                raise HTTPException(status_code=400, detail="Only PDF files are accepted")
            
            doc_id = await pdf_service.process_document(file)
            document_ids.append(doc_id)
        
        INGEST_COUNTER.inc(len(files))
        return document_ids
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/extract/{document_id}", response_model=ContractFields)
async def extract_fields(document_id: str):
    """
    Extract structured fields from a document
    """
    try:
        extractor = ExtractorService()
        fields = await extractor.extract_fields(document_id)
        EXTRACT_COUNTER.inc()
        return fields
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask")
async def ask_question(query: Query):
    """
    Answer questions about contracts using RAG
    """
    try:
        qa_service = QAService()
        answer = await qa_service.answer_question(query.question, query.document_ids)
        QUERY_COUNTER.inc()
        return answer
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ask/stream")
async def stream_answer(query: Query):
    """
    Stream answers about contracts using SSE
    """
    try:
        qa_service = QAService()
        return StreamingResponse(
            qa_service.stream_answer(query.question, query.document_ids),
            media_type="text/event-stream"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/audit/{document_id}")
async def audit_contract(document_id: str):
    """
    Perform risk analysis on contract clauses
    """
    try:
        audit_service = AuditService()
        findings = await audit_service.audit_document(document_id)
        AUDIT_COUNTER.inc()
        return findings
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/webhook/events")
async def register_webhook(webhook: WebhookRegistration):
    """
    Register webhook for async notifications
    """
    try:
        # Add webhook registration logic here
        return {"status": "registered"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/healthz")
async def health_check():
    """
    Health check endpoint
    """
    db = await get_db()
    try:
        await db.execute("SELECT 1")
        return {"status": "healthy"}
    except Exception:
        raise HTTPException(status_code=503, detail="Service unavailable")

@app.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint
    """
    return Response(generate_latest(), media_type="text/plain")

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)