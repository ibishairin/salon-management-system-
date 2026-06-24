from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Enum, Date
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .db import Base
import enum


class RoleEnum(str, enum.Enum):
    admin = "admin"
    stylist = "stylist"
    customer = "customer"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), default=RoleEnum.customer)
    # availability stored as JSON-ish string for simplicity
    availability = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False, default="Hair")
    description = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    duration = Column(Integer, nullable=False)  # minutes
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AppointmentStatusEnum(str, enum.Enum):
    Booked = "Booked"
    Completed = "Completed"
    Cancelled = "Cancelled"


class PaymentStatusEnum(str, enum.Enum):
    Unpaid = "Unpaid"
    Paid = "Paid"


class Appointment(Base):
    __tablename__ = "appointments"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stylist_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=False)
    date = Column(Date, nullable=False)
    time = Column(String, nullable=False)
    status = Column(Enum(AppointmentStatusEnum), default=AppointmentStatusEnum.Booked)
    payment_status = Column(Enum(PaymentStatusEnum), default=PaymentStatusEnum.Unpaid)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("User", foreign_keys=[customer_id])
    stylist = relationship("User", foreign_keys=[stylist_id])
    service = relationship("Service")


class Payment(Base):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stylist_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    method = Column(String, nullable=False)
    transaction_id = Column(String, nullable=True)
    status = Column(String, nullable=False, default="Success")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    appointment = relationship("Appointment")
