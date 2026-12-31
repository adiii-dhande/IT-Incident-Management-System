import os, random
from datetime import timedelta
from .db import Base, engine, Session, User, Incident, now
from .core import *

def seed():
    Base.metadata.create_all(engine)
    password = os.getenv("DEMO_PASSWORD", "DemoPass123!")
    with Session() as db:
        if db.query(User).first():
            return
        users = {n: User(email=f"{n}@demo.com", password=hash_pw(password),
                         role=n.rstrip("2")) for n in ["admin", "manager", "engineer", "engineer2", "requester"]}
        db.add_all(users.values()); db.flush()
        random.seed(1)
        titles = ["VPN not connecting", "Database timeout", "Laptop not booting",
                  "App login error", "Access request", "Software crash"]
        cats = ["Network", "Database", "Hardware", "Application", "Access", "Software"]
        for n in range(24):
            impact, urgency = random.choice(list(LEVELS)), random.choice(list(LEVELS))
            status = list(FLOW)[n % 6]
            i = Incident(title=f"[DEMO] {titles[n % 6]}", description="Demo incident", category=cats[n % 6],
                         impact=impact, urgency=urgency, priority=priority(impact, urgency), status=status,
                         reporter_id=users["requester"].id,
                         created_at=now() - timedelta(hours=random.randint(0, 60)))
            set_deadlines(i)
            if status != "Open":
                i.assignee_id = users[random.choice(["engineer", "engineer2"])].id
            if status in ("In Progress", "Pending", "Resolved", "Closed"):
                i.responded_at = i.created_at + timedelta(minutes=10)
            if status in ("Resolved", "Closed"):
                i.resolved_at = min(now(), i.created_at + timedelta(hours=random.randint(1, 30)))
                i.root_cause, i.resolution = "Demo root cause", "Demo fix"
            db.add(i); db.flush()
            log(db, i, "seed", "created", "Demo data")
        db.commit()

if __name__ == "__main__":
    seed()
