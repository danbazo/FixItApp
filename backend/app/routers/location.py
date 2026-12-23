from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import (
    ProvinceCreate, ProvincePublic, CityCreate, CityPublic,
    NeighborhoodCreate, NeighborhoodPublic,
)
from app.crud import location as crud
from app.routers.auth import get_current_user, require_admin
from app.db_models import User

router = APIRouter(tags=["Locations"])


def _delete(db: Session, obj, label: str):
    try:
        crud.delete_obj(db, obj)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, f"{label} is in use and cannot be deleted")
    return {"ok": True}


# Provincias
@router.post("/provinces", response_model=ProvincePublic)
def create_province(data: ProvinceCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if crud.get_province_by_name(db, data.name):
        raise HTTPException(409, "Province already exists")
    return crud.create_province(db, data)

@router.get("/provinces", response_model=list[ProvincePublic])
def list_provinces(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return crud.get_provinces(db)

@router.delete("/provinces/{province_id}")
def delete_province(province_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    obj = crud.get_province(db, province_id)
    if not obj:
        raise HTTPException(404, "Province not found")
    if crud.get_cities(db, province_id):
        raise HTTPException(409, "Province has cities and cannot be deleted")
    return _delete(db, obj, "Province")


# Ciudades
@router.post("/cities", response_model=CityPublic)
def create_city(data: CityCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if not crud.get_province(db, data.province_id):
        raise HTTPException(400, "Province not found")
    if crud.get_city_by_name(db, data.name, data.province_id):
        raise HTTPException(409, "City already exists in this province")
    return crud.create_city(db, data)

@router.get("/cities", response_model=list[CityPublic])
def list_cities(province_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return crud.get_cities(db, province_id)

@router.delete("/cities/{city_id}")
def delete_city(city_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    obj = crud.get_city(db, city_id)
    if not obj:
        raise HTTPException(404, "City not found")
    if crud.get_neighborhoods(db, city_id):
        raise HTTPException(409, "City has neighborhoods and cannot be deleted")
    return _delete(db, obj, "City")


# Barrios
@router.post("/neighborhoods", response_model=NeighborhoodPublic)
def create_neighborhood(data: NeighborhoodCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if not crud.get_city(db, data.city_id):
        raise HTTPException(400, "City not found")
    if crud.get_neighborhood_by_name(db, data.name, data.city_id):
        raise HTTPException(409, "Neighborhood already exists in this city")
    return crud.create_neighborhood(db, data)

@router.get("/neighborhoods", response_model=list[NeighborhoodPublic])
def list_neighborhoods(city_id: int | None = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return crud.get_neighborhoods(db, city_id)

@router.delete("/neighborhoods/{neighborhood_id}")
def delete_neighborhood(neighborhood_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    obj = crud.get_neighborhood(db, neighborhood_id)
    if not obj:
        raise HTTPException(404, "Neighborhood not found")
    return _delete(db, obj, "Neighborhood")