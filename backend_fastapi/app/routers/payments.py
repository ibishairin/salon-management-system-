from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import models, schemas
from ..deps import get_db, get_current_user

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/", response_model=schemas.PaymentOut, status_code=status.HTTP_201_CREATED)
def create_payment(payload: schemas.PaymentCreate, db: Session = Depends(get_db), user=Depends(get_current_user)):
    appt = db.query(models.Appointment).filter(models.Appointment.id == payload.appointment_id).first()
    if not appt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    if appt.customer_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to pay for this appointment")
    # Ensure service price lookup
    service = db.query(models.Service).filter(models.Service.id == appt.service_id).first()
    amount = service.price if service else 0
    if amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid service amount")
    payment = models.Payment(appointment_id=appt.id, customer_id=user.id, stylist_id=appt.stylist_id, amount=amount, method=payload.method, transaction_id=payload.transaction_id)
    db.add(payment)
    appt.payment_status = models.PaymentStatusEnum.Paid if hasattr(models, 'PaymentStatusEnum') else "Paid"
    db.commit()
    db.refresh(payment)
    return payment


@router.get("/", response_model=list[schemas.PaymentOut])
def list_payments(db: Session = Depends(get_db), user=Depends(get_current_user)):
    if user.role == "admin":
        payments = db.query(models.Payment).all()
    else:
        payments = db.query(models.Payment).filter(models.Payment.customer_id == user.id).all()
    return payments
