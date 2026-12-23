
from typing import Optional,  List

from pydantic import BaseModel, EmailStr, Field, field_validator

from enum import Enum

from datetime import datetime


class JobStatus(str, Enum):
    open = "open"
    quoted="quoted"
    assigned="assigned"
    in_progress = "in_progress"
    finished = "finished"
    cancelled = "cancelled"


class QuoteStatus(str, Enum):
    sent = "sent"
    accepted = "accepted"
    rejected = "rejected"
    completed = "completed"




#Core Models

class AddressBase(BaseModel):
    street:str
    number:int
    zip_code:str
    province_id:int
    city_id:int
    neighborhood_id:int

class AddressCreate(AddressBase):
    pass

class AdressUpdate(BaseModel):
    street:Optional[str]=None
    number:Optional[int]=None
    zip_code:Optional[str]=None
    province_id:Optional[int]=None
    city_id:Optional[int]=None
    neighborhood_id:Optional[int]=None
    


class AddressPublic(AddressBase):
    id:int

    model_config = {"from_attributes": True}


class UserBase(BaseModel):
    
    first_name: str
    last_name:str
    email:EmailStr
    phone:str

class UserCreate(UserBase):
    password:str=Field(min_length=8)

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, v):
        return v.strip().lower()

class UserUpdate(BaseModel):
    first_name: Optional[str]=None
    last_name:Optional[str]=None
    email:Optional[EmailStr]=None
    phone:Optional[str]=None

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, v):
        return v.strip().lower()

class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)

class UserPublic(UserBase):
    id: int
    is_technician: bool
    is_admin:bool
    #created_at: datetime
    addresses: list[AddressPublic]=[]

    model_config = {"from_attributes": True}
    


class ServiceCategoryBase(BaseModel):
    name: str
    description: str
    requires_certification: bool = False


class ServiceCategoryCreate(ServiceCategoryBase):
    pass


class ServiceCategoryUpdate(BaseModel):
    name: Optional[str]=None
    description: Optional[str]=None
    requires_certification: Optional[bool] = None   


class ServiceCategoryPublic(ServiceCategoryBase):
    id: int

    model_config = {"from_attributes": True}


class CertificationBase(BaseModel):
    name: str
    institution: Optional[str] = None
    year: Optional[int] = None
    category_id: int

class CertificationCreate(CertificationBase):
    pass

class CertificationPublic(CertificationBase):
    id: int
    technician_id: int
    is_validated: bool
    file_path: Optional[str] = None
    model_config = {"from_attributes": True}


class TechnicianBase(BaseModel):
    description:str
    
class TechnicianCreate(TechnicianBase):
    work_zones_ids: list[int]
    categories_ids: list[int]

class TechnicianUpdate(BaseModel):
    description:Optional[str]=None
    work_zones_ids: Optional[list[int]]=None
    categories_ids: Optional[list[int]]=None

class TechnicianPublic(TechnicianBase):
    id:int
    user_id: int
    work_zones_ids:list[int]
    categories_ids:list[int]
    rating:float
    rating_count: int
    certifications: list[CertificationPublic] = []
    model_config = {"from_attributes": True}



class JobBase(BaseModel):
    description:str
    category_id:int
    address_id: int
    is_private: bool = False

class JobCreate(JobBase):
    technician_ids: list[int] = []

class JobUpdate(BaseModel):
    description:Optional[str]=None
    category_id:Optional[int]=None
    status: Optional[JobStatus] = None

class JobPublic(JobBase):
    id:int
    user_id:int
    status:JobStatus
    created_at: Optional[datetime] = None
    model_config = {"from_attributes": True}

class JobPublicLimited(BaseModel):
    id: int
    description: str
    category_id: int
    status: JobStatus
    neighborhood_name: str
    model_config = {"from_attributes": True}

class QuoteLineBase(BaseModel):
    description: str
    quantity: float = 1
    unit_price: float

class QuoteLineCreate(QuoteLineBase):
    pass

class QuoteLinePublic(QuoteLineBase):
    id: int
    model_config = {"from_attributes": True}

class QuoteBase(BaseModel):
    description: Optional[str] = None

class QuoteCreate(QuoteBase):
    lines: list[QuoteLineCreate]

class QuoteUpdate(BaseModel):
    description: Optional[str] = None
    lines: Optional[list[QuoteLineCreate]] = None

class QuotePublic(QuoteBase):
    id: int
    job_id: int
    technician_id: int
    status: QuoteStatus
    total: float
    lines: list[QuoteLinePublic] = []
    model_config = {"from_attributes": True}


class ReviewBase(BaseModel):
    rating:int=Field(ge=1, le=5)
    comment:Optional[str]

class ReviewCreate(ReviewBase):
    pass

class ReviewUpdate(BaseModel):
    rating:Optional[int]=Field(default=None, ge=1, le=5)
    comment:Optional[str]

class ReviewPublic(ReviewBase):
    id:int
    quote_id: int

    model_config = {"from_attributes": True}


class JobMessageBase(BaseModel):
    content: str

class JobMessageCreate(JobMessageBase):
    pass

class JobMessageUpdate(BaseModel):
    content: str

class JobMessagePublic(JobMessageBase):
    id: int
    job_id: int
    sender_id: int
    created_at: datetime
    edited_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ProvinceCreate(BaseModel):
    name: str

class ProvincePublic(ProvinceCreate):
    id: int
    model_config = {"from_attributes": True}

class CityCreate(BaseModel):
    name: str
    province_id: int

class CityPublic(CityCreate):
    id: int
    model_config = {"from_attributes": True}

class NeighborhoodCreate(BaseModel):
    name: str
    city_id: int

class NeighborhoodPublic(NeighborhoodCreate):
    id: int
    model_config = {"from_attributes": True}