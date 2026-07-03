from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db_models import Review, Quote
from app.models import  ReviewCreate,ReviewUpdate
from datetime import datetime, timezone

def create_review(db: Session, review: ReviewCreate, quote_id: int):
    db_review = Review(
        quote_id=quote_id,
        rating=review.rating,
        comment=review.comment
        )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)

    return db_review

def get_review_by_quote(db: Session, quote_id: int):
    return db.query(Review).filter(Review.quote_id == quote_id).first()

def update_review(db: Session, db_review: Review, data: ReviewUpdate):
    payload = data.model_dump(exclude_unset=True)

    if "rating" in payload and payload["rating"] is not None:
        db_review.rating = payload["rating"]
    if "comment" in payload:
        db_review.comment = payload["comment"]

    db.commit()
    db.refresh(db_review)
    return db_review

def get_reviews_by_technician(db: Session, technician_id: int):
    return (
        db.query(Review)
        .join(Quote, Review.quote_id == Quote.id)
        .filter(Quote.technician_id == technician_id)
        .all()
    )

def get_technician_rating(db: Session, technician_id: int):
    avg_rating, count = (
        db.query(func.avg(Review.rating), func.count(Review.id))
        .join(Quote, Review.quote_id == Quote.id)
        .filter(Quote.technician_id == technician_id)
        .first()
    )
    return (round(avg_rating, 2) if avg_rating is not None else 0.0), (count or 0)