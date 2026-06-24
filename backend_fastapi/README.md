# Salon Management FastAPI Backend

This is a minimal FastAPI migration scaffold for the existing Express+Mongoose backend. It provides models, auth, and core routers for services, appointments, payments, and users.

Quick start (Postgres):

1. Create a Python virtual environment and activate it.

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```powershell
pip install -r backend_fastapi/requirements.txt
```

3. Create a `.env` file from `.env.example` and set your Postgres `DATABASE_URL` and `SECRET_KEY`.

4. Run the app:

```powershell
uvicorn backend_fastapi.app.main:app --reload --port 8000
```

5. Seed example data (creates admin, stylist, customer, and sample services):

```powershell
python -m backend_fastapi.seed
```

Notes:
- By default the project reads `DATABASE_URL` from environment; if not provided it falls back to `sqlite:///./salon.db`.
- Use the `DATABASE_URL` form `postgresql+psycopg2://user:password@host:5432/dbname`.
- `SECRET_KEY` must be set to a strong secret in production.
- This scaffold provides core routes; further parity, validation, and seeding are recommended.
