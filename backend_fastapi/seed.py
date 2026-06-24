from dotenv import load_dotenv
load_dotenv()

from backend_fastapi.app.db import engine, SessionLocal, Base
from backend_fastapi.app import models, auth


def run_seed():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # Admin
        admin_email = "admin@example.com"
        if not db.query(models.User).filter(models.User.email == admin_email).first():
            admin = models.User(
                name="Admin",
                email=admin_email,
                phone="0000000000",
                password=auth.get_password_hash("adminpass"),
                role=models.RoleEnum.admin,
            )
            db.add(admin)

        # Stylist
        stylist_email = "stylist@example.com"
        if not db.query(models.User).filter(models.User.email == stylist_email).first():
            stylist = models.User(
                name="Stylist One",
                email=stylist_email,
                phone="0000000001",
                password=auth.get_password_hash("stylistpass"),
                role=models.RoleEnum.stylist,
            )
            db.add(stylist)

        # Customer
        customer_email = "customer@example.com"
        if not db.query(models.User).filter(models.User.email == customer_email).first():
            customer = models.User(
                name="Customer",
                email=customer_email,
                phone="0000000002",
                password=auth.get_password_hash("customerpass"),
                role=models.RoleEnum.customer,
            )
            db.add(customer)

        # Services
        sample_services = [
            {"name": "Haircut", "category": "Hair", "description": "Basic haircut", "price": 15.0, "duration": 30},
            {"name": "Facial", "category": "Skin", "description": "Relaxing facial", "price": 30.0, "duration": 45},
            {"name": "Makeup", "category": "Makeup", "description": "Event makeup", "price": 50.0, "duration": 60},
        ]

        for s in sample_services:
            if not db.query(models.Service).filter(models.Service.name == s["name"]).first():
                svc = models.Service(**s)
                db.add(svc)

        db.commit()
        print("Seeding complete: admin, stylist, customer, services created (with default passwords).")
        print("Admin login: admin@example.com / adminpass")
    except Exception as e:
        db.rollback()
        print("Error during seeding:", e)
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
