from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, schemas
from ..deps import get_db, get_current_user

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/", response_model=schemas.RecommendationsOut)
def get_recommendations(db: Session = Depends(get_db), user=Depends(get_current_user)):
    customer_id = user.id

    # Customer's completed appointments with services
    customer_appts = (
        db.query(models.Appointment)
        .filter(models.Appointment.customer_id == customer_id, models.Appointment.status == "Completed")
        .join(models.Service, models.Appointment.service_id == models.Service.id)
        .all()
    )

    all_services = db.query(models.Service).all()

    booked_service_ids = [a.service_id for a in customer_appts if a.service_id]
    booked_services = [db.query(models.Service).filter(models.Service.id == sid).first() for sid in booked_service_ids]

    avg_price = 0
    if booked_services:
        total_price = sum((s.price or 0) for s in booked_services if s)
        avg_price = total_price / len(booked_services)

    price_range_min = avg_price * 0.7 if avg_price else 0
    price_range_max = avg_price * 1.3 if avg_price else float('inf')

    # Popular services by completed appointments within price range
    completed_appts = (
        db.query(models.Appointment)
        .filter(models.Appointment.status == "Completed")
        .join(models.Service, models.Appointment.service_id == models.Service.id)
        .all()
    )

    service_frequency = {}
    for apt in completed_appts:
        svc = db.query(models.Service).filter(models.Service.id == apt.service_id).first()
        if not svc:
            continue
        service_price = svc.price or 0
        if avg_price == 0 or (service_price >= price_range_min and service_price <= price_range_max):
            service_frequency[svc.id] = service_frequency.get(svc.id, 0) + 1

    popular_services = [sid for sid, _ in sorted(service_frequency.items(), key=lambda x: x[1], reverse=True)][:5]

    recommendations = []
    for service in all_services:
        score = 0
        sid = service.id
        if sid in booked_service_ids:
            score += 50
        if sid in popular_services:
            score += 30
        if avg_price > 0:
            price_diff = abs((service.price or 0) - avg_price)
            if price_diff <= avg_price * 0.3:
                score += 20
        if not booked_services and sid in popular_services:
            score += 40

        def reason():
            if len(booked_services) == 0:
                return "Popular choice among customers" if sid in popular_services else "Recommended for you"
            if sid in booked_service_ids and sid in popular_services:
                return "You've enjoyed this before and it's popular!"
            if sid in booked_service_ids:
                return "Based on your previous bookings"
            if sid in popular_services:
                return "Popular in your price range"
            if avg_price > 0 and abs((service.price or 0) - avg_price) <= avg_price * 0.3:
                return "Matches your budget"
            return "Recommended for you"

        if score > 0:
            recommendations.append({
                "service_id": sid,
                "score": score,
                "reason": reason(),
                "name": service.name,
                "price": service.price,
            })

    recommendations = sorted(recommendations, key=lambda r: r["score"], reverse=True)[:5]

    return {
        "recommendations": recommendations,
        "customerPreferences": {"avgBudget": avg_price, "bookedServicesCount": len(booked_services)},
    }
