from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import date


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str = Field(..., min_length=10, max_length=15)
    password: str
    role: Optional[str] = "customer"


class UserUpdate(BaseModel):
    name: Optional[str]
    email: Optional[EmailStr]
    phone: Optional[str] = Field(None, min_length=10, max_length=15)


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str
    role: str

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ServiceCreate(BaseModel):
    name: str
    category: Optional[str] = "Hair"
    description: Optional[str]
    price: float
    duration: int


class ServiceUpdate(BaseModel):
    name: Optional[str]
    category: Optional[str]
    description: Optional[str]
    price: Optional[float]
    duration: Optional[int]


class ServiceOut(ServiceCreate):
    id: int

    class Config:
        orm_mode = True


class AppointmentCreate(BaseModel):
    stylist_id: int
    service_id: int
    date: date
    time: str


class AppointmentStatusUpdate(BaseModel):
    status: str


class AppointmentOut(BaseModel):
    id: int
    customer_id: int
    stylist_id: int
    service_id: int
    date: date
    time: str
    status: str
    payment_status: str

    class Config:
        orm_mode = True


class PaymentCreate(BaseModel):
    appointment_id: int
    method: str
    transaction_id: Optional[str]


class RoleUpdate(BaseModel):
    role: str


class PaymentOut(BaseModel):
    id: int
    appointment_id: int
    customer_id: int
    stylist_id: int
    amount: float
    method: str

    class Config:
        orm_mode = True


class RecommendationItem(BaseModel):
    service_id: int
    score: int
    reason: str
    name: str
    price: float


class RecommendationsOut(BaseModel):
    recommendations: List[RecommendationItem]
    customerPreferences: dict
