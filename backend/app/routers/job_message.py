from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import JobMessageCreate, JobMessagePublic, JobMessageUpdate
from app.crud import job as crud_job
from app.crud import technician as crud_tech
from app.crud import job_message as crud_message
from app.routers.auth import get_current_user
from app.db_models import User

router = APIRouter(prefix="/jobs/{job_id}/messages", tags=["Job Messages"])


@router.post("/", response_model=JobMessagePublic)
def create_message(
    job_id: int,
    message: JobMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    job = crud_job.get_job(db, job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    is_owner = job.user_id == current_user.id
    technician = crud_tech.get_tech_user(db, current_user.id)

    if not (is_owner or technician or current_user.is_admin):
        raise HTTPException(403, "Not authorized")

    return crud_message.create_message(db, message, job_id, current_user.id)

@router.get("/", response_model=list[JobMessagePublic])
def list_messages(
    job_id: int,
    db: Session = Depends(get_db),
):
    job = crud_job.get_job(db, job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    return crud_message.get_messages_by_job(db, job_id)

@router.put("/{message_id}", response_model=JobMessagePublic)
def update_message(
    job_id: int,
    message_id: int,
    data: JobMessageUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    message = crud_message.get_message(db, message_id)
    if not message or message.job_id != job_id:
        raise HTTPException(404, "Message not found")

    if message.sender_id != current_user.id:
        raise HTTPException(403, "Only the sender can edit this message")

    return crud_message.update_message(db, message, data)


