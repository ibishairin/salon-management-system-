from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models
from ..deps import get_db, get_current_user

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/", summary="Get aggregated reports")
def get_reports(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    total_appointments = db.query(func.count(models.Appointment.id)).scalar() or 0
    completed = db.query(func.count(models.Appointment.id)).filter(models.Appointment.status == "Completed").scalar() or 0
    booked = db.query(func.count(models.Appointment.id)).filter(models.Appointment.status == "Booked").scalar() or 0
    cancelled = db.query(func.count(models.Appointment.id)).filter(models.Appointment.status == "Cancelled").scalar() or 0

    total_revenue = db.query(func.coalesce(func.sum(models.Payment.amount), 0)).scalar() or 0

    return {
        "totalAppointments": total_appointments,
        "completed": completed,
        "booked": booked,
        "cancelled": cancelled,
        "totalRevenue": float(total_revenue),
    }


@router.get("/dashboard", summary="Admin dashboard stats")
def get_dashboard(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin only")

    total_appointments = db.query(func.count(models.Appointment.id)).scalar() or 0
    completed_appointments = db.query(func.count(models.Appointment.id)).filter(models.Appointment.status == "Completed").scalar() or 0
    cancelled_appointments = db.query(func.count(models.Appointment.id)).filter(models.Appointment.status == "Cancelled").scalar() or 0
    total_revenue = db.query(func.coalesce(func.sum(models.Payment.amount), 0)).scalar() or 0
    total_stylists = db.query(func.count(models.User.id)).filter(models.User.role == "stylist").scalar() or 0
    total_services = db.query(func.count(models.Service.id)).scalar() or 0

    return {
        "totalAppointments": total_appointments,
        "completedAppointments": completed_appointments,
        "cancelledAppointments": cancelled_appointments,
        "totalRevenue": float(total_revenue),
        "totalStylists": total_stylists,
        "totalServices": total_services,
    }
