import os
import pandas as pd, plotly.express as px, requests, streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config("IT Service Desk", layout="wide")

def call(method, path, **kw):
    r = requests.request(method, API + path, timeout=10,
                         headers={"Authorization": f"Bearer {st.session_state.get('token', '')}"}, **kw)
    if r.status_code == 401 and "token" in st.session_state:
        st.session_state.clear(); st.rerun()
    if not r.ok:
        st.error(r.json().get("detail", "Request failed")); st.stop()
    return r.json()

if "token" not in st.session_state:
    st.title("IT Service Desk")
    email, password = st.text_input("Email"), st.text_input("Password", type="password")
    if st.button("Log in"):
        d = call("post", "/auth/login", data={"username": email, "password": password})
        st.session_state.update(token=d["access_token"], role=d["role"]); st.rerun()
    st.stop()

role = st.session_state.role
page = st.sidebar.radio("Menu", ["Overview", "Incidents", "Create", "Details", "SLA Monitor"])
if st.sidebar.button("Log out"):
    st.session_state.clear(); st.rerun()
st.title(page)
df = pd.DataFrame(call("get", "/incidents"))
if not df.empty:
    for c in ["created_at", "response_due", "resolution_due"]:
        df[c] = pd.to_datetime(df[c], utc=True, format="ISO8601").dt.tz_convert("Asia/Kolkata").dt.strftime("%d %b %H:%M")
cols = ["number", "title", "priority", "category", "status", "created_at", "response_sla", "resolution_sla"]

if page == "Create":
    with st.form("new"):
        body = {"title": st.text_input("Title"), "description": st.text_area("Description"),
                "category": st.selectbox("Category", ["Application", "Network", "Hardware", "Software", "Access", "Database"]),
                "impact": st.selectbox("Impact", ["High", "Medium", "Low"]),
                "urgency": st.selectbox("Urgency", ["High", "Medium", "Low"])}
        if st.form_submit_button("Create"):
            st.success(call("post", "/incidents", json=body)["number"] + " created")
elif df.empty:
    st.info("No incidents")
elif page == "Overview":
    k = st.columns(5)
    k[0].metric("Total", len(df))
    k[1].metric("Active", int((~df.status.isin(["Resolved", "Closed"])).sum()))
    k[2].metric("P1", int((df.priority == "P1").sum()))
    k[3].metric("SLA breached", int((df.resolution_sla == "Breached").sum()))
    done = df[df.resolved_at.notna()]
    k[4].metric("SLA compliance", f"{(done.resolution_sla == 'Met').mean():.0%}" if len(done) else "n/a")
    for col, field in zip(st.columns(3), ["priority", "status", "category"]):
        col.plotly_chart(px.histogram(df, x=field, title=f"By {field}"), use_container_width=True)
elif page == "Incidents":
    for field in ["priority", "status", "category"]:
        chosen = st.sidebar.multiselect(field.title(), sorted(df[field].unique()))
        if chosen:
            df = df[df[field].isin(chosen)]
    q = st.text_input("Search title or number")
    if q:
        df = df[df.title.str.contains(q, case=False, regex=False) | df.number.str.contains(q.upper(), regex=False)]
    st.dataframe(df[cols], hide_index=True, use_container_width=True)
elif page == "SLA Monitor":
    active = df[~df.status.isin(["Resolved", "Closed"])]
    risk = active[active.resolution_sla.isin(["Warning", "Breached"])]
    st.dataframe(risk[cols + ["resolution_due"]], hide_index=True, use_container_width=True)
else:
    iid = st.selectbox("Incident", df.id, format_func=lambda x: f"INC-{x:06d}")
    d = call("get", f"/incidents/{iid}")
    st.subheader(d["title"])
    st.write(f"{d['priority']} | {d['status']} | Response: {d['response_sla']} | Resolution: {d['resolution_sla']}")
    st.write(d["description"])
    st.dataframe(pd.DataFrame(d["history"]), hide_index=True, use_container_width=True)

    def post(action, body):
        call("post", f"/incidents/{iid}/{action}", json=body); st.rerun()

    if role in ("manager", "admin"):
        eng = {e["email"]: e["id"] for e in call("get", "/engineers")}
        who = st.selectbox("Engineer", eng)
        if st.button("Assign"):
            post("assign", {"engineer_id": eng[who]})
    if role == "manager":
        p, why = st.selectbox("New priority", ["P1", "P2", "P3", "P4"]), st.text_input("Override reason")
        if st.button("Change priority"):
            post("priority", {"priority": p, "reason": why})
    if role != "requester":
        note = st.text_area("Investigation note")
        if st.button("Add note"):
            post("notes", {"detail": note})
        body = {"status": st.selectbox("Move to", ["In Progress", "Pending", "Resolved", "Closed"]),
                "reason": st.text_input("Reason (reopen)"), "root_cause": st.text_input("Root cause"),
                "resolution": st.text_input("Resolution")}
        if st.button("Update status"):
            post("status", body)
