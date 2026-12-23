# Architecture

## 1. High-Level Target Architecture

As we progress through the 13 milestones, the platform will evolve into this multi-service architecture:

```mermaid
flowchart LR
    User["Student / Admin Browser"] --> Nginx["Nginx Reverse Proxy"]
    Nginx -->|"/"| FE["Frontend (HTML/CSS/JS)"]
    Nginx -->|"/api"| API["FastAPI Backend"]
    API --> PG[("PostgreSQL Database")]
    API --> Redis[("Redis Cache & Broker")]
    Redis --> Worker["Celery Worker"]
    Worker --> Notify["Notification Handler (Email/Log)"]
    Prom["Prometheus"] -->|"/metrics"| API
    Grafana["Grafana Dashboards"] --> Prom
```

## 2. How Waitlist Promotion Works (Core Domain Flow)

Think of it like a popular campus seminar room with **2 chairs**:
1. Alice registers → gets Chair 1 (`CONFIRMED`).
2. Bob registers → gets Chair 2 (`CONFIRMED`).
3. Charlie registers → room is full → placed at **Waitlist Position #1** (`WAITLISTED`).
4. Dana registers → placed at **Waitlist Position #2** (`WAITLISTED`).
5. Alice cancels → her chair opens up.
6. The system **automatically** promotes the person at Position #1 (Charlie) to `CONFIRMED`, shifts Dana to Position #1, and (starting in Milestone 2/6) queues a background Celery notification task via Redis so the HTTP response stays fast.

## 3. Current Milestone 1 Architecture (Smallest Working Slice)

Right now, we intentionally start **tiny** so you can understand the HTTP/API foundation before adding databases or containers:

```mermaid
flowchart LR
    Client["Browser / curl / pytest / Postman"] -->|"HTTP JSON"| FastAPI["FastAPI (backend/main.py)"]
    FastAPI --> Memory["In-Memory Lists & Dicts"]
```

Why start in-memory?
- Zero setup friction — prove FastAPI, routing, request validation, and automatic waitlist logic immediately.
- Once we add PostgreSQL (Milestone 2+), you will clearly see *why* in-memory storage is dangerous (restarting the server wipes everything) and *why* databases + Docker volumes exist.

## 4. Proposed Folder Structure

```text
CampusDevOps/
├── README.md                 # Project overview & quick start
├── ARCHITECTURE.md           # System design & diagrams (this file)
├── PROJECT_PLAN.md           # 13-milestone roadmap & tracker
├── LEARNING_NOTES.md         # Plain-language concepts & analogies
├── COMMAND_REFERENCE.md      # Explained CLI commands
├── TROUBLESHOOTING.md        # Real bugs, root causes & fixes
├── requirements.txt          # Pinned Python dependencies (M1+)
├── backend/                  # FastAPI application
│   ├── __init__.py
│   └── main.py               # M1: smallest working API + waitlist logic
├── frontend/                 # HTML/CSS/JS UI (added in M2)
├── tests/                    # Automated pytest tests
│   └── test_m1_api.py        # M1 API & waitlist tests
├── postman/                  # Postman collections & environments (M2)
├── docker/                   # Dockerfiles & Nginx config (M4–M6)
├── k8s/                      # Kubernetes manifests (M8–M9)
├── .github/workflows/        # GitHub Actions CI/CD (M12)
└── monitoring/               # Prometheus & Grafana configs (M13)
```

*Folders are created only when we reach the milestone that needs them — no empty scaffolding bloat.*

## 5. Hardware & Resource Design Decisions

Based on local machine inspection (Windows, ~16 GB RAM, AMD Ryzen 7 6800H, RTX 3050, single `C:` drive with **171.34 GB free / 930.33 GB total**):
- **Keep images small**: Use `-slim` / `alpine` base images when we write Dockerfiles.
- **Right-size Minikube**: Later in M8, start Minikube with conservative memory/CPU limits (e.g., `--memory=3072 --cpus=2`) so Windows + Docker + browser stay snappy.
- **No unnecessary GPU overhead**: This web/DevOps workload is CPU/RAM-bound, not GPU-bound.
- **Cloud safety**: Never create billable Azure resources without explicit user approval and a cost/cleanup breakdown first.

## 6. Key Architecture Decisions Log

| # | Decision | Rationale | Date |
|---|---|---|---|
| ADR-001 | Start with an in-memory FastAPI slice before PostgreSQL/Docker | Isolate learning: master REST + waitlist logic before adding persistence and containers. | 2026-12-23 |
| ADR-002 | Use Python 3.13 + FastAPI + Pydantic v2 | Already installed locally; built-in Swagger UI (`/docs`) and strict request validation. | 2026-12-23 |
| ADR-003 | Single repo with milestone-driven folders | Keeps backend, Docker, K8s, CI/CD, and monitoring easy to trace together while learning. | 2026-12-23 |
