from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import init_db, save_verification, get_verification_history, get_review_queue

from agents import (
    browser_agent_check_payer_portal,
    voice_agent_extract_from_call,
    validation_agent,
    generate_provider_summary,
)

app = FastAPI(title="PayerFlowAI")
init_db()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PatientRequest(BaseModel):
    patient_name: str
    dob: str
    member_id: str
    payer: str
    cpt_code: str
    provider_npi: str
    scenario: str = "clean"


@app.get("/")
def health_check():
    return {"status": "PayerFlowAI backend running"}


@app.post("/run-verification")
def run_verification(patient: PatientRequest):
    patient_data = patient.dict()

    portal_result = browser_agent_check_payer_portal(patient_data)
    call_result = voice_agent_extract_from_call(patient_data)
    validation_result = validation_agent(portal_result, call_result)
    provider_summary = generate_provider_summary(patient_data, validation_result)

    full_result = {
        "workflow_status": "completed",
        "patient": patient_data,
        "portal_agent_result": portal_result,
        "voice_agent_result": call_result,
        "validation_result": validation_result,
        "provider_summary": provider_summary,
    }

    record_id = save_verification(patient_data, full_result)
    full_result["record_id"] = record_id

    return full_result

@app.get("/history")
def history():
    return get_verification_history()


@app.get("/review-queue")
def review_queue():
    return get_review_queue()