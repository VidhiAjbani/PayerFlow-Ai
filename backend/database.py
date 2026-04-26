from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import json

DATABASE_URL = "sqlite:///./payerflow.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

Base = declarative_base()


class VerificationRecord(Base):
    __tablename__ = "verification_records"

    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String, nullable=False)
    payer = Column(String, nullable=False)
    member_id = Column(String, nullable=False)
    cpt_code = Column(String, nullable=False)
    scenario = Column(String, nullable=False)
    status = Column(String, nullable=False)
    confidence_score = Column(String, nullable=True)
    needs_human_review = Column(String, nullable=False)
    review_reason = Column(String, nullable=True)
    result_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)


def save_verification(patient_data, full_result):
    db = SessionLocal()

    validation = full_result["validation_result"]

    record = VerificationRecord(
        patient_name=patient_data["patient_name"],
        payer=patient_data["payer"],
        member_id=patient_data["member_id"],
        cpt_code=patient_data["cpt_code"],
        scenario=patient_data.get("scenario", "clean"),
        status="needs_review" if validation["needs_human_review"] else "completed",
        confidence_score=str(validation["confidence_score"]),
        needs_human_review=str(validation["needs_human_review"]),
        review_reason=validation["review_reason"],
        result_json=json.dumps(full_result),
    )

    db.add(record)
    db.commit()
    db.refresh(record)
    db.close()

    return record.id


def get_verification_history():
    db = SessionLocal()
    records = db.query(VerificationRecord).order_by(
        VerificationRecord.created_at.desc()
    ).all()
    db.close()

    return [
        {
            "id": r.id,
            "patient_name": r.patient_name,
            "payer": r.payer,
            "member_id": r.member_id,
            "cpt_code": r.cpt_code,
            "scenario": r.scenario,
            "status": r.status,
            "confidence_score": r.confidence_score,
            "needs_human_review": r.needs_human_review,
            "review_reason": r.review_reason,
            "created_at": str(r.created_at),
        }
        for r in records
    ]


def get_review_queue():
    db = SessionLocal()
    records = db.query(VerificationRecord).filter(
        VerificationRecord.status == "needs_review"
    ).order_by(VerificationRecord.created_at.desc()).all()
    db.close()

    return [
        {
            "id": r.id,
            "patient_name": r.patient_name,
            "payer": r.payer,
            "member_id": r.member_id,
            "cpt_code": r.cpt_code,
            "scenario": r.scenario,
            "confidence_score": r.confidence_score,
            "review_reason": r.review_reason,
            "created_at": str(r.created_at),
        }
        for r in records
    ]