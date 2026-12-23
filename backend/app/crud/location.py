from sqlalchemy.orm import Session
from app.db_models import Province, City, Neighborhood


def get_province(db: Session, province_id: int):
    return db.get(Province, province_id)

def get_province_by_name(db: Session, name: str):
    return db.query(Province).filter(Province.name == name.strip()).first()

def create_province(db: Session, data):
    obj = Province(name=data.name.strip())
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def get_provinces(db: Session):
    return db.query(Province).order_by(Province.name).all()


def get_city(db: Session, city_id: int):
    return db.get(City, city_id)

def get_city_by_name(db: Session, name: str, province_id: int):
    return db.query(City).filter(
        City.name == name.strip(), City.province_id == province_id
    ).first()

def create_city(db: Session, data):
    obj = City(name=data.name.strip(), province_id=data.province_id)
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def get_cities(db: Session, province_id: int | None = None):
    q = db.query(City)
    if province_id is not None:
        q = q.filter(City.province_id == province_id)
    return q.order_by(City.name).all()


def get_neighborhood(db: Session, neighborhood_id: int):
    return db.get(Neighborhood, neighborhood_id)

def get_neighborhood_by_name(db: Session, name: str, city_id: int):
    return db.query(Neighborhood).filter(
        Neighborhood.name == name.strip(), Neighborhood.city_id == city_id
    ).first()

def create_neighborhood(db: Session, data):
    obj = Neighborhood(name=data.name.strip(), city_id=data.city_id)
    db.add(obj); db.commit(); db.refresh(obj)
    return obj

def get_neighborhoods(db: Session, city_id: int | None = None):
    q = db.query(Neighborhood)
    if city_id is not None:
        q = q.filter(Neighborhood.city_id == city_id)
    return q.order_by(Neighborhood.name).all()


def delete_obj(db: Session, obj):
    db.delete(obj)
    db.commit()