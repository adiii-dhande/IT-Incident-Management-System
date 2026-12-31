# 🛠️ IT Incident Management System

\<p align="center">
&#x20; \<img src="[https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=24&pause=1000&color=2F81F7&center=true&vCenter=true&width=650&lines=IT+Service+Desk+Management;Incident+Tracking+%26+Resolution;SLA+Monitoring+%26+Root+Cause+Analysis](https://readme-typing-svg.demolab.com?font=Fira+Code\&weight=600\&size=24\&pause=1000\&color=2F81F7\&center=true\&vCenter=true\&width=650\&lines=IT+Service+Desk+Management;Incident+Tracking+%26+Resolution;SLA+Monitoring+%26+Root+Cause+Analysis)" alt="Typing SVG" />
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11+-blue?logo=python\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit\&logoColor=white)" />
&#x20; \<img src="[https://img.shields.io/badge/SQL-Database%20Queries-orange?logo=databricks&logoColor=white](https://img.shields.io/badge/SQL-Database%20Queries-orange?logo=databricks\&logoColor=white)" />
\</p>

\<p align="center">
&#x20; \<b>A Python-based IT Service Desk platform for managing incidents, tracking technical issues, monitoring SLAs, and improving operational visibility.\</b>
\</p>

---

## 📌 Overview

The **IT Incident Management System** is designed to simulate a real-world IT Service Desk environment where technical incidents are registered, prioritized, assigned, investigated, and resolved.

The system provides a centralized platform for support teams to manage incident lifecycles, document troubleshooting activities, monitor service-level agreements, and analyze operational performance.

### 🎯 Project Objectives

- Centralize technical incident tracking.
- Improve incident prioritization and resolution workflows.
- Monitor SLA deadlines and identify breaches.
- Maintain troubleshooting and resolution history.
- Provide operational insights through interactive dashboards.

---

## ⚡ Key Features

| Feature                | Description                                            |
| ---------------------- | ------------------------------------------------------ |
| 🎫 Incident Management | Create, update, assign, and track incidents            |
| 🚨 Priority Management | Classify incidents into P1, P2, P3, and P4             |
| 🔄 Status Tracking     | Monitor incidents throughout their lifecycle           |
| ⏱️ SLA Monitoring      | Track response and resolution deadlines                |
| 🔍 Root Cause Analysis | Document investigation findings and corrective actions |
| 📊 Analytics Dashboard | Monitor incident trends and operational KPIs           |
| 📝 Incident History    | Maintain records of status changes and resolutions     |

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Support Agent] --> B[Streamlit Dashboard]
    B --> C[FastAPI REST API]
    C --> D[Business Logic]
    D --> E[Incident Management]
    D --> F[SLA Monitoring]
    D --> G[Assignment and Status Tracking]
    E --> H[(PostgreSQL)]
    F --> H
    G --> H
    H --> I[Incident Analytics]
    I --> B
```

---

## 🔄 Incident Lifecycle

```mermaid
flowchart LR
    A[Open] --> B[Assigned]
    B --> C[In Progress]
    C --> D[Pending]
    D --> C
    C --> E[Resolved]
    E --> F[Closed]
```

---

## 🚨 Incident Priority Classification

| Priority | Severity | Example                                        |
| -------- | -------- | ---------------------------------------------- |
| 🔴 P1    | Critical | Production system outage                       |
| 🟠 P2    | High     | Multiple users unable to access an application |
| 🟡 P3    | Medium   | Individual application functionality failure   |
| 🟢 P4    | Low      | Minor issue or general service request         |

---

## ⏱️ SLA Monitoring

The system is designed to monitor incident response and resolution targets based on priority.

| Priority | Response Target | Resolution Target |
| -------- | --------------: | ----------------: |
| P1       |      15 minutes |           4 hours |
| P2       |      30 minutes |           8 hours |
| P3       |         4 hours |          24 hours |
| P4       |         8 hours |          48 hours |

*These are illustrative project configuration values, not universal ITIL SLA standards.*

---

## 🧰 Technology Stack

\<p align="center">
&#x20; \<img src="[https://skillicons.dev/icons?i=python,fastapi,postgres,git,github,docker](https://skillicons.dev/icons?i=python,fastapi,postgres,git,github,docker)" />
\</p>

| Technology   | Purpose                     |
| ------------ | --------------------------- |
| Python       | Application logic           |
| FastAPI      | REST API development        |
| PostgreSQL   | Relational database         |
| SQL          | Data querying and reporting |
| Streamlit    | Interactive dashboard       |
| Git & GitHub | Version control             |
| Docker       | Containerization (planned)  |

---

## 📂 Project Structure

```text
IT-Incident-Management-System/
│
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models/
│   ├── routes/
│   └── services/
│
├── dashboard/
│   └── streamlit_app.py
│
├── database/
│   └── schema.sql
│
├── tests/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 📸 Application Preview

> Screenshots will be added after implementing the application interface.

| Incident Dashboard               | Incident Management                      |
| -------------------------------- | ---------------------------------------- |
| Dashboard screenshot coming soon | Ticket management screenshot coming soon |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL
- Git

### Clone Repository

```bash
git clone https://github.com/adiii-dhande/IT-Incident-Management-System.git

cd IT-Incident-Management-System
```

### Create Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**

```bash
venv\Scripts\activate
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file using `.env.example` and configure your PostgreSQL connection.

### Run Application

The exact commands will be added after the API and dashboard entry points are implemented.

---

## 📈 Project Roadmap

- [ ] PostgreSQL database design
- [ ] Incident CRUD operations
- [ ] FastAPI REST endpoints
- [ ] Priority classification
- [ ] Incident assignment and status tracking
- [ ] SLA monitoring and breach detection
- [ ] Root cause and resolution documentation
- [ ] Streamlit analytics dashboard
- [ ] Unit and API testing
- [ ] Docker deployment

---

## 🎓 Learning Outcomes

- IT Service Desk and Incident Management concepts
- Incident lifecycle and prioritization
- SLA monitoring and reporting
- REST API development
- SQL and relational database design
- Technical troubleshooting and root cause analysis
- Operational analytics

---

## 👨‍💻 Author

**Aditya Dhande**

\<p align="left">   \<a href="[https://github.com/adiii-dhande](https://github.com/adiii-dhande)">     \<img src="[https://img.shields.io/badge/GitHub-Aditya%20Dhande-181717?style=for-the-badge&logo=github](https://img.shields.io/badge/GitHub-Aditya%20Dhande-181717?style=for-the-badge\&logo=github)" />   \</a>   \<a href="[https://www.linkedin.com/in/aditya-dhande-17a851255/](https://www.linkedin.com/in/aditya-dhande-17a851255/)">     \<img src="[https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge\&logo=linkedin)" />   \</a> \</p>

---

\<p align="center">
&#x20; \<i>Built to explore real-world IT Service Desk and Application Support workflows.\</i>
\</p>
