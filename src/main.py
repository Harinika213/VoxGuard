from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.analyzer.rules import analyze_transcript
from src.risk_engine.risk import calculate_risk

from src.database.db import (
    initialize_database,
    save_call_record,
    get_all_records,
    get_all_audit_events
)


app = FastAPI(
    title="VoxGuard",
    description="AI Voice Agent Safety and Invariant Verification Platform",
    version="1.0.0"
)



class TranscriptRequest(BaseModel):
    call_id: str = Field(
        min_length=1,
        max_length=100,
        pattern=r"^[a-zA-Z0-9_-]+$"
    )

    transcript: str = Field(
        min_length=1,
        max_length=50000
    )



@app.on_event("startup")
def startup_event():
    initialize_database()


@app.get("/")
def home():
    return {
        "project": "VoxGuard",
        "message": "Voice Agent Safety Monitoring System",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "service": "VoxGuard",
        "status": "healthy"
    }


@app.post("/analyze")
def analyze_call(request: TranscriptRequest):

    try:
        findings = analyze_transcript(request.transcript)

        risk = calculate_risk(findings)

        saved = save_call_record(
            request.call_id,
            risk,
            findings
        )

        if not saved:
            return {
                "call_id": request.call_id,
                "status": "DUPLICATE",
                "message": "This call has already been processed."
            }

        return {
            "call_id": request.call_id,
            "status": "PROCESSED",
            "risk": risk,
            "findings": findings,
            "audit_status": "RECORDED",
            "database_status": "SAVED"
        }

    except Exception:
        import logging
        logging.exception(
            "Call processing failed for call_id=%s",
            request.call_id
        )
        raise HTTPException(
            status_code=500,
            detail="Call processing failed."
        )

@app.get("/records")
def view_records():
    return get_all_records()


@app.get("/audit")
def view_audit_events():
    return get_all_audit_events()