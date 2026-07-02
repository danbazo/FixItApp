from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ReviewCreate, ReviewUpdate, ReviewPublic
from app.crud import job as crud_job
from app.crud import quote as crud_quote
from app.crud import review as crud_review
from app.routers.auth import get_current_user
from app.db_models import User

router = APIRouter(prefix="/quotes/{quote_id}/review", tags=["Reviews"])


@router.post("/", response_model=ReviewPublic)
def create_review(
    quote_id: int,
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = crud_quote.get_quote(db, quote_id)
    if not quote:
        raise HTTPException(404, "Quote not found")

    job = crud_job.get_job(db, quote.job_id)
    if job.user_id != current_user.id:
        raise HTTPException(403, "Only the job owner can leave a review")

    if quote.status != "completed":
        raise HTTPException(400, "This quote has not been marked as completed yet")

    if crud_review.get_review_by_quote(db, quote_id):
        raise HTTPException(400, "This quote already has a review")

    return crud_review.create_review(db, review, quote_id)


@router.get("/", response_model=ReviewPublic)
def get_review(
    quote_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = crud_review.get_review_by_quote(db, quote_id)
    if not review:
        raise HTTPException(404, "Review not found")

    return review


@router.put("/", response_model=ReviewPublic)
def update_review(
    quote_id: int,
    data: ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    quote = crud_quote.get_quote(db, quote_id)
    if not quote:
        raise HTTPException(404, "Quote not found")

    job = crud_job.get_job(db, quote.job_id)
    if job.user_id != current_user.id:
        raise HTTPException(403, "Only the job owner can edit this review")

    review = crud_review.get_review_by_quote(db, quote_id)
    if not review:
        raise HTTPException(404, "Review not found")

    return crud_review.update_review(db, review, data)


technician_router = APIRouter(prefix="/technicians/{technician_id}/reviews", tags=["Reviews"])


@technician_router.get("/", response_model=list[ReviewPublic])
def list_technician_reviews(technician_id: int, db: Session = Depends(get_db)):
    return crud_review.get_reviews_by_technician(db, technician_id)