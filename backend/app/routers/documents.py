import json
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Document, InterviewSession
from app.schemas import AnalysisResult, AnalyzeResponse, UploadDocumentsResponse
from app.services.analyzer_service import analyze_documents
from app.services.pdf_parser import extract_text_from_pdf
from app.services.rag_service import index_session_documents

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=UploadDocumentsResponse)
async def upload_documents(
    resume_file: UploadFile = File(...),
    jd_text: str | None = Form(default=None),
    jd_file: UploadFile | None = File(default=None),
    db: Session = Depends(get_db),
):
    if not resume_file.filename or not resume_file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Resume must be a PDF file.")

    resume_bytes = await resume_file.read()
    resume_text = extract_text_from_pdf(resume_bytes)
    if not resume_text:
        raise HTTPException(status_code=400, detail="Could not extract text from the resume PDF.")

    resolved_jd_text = (jd_text or "").strip()
    jd_filename = None
    if not resolved_jd_text and jd_file is not None:
        jd_bytes = await jd_file.read()
        jd_filename = jd_file.filename
        if jd_file.filename and jd_file.filename.lower().endswith(".pdf"):
            resolved_jd_text = extract_text_from_pdf(jd_bytes)
        else:
            resolved_jd_text = jd_bytes.decode("utf-8", errors="ignore").strip()

    if not resolved_jd_text:
        raise HTTPException(status_code=400, detail="Please provide a Job Description (text or file).")

    session_id = str(uuid4())
    session_upload_dir = Path(settings.upload_dir) / session_id
    session_upload_dir.mkdir(parents=True, exist_ok=True)
    (session_upload_dir / resume_file.filename).write_bytes(resume_bytes)

    try:
        chunks_indexed = index_session_documents(session_id, resume_text, resolved_jd_text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to index documents: {exc}") from exc

    db_session = InterviewSession(id=session_id, status="uploaded")
    db.add(db_session)
    db.add(
        Document(
            session_id=session_id,
            doc_type="resume",
            filename=resume_file.filename,
            raw_text=resume_text,
        )
    )
    db.add(
        Document(
            session_id=session_id,
            doc_type="jd",
            filename=jd_filename,
            raw_text=resolved_jd_text,
        )
    )
    db.commit()

    return UploadDocumentsResponse(
        session_id=session_id,
        status="uploaded",
        resume_chars=len(resume_text),
        jd_chars=len(resolved_jd_text),
        chunks_indexed=chunks_indexed,
    )


@router.post("/{session_id}/analyze", response_model=AnalyzeResponse)
def analyze_session_documents(session_id: str, db: Session = Depends(get_db)):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    if session.analysis_json:
        cached = AnalysisResult.model_validate_json(session.analysis_json)
        return AnalyzeResponse(session_id=session_id, status=session.status, analysis=cached)

    resume_doc = next((d for d in session.documents if d.doc_type == "resume"), None)
    jd_doc = next((d for d in session.documents if d.doc_type == "jd"), None)
    if not resume_doc or not jd_doc:
        raise HTTPException(status_code=400, detail="Session is missing resume or JD document.")

    try:
        analysis = analyze_documents(resume_doc.raw_text, jd_doc.raw_text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"AI analysis failed: {exc}") from exc

    session.job_title = analysis.job_title
    session.analysis_json = analysis.model_dump_json()
    session.status = "analyzed"
    db.commit()

    return AnalyzeResponse(session_id=session_id, status=session.status, analysis=analysis)
