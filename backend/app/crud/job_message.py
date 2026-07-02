from sqlalchemy.orm import Session
from app.db_models import JobMessage
from app.models import  JobMessageCreate, JobMessageUpdate
from datetime import datetime, timezone

def create_message(db: Session, message: JobMessageCreate, job_id: int, sender_id: int):
    db_message = JobMessage(
        job_id=job_id,
        sender_id=sender_id,
        content=message.content,
        )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)

    return db_message

def get_message(db: Session, message_id: int):
    return db.query(JobMessage).filter(JobMessage.id == message_id).first()

def get_messages_by_job(db: Session, job_id: int):
    return db.query(JobMessage).filter(JobMessage.job_id == job_id).order_by(JobMessage.created_at).all()

def update_message(db: Session, db_message: JobMessage, data: JobMessageUpdate):
    payload = data.model_dump(exclude_unset=True)

    if "content" in payload:
        db_message.content = payload["content"]
        db_message.edited_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(db_message)
    return db_message

