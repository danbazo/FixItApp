from xml.dom import NotFoundErr
from sqlalchemy.orm import Session
from app.db_models import User,Technician,TechnicianCategory,TechnicianWorkZone, ServiceCategory, Neighborhood
from app.models import TechnicianCreate,TechnicianUpdate
from app.crud import review as crud_review

def create_tech(db: Session, technician: TechnicianCreate, user_id: int):

    db_user = db.get(User, user_id)

    if not db_user:
        raise NotFoundErr("User not found")


    if db_user.is_technician:
        raise ValueError("User already has technician profile")
    
    category_ids = set(technician.categories_ids)
    zone_ids = set(technician.work_zones_ids)

    if category_ids:
        found = db.query(ServiceCategory).filter(ServiceCategory.id.in_(category_ids)).count()
        if found != len(category_ids):
            raise ValueError("Category not found")
    if zone_ids:
        found = db.query(Neighborhood).filter(Neighborhood.id.in_(zone_ids)).count()
        if found != len(zone_ids):
            raise ValueError("Neighborhood not found")

    db_tech = Technician(user_id=db_user.id, description=technician.description)
    db.add(db_tech)
    db.flush()  # asigna db_tech.id sin cerrar la transacción

    for category_id in category_ids:
        db.add(TechnicianCategory(technician_id=db_tech.id, category_id=category_id))
    for neighborhood_id in zone_ids:
        db.add(TechnicianWorkZone(technician_id=db_tech.id, neighborhood_id=neighborhood_id))

    db_user.is_technician = True
    db.commit()
    db.refresh(db_tech)
    return db_tech

def get_tech(db: Session, tech_id: int):
    return db.query(Technician).filter(Technician.id == tech_id).first()

def get_tech_user(db: Session, user_id:int):
    return db.query(Technician).filter(Technician.user_id == user_id).first()

def get_techs(db: Session):
    return db.query(Technician).all()

def update_tech(db: Session, db_tech: Technician, data: TechnicianUpdate):
    payload = data.model_dump(exclude_unset=True)

    
    if "description" in payload:
        db_tech.description = payload["description"]

    
    if "categories_ids" in payload:
        db.query(TechnicianCategory).filter(
            TechnicianCategory.technician_id == db_tech.id
        ).delete()

        for category_id in payload["categories_ids"]:
            db.add(
                TechnicianCategory(
                    technician_id=db_tech.id,
                    category_id=category_id
                )
            )

    
    if "work_zones_ids" in payload:
        db.query(TechnicianWorkZone).filter(
            TechnicianWorkZone.technician_id == db_tech.id
        ).delete()

        for neighborhood_id in payload["work_zones_ids"]:
            db.add(
                TechnicianWorkZone(
                    technician_id=db_tech.id,
                    neighborhood_id=neighborhood_id
                )
            )

    db.commit()
    db.refresh(db_tech)
    return db_tech


def delete_tech(db: Session, tech_id: int):

    db_tech=db.get(Technician, tech_id)
    if not db_tech:
        raise NotFoundErr("Technician not found")
    db_user=db.get(User,db_tech.user_id)

    db_user.is_technician=False

    db.delete(db_tech)
    db.commit()

def delete_tech_user(db: Session, user_id: int):
    db_user=db.get(User,user_id)

    if not db_user.is_technician:
        raise NotFoundErr("User is not technician")

    db_tech=db.query(Technician).filter(Technician.user_id == user_id).first()
    
    if not db_tech:
        raise NotFoundErr("Technician not found")
        
    db_user.is_technician=False

    db.delete(db_tech)
    db.commit()


def get_matching_technicians(db: Session, category_id: int, neighborhood_id: int):
    return db.query(Technician).join(TechnicianCategory).join(TechnicianWorkZone).filter(
        TechnicianCategory.category_id == category_id,
        TechnicianWorkZone.neighborhood_id == neighborhood_id
    ).distinct().all()

def to_public_dict(db: Session, technician: Technician) -> dict:
    rating, rating_count = crud_review.get_technician_rating(db, technician.id)
    return {
        "id": technician.id,
        "user_id": technician.user_id,
        "description": technician.description,
        "rating": rating,
        "rating_count": rating_count,
        "work_zones_ids": [wz.neighborhood_id for wz in technician.work_zones],
        "categories_ids": [tc.category_id for tc in technician.categories],
        "certifications": technician.certifications,
    }