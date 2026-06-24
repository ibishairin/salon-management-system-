from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..deps import get_db, get_current_user
from datetime import date, datetime

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.post("/", response_model=schemas.AppointmentOut, status_code=status.HTTP_201_CREATED)
def create_appointment(payload: schemas.AppointmentCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    # Only customers should create appointments
    if user.role != "customer":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only customers can create appointments")

    stylist = db.query(models.User).filter(models.User.id == payload.stylist_id, models.User.role == models.RoleEnum.stylist).first()
    if not stylist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stylist not found")

    service = db.query(models.Service).filter(models.Service.id == payload.service_id).first()
    if not service:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Service not found")

    # Prevent booking in the past
    if payload.date < date.today():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot book for a past date")

    appt = models.Appointment(customer_id=user.id, stylist_id=payload.stylist_id, service_id=payload.service_id, date=payload.date, time=payload.time)
    db.add(appt)
    db.commit()
    db.refresh(appt)
    return appt


@router.get("/", response_model=List[schemas.AppointmentOut])
def list_appointments(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role == "admin":
        appts = db.query(models.Appointment).order_by(models.Appointment.date.desc()).all()
    elif user.role == "stylist":
        appts = db.query(models.Appointment).filter(models.Appointment.stylist_id == user.id).all()
    else:
        appts = db.query(models.Appointment).filter(models.Appointment.customer_id == user.id).all()
    return appts


@router.get("/{appointment_id}", response_model=schemas.AppointmentOut)
def get_appointment(appointment_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    appt = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    # Authorization: allow admins, the customer who booked, and the stylist
    if user.role != "admin" and appt.customer_id != user.id and appt.stylist_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this appointment")
    return appt


@router.put("/{appointment_id}/status")
def update_status(appointment_id: int, payload: schemas.AppointmentStatusUpdate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    appt = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    if payload.status not in ("Booked", "Completed", "Cancelled"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid status")
    appt.status = payload.status
    db.commit()
    db.refresh(appt)
    return {"message": "Status updated", "appointment": appt}


@router.delete("/{appointment_id}")
def delete_appointment(appointment_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin only")
    appt = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    db.delete(appt)
    db.commit()
    return {"message": "Appointment deleted"}
