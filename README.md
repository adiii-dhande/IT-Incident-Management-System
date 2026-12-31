# IT Incident Management System
Service desk app: FastAPI, PostgreSQL, SQLAlchemy, Streamlit, Docker.

## Features
- JWT login with requester, engineer, manager and admin roles
- Priority (P1-P4) from impact and urgency
- Controlled lifecycle: Open > Assigned > In Progress <> Pending > Resolved > Closed, with reopen
- Response/resolution SLA: P1 15m/4h, P2 30m/8h, P3 4h/24h, P4 8h/48h (24x7, UTC; shown in IST)
- Investigation notes, root cause and audit history
- Dashboard with KPIs, charts, filters and SLA monitor

## Architecture
```mermaid
flowchart LR
  Streamlit --> FastAPI --> PostgreSQL
```

## Run
```powershell
docker compose up --build
```
Dashboard: http://localhost:8501, API docs: http://localhost:8000/docs

Demo logins: `manager@demo.com`, `engineer@demo.com`, `requester@demo.com`, `admin@demo.com`; password `DemoPass123!` (local demo only).

## Test
```powershell
docker compose exec api pytest -q
```

## Limitations
No Alembic migrations, admin user screen, email alerts, attachments or business-hours SLA.
