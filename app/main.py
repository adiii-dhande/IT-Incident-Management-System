import os, secrets
from datetime import timedelta, timezone, datetime
from typing import Literal
import jwt
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from .db import Base, engine, Session, User, Incident, Event, now
from .core import *

SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
Base.metadata.create_all(engine)
app = FastAPI(title="IT Incident Management System")
oauth = OAuth2PasswordBearer(tokenUrl="auth/login")
Level = Literal["High", "Medium", "Low"]

def get_db():
    with Session() as db:
        yield db

def me(token: str = Depends(oauth), db=Depends(get_db)):
    try:
        user = db.get(User, int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if not user:
        raise HTTPException(401, "Invalid token")
    return user

def need(user, *roles):
    if user.role not in roles:
        raise HTTPException(403, "Not allowed")

def visible(user, query):
    if user.role == "requester":
        return query.filter(Incident.reporter_id == user.id)
    if user.role == "engineer":
        return query.filter(Incident.assignee_id == user.id)
    return query

def find(db, user, iid):
    i = visible(user, db.query(Incident)).filter(Incident.id == iid).first()
    if not i:
        raise HTTPException(404, "Incident not found")
    return i

def out(i):
    d = {c.name: getattr(i, c.name) for c in i.__table__.columns}
    d["number"] = f"INC-{i.id:06d}"
    d["response_sla"] = sla_state(i.created_at, i.response_due, i.responded_at)
    d["resolution_sla"] = sla_state(i.created_at, i.resolution_due, i.resolved_at)
    return d

class Signup(BaseModel):
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    password: str = Field(min_length=8)

class NewIncident(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3)
    category: Literal["Application", "Network", "Hardware", "Software", "Access", "Database"]
    impact: Level
    urgency: Level

class Move(BaseModel):
    status: str
    reason: str = ""
    root_cause: str = ""
    resolution: str = ""

class Note(BaseModel):
    detail: str = Field(min_length=1)

class Assign(BaseModel):
    engineer_id: int

class Override(BaseModel):
    priority: Literal["P1", "P2", "P3", "P4"]
    reason: str = Field(min_length=3)

@app.post("/auth/register", status_code=201)
def register(body: Signup, db=Depends(get_db)):
    if db.query(User).filter_by(email=body.email).first():
        raise HTTPException(409, "Email already registered")
    db.add(User(email=body.email, password=hash_pw(body.password)))
    db.commit()
    return {"message": "registered"}

@app.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    u = db.query(User).filter_by(email=form.username).first()
    if not u or not check_pw(form.password, u.password):
        raise HTTPException(401, "Wrong email or password")
    token = jwt.encode({"sub": str(u.id), "exp": datetime.now(timezone.utc) + timedelta(hours=1)}, SECRET)
    return {"access_token": token, "token_type": "bearer", "role": u.role}

@app.get("/engineers")
def engineers(user=Depends(me), db=Depends(get_db)):
    need(user, "manager", "admin")
    return [{"id": u.id, "email": u.email} for u in db.query(User).filter_by(role="engineer")]

@app.post("/incidents", status_code=201)
def create(body: NewIncident, user=Depends(me), db=Depends(get_db)):
    i = Incident(**body.model_dump(), reporter_id=user.id, created_at=now(),
                 priority=priority(body.impact, body.urgency))
    set_deadlines(i)
    db.add(i); db.flush()
    log(db, i, user.email, "created", f"Priority {i.priority}")
    db.commit()
    return out(i)

@app.get("/incidents")
def incidents(search: str = "", status: str = "", priority: str = "", user=Depends(me), db=Depends(get_db)):
    q = visible(user, db.query(Incident))
    if search:
        number = search.upper().removeprefix("INC-")
        q = q.filter(Incident.id == int(number) if number.isdigit() else Incident.title.ilike(f"%{search}%"))
    if status:
        q = q.filter(Incident.status == status)
    if priority:
        q = q.filter(Incident.priority == priority)
    return [out(i) for i in q.order_by(Incident.id.desc())]

@app.get("/incidents/{iid}")
def detail(iid: int, user=Depends(me), db=Depends(get_db)):
    events = db.query(Event).filter_by(incident_id=find(db, user, iid).id).order_by(Event.id)
    return out(find(db, user, iid)) | {"history": [
        {"at": e.created_at, "actor": e.actor, "kind": e.kind, "detail": e.detail} for e in events]}

@app.post("/incidents/{iid}/assign")
def assign(iid: int, body: Assign, user=Depends(me), db=Depends(get_db)):
    need(user, "manager", "admin")
    i = find(db, user, iid)
    eng = db.get(User, body.engineer_id)
    if not eng or eng.role != "engineer":
        raise HTTPException(422, "Not an engineer")
    if i.status in ("Resolved", "Closed"):
        raise HTTPException(409, "Incident is finished")
    i.assignee_id = eng.id
    if i.status == "Open":
        i.status = "Assigned"
    log(db, i, user.email, "assigned", eng.email)
    db.commit()
    return out(i)

@app.post("/incidents/{iid}/priority")
def override(iid: int, body: Override, user=Depends(me), db=Depends(get_db)):
    need(user, "manager")
    i = find(db, user, iid)
    log(db, i, user.email, "priority", f"{i.priority} -> {body.priority}: {body.reason}")
    i.priority = body.priority
    set_deadlines(i)
    db.commit()
    return out(i)

@app.post("/incidents/{iid}/status")
def move(iid: int, body: Move, user=Depends(me), db=Depends(get_db)):
    need(user, "engineer", "manager", "admin")
    i = find(db, user, iid)
    old, new = i.status, body.status
    if new not in FLOW[old]:
        raise HTTPException(409, f"Cannot move {old} to {new}")
    if old == "Resolved" and new == "In Progress":
        if not body.reason.strip():
            raise HTTPException(422, "Reopen needs a reason")
        i.resolved_at = None
    if new == "Resolved":
        if not body.root_cause.strip() or not body.resolution.strip():
            raise HTTPException(422, "Root cause and resolution are required")
        i.root_cause, i.resolution, i.resolved_at = body.root_cause, body.resolution, now()
    if new == "In Progress":
        i.responded_at = i.responded_at or now()
    if new == "Closed":
        i.closed_at = now()
    i.status = new
    log(db, i, user.email, "status", f"{old} -> {new} {body.reason}".strip())
    db.commit()
    return out(i)

@app.post("/incidents/{iid}/notes", status_code=201)
def note(iid: int, body: Note, user=Depends(me), db=Depends(get_db)):
    need(user, "engineer", "manager", "admin")
    log(db, find(db, user, iid), user.email, "note", body.detail)
    db.commit()
    return {"message": "added"}
