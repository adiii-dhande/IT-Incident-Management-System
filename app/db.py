import os
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker

URL = os.getenv("DATABASE_URL", "sqlite:///./local.db")
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
Session = sessionmaker(engine, expire_on_commit=False)
Base = declarative_base()
now = lambda: datetime.now(timezone.utc).replace(tzinfo=None)  # all times are UTC

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(120), unique=True, nullable=False)
    password = Column(String(200), nullable=False)
    role = Column(String(20), default="requester")

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(30))
    impact = Column(String(10))
    urgency = Column(String(10))
    priority = Column(String(2), index=True)
    status = Column(String(20), default="Open", index=True)
    reporter_id = Column(ForeignKey("users.id"))
    assignee_id = Column(ForeignKey("users.id"))
    created_at = Column(DateTime, default=now)
    updated_at = Column(DateTime, default=now, onupdate=now)
    response_due = Column(DateTime)
    resolution_due = Column(DateTime)
    responded_at = Column(DateTime)
    resolved_at = Column(DateTime)
    closed_at = Column(DateTime)
    root_cause = Column(Text)
    resolution = Column(Text)

class Event(Base):  # append-only: notes and audit history
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    incident_id = Column(ForeignKey("incidents.id"), index=True)
    actor = Column(String(120))
    kind = Column(String(30))
    detail = Column(Text)
    created_at = Column(DateTime, default=now)
