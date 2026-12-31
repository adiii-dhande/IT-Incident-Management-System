import os
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
if os.path.exists("test.db"):
    os.remove("test.db")
from datetime import timedelta
from fastapi.testclient import TestClient
from app.main import app
from app.seed import seed
from app.core import priority, sla_state
from app.db import now

seed()
c = TestClient(app)

def auth(name):
    r = c.post("/auth/login", data={"username": f"{name}@demo.com", "password": "DemoPass123!"})
    return {"Authorization": "Bearer " + r.json()["access_token"]}

def test_priority():
    assert [priority("High", "High"), priority("High", "Medium"), priority("Low", "High"), priority("Low", "Low")] == ["P1", "P2", "P3", "P4"]

def test_sla():
    t = now(); due = t + timedelta(hours=4)
    assert sla_state(t, due, None, t) == "On track"
    assert sla_state(t, due, None, t + timedelta(hours=3, minutes=30)) == "Warning"
    assert sla_state(t, due, None, t + timedelta(hours=5)) == "Breached"
    assert sla_state(t, due, t + timedelta(hours=1)) == "Met"

def test_lifecycle_and_roles():
    req, mgr, eng = auth("requester"), auth("manager"), auth("engineer")
    body = {"title": "Mail down", "description": "No mail", "category": "Application", "impact": "High", "urgency": "High"}
    i = c.post("/incidents", json=body, headers=req).json()
    url = f"/incidents/{i['id']}"
    assert i["priority"] == "P1"
    assert c.get(url, headers=eng).status_code == 404
    assert c.post(url + "/assign", json={"engineer_id": 3}, headers=req).status_code == 403
    assert c.post(url + "/assign", json={"engineer_id": 3}, headers=mgr).status_code == 200
    move = lambda **b: c.post(url + "/status", json=b, headers=eng).status_code
    assert move(status="Closed") == 409
    assert move(status="In Progress") == 200
    assert c.post(url + "/notes", json={"detail": "Checked logs"}, headers=eng).status_code == 201
    assert move(status="Resolved") == 422
    assert move(status="Resolved", root_cause="Disk full", resolution="Cleared") == 200
    assert move(status="In Progress") == 422
    assert move(status="In Progress", reason="Recurred") == 200
    assert move(status="Resolved", root_cause="Disk", resolution="Fixed") == 200
    assert move(status="Closed") == 200
    assert len(c.get(url, headers=req).json()["history"]) >= 8
