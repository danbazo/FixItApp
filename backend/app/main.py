from fastapi import FastAPI

from app.database import engine, Base

from app import db_models

from app.routers import user, auth, certification, technician, category, address, job, quote,job_message, review, location



app=FastAPI()

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(technician.router)
app.include_router(certification.router)
app.include_router(category.router)
app.include_router(address.router)
app.include_router(job.router)
app.include_router(quote.router)
app.include_router(quote.detail_router)
app.include_router(job_message.router)
app.include_router(review.router)
app.include_router(review.technician_router)
app.include_router(location.router)

@app.get("/health")
def health():
    return {"status": "ok"}
