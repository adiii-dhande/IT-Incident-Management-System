import base64, hashlib, hmac, os
from datetime import timedelta
from .db import Event, now

LEVELS = {"High": 3, "Medium": 2, "Low": 1}
SLA = {"P1": (15, 240), "P2": (30, 480), "P3": (240, 1440), "P4": (480, 2880)}  # minutes
FLOW = {"Open": [], "Assigned": ["In Progress"], "In Progress": ["Pending", "Resolved"],
        "Pending": ["In Progress"], "Resolved": ["Closed", "In Progress"], "Closed": []}

def priority(impact, urgency):
    return {6: "P1", 5: "P2", 4: "P3"}.get(LEVELS[impact] + LEVELS[urgency], "P4")

def set_deadlines(i):
    response, resolution = SLA[i.priority]
    i.response_due = i.created_at + timedelta(minutes=response)
    i.resolution_due = i.created_at + timedelta(minutes=resolution)

def sla_state(created, due, done, at=None):
    end = done or at or now()
    if end > due:
        return "Breached"
    if done:
        return "Met"
    return "Warning" if due - end < (due - created) * 0.25 else "On track"

def log(db, incident, actor, kind, detail):
    db.add(Event(incident_id=incident.id, actor=actor, kind=kind, detail=detail))

def hash_pw(password, salt=None):
    salt = salt or os.urandom(16)
    key = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return base64.b64encode(salt + key).decode()

def check_pw(password, stored):
    return hmac.compare_digest(hash_pw(password, base64.b64decode(stored)[:16]), stored)
