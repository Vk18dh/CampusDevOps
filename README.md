# Campus Event Registration & Live Waitlist Management Platform

A **learn-by-building DevOps & Cloud Engineering repository**. We are building a real-world university event platform **incrementally**, studying how every layer works from first principles — not just copying code.

---

## What We Are Building in This Repo
Universities need a reliable system to manage event seat limits, cancellations, and waitlists without manual spreadsheets or double-booking.

This platform provides:
- **Student & Admin Authentication** (bcrypt password hashing + signed JWT tokens + role-based access control)
- **Event Creation & Management** (admin-only creation/deletion, public browsing)
- **Automatic FIFO Waitlist Promotion** (when a `CONFIRMED` student cancels, waitlist `#1` is automatically promoted to `CONFIRMED`)
- **Asynchronous Notifications** (queued via **Redis** and executed by a **Celery** background worker)
- **Admin Dashboard & Stats** (live counts of users, events, confirmed seats, waitlists, and notifications)
- **Frontend UI & Postman Collection** (browser UI + automated API test requests)

---

## What We Are Studying (Milestone Roadmap)

### Completed (Milestones 1–6)
- **M1. Architecture & First REST API** — HTTP methods (`GET`, `POST`, `DELETE`), status codes (`200`, `201`, `404`, `409`, `422`), FastAPI, Pydantic validation, Uvicorn, FIFO waitlist logic.
- **M2. Backend Persistence, Auth & Postman** — 12-Factor App config (`DATABASE_URL` env vars), SQLAlchemy 2.0 ORM, `bcrypt` hashing, JWT Bearer auth & `401` vs. `403`, HTML/CSS/JS frontend, Postman collections & test scripts.
- **M3. Docker Fundamentals** — Docker CLI vs. Daemon, Registries (Docker Hub), Images vs. Containers, Containers vs. VMs, Alpine/Slim sizing.
- **M4. Dockerfiles & Optimization** — `python:3.13-slim`, `.dockerignore`, layer caching (`requirements.txt` before source code), non-root `USER appuser`, binding to `0.0.0.0` vs. browsing `localhost`.
- **M5. Docker Networking, Volumes & Security** — Named volumes (persistence across container destruction) vs. bind mounts, user-defined bridge networks & DNS service discovery (`db`, `redis`), container security checklist.
- **M6. Multi-Service Orchestration (Docker Compose)** — Running **Nginx + FastAPI + PostgreSQL + Redis + Celery Worker** together with `depends_on: service_healthy`, private networking, persistent `pgdata` volume, and debugging real dependency conflicts (`celery` / `kombu` / `redis`).

### Coming Next (Milestones 7–13)
- **M7. Kubernetes Architecture & Core Objects** — Control plane, worker nodes, Pods, Deployments, Services, ConfigMaps, Secrets.
- **M8. Local Kubernetes (Minikube / `kubectl`)** — Deploying our stack on a local cluster.
- **M9. Advanced Kubernetes** — Probes, PersistentVolumeClaims, Ingress, HPA autoscaling, rolling updates & rollbacks.
- **M10. Azure Container Registry (ACR) & Azure Container Apps (ACA)** — Cloud image hosting & serverless containers (with cost review first).
- **M11. Azure Kubernetes Service (AKS)** — Managed Kubernetes in Azure.
- **M12. GitHub Actions CI/CD** — Automated testing, image builds, and deployment pipelines.
- **M13. Monitoring & Logging** — Prometheus metrics, Grafana dashboards, and production practices.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend API | Python 3.13, FastAPI, Pydantic v2, Uvicorn |
| Database | PostgreSQL 15 (via SQLAlchemy 2.0; SQLite fallback for local dev) |
| Cache & Broker | Redis 7 |
| Background Tasks | Celery 5 |
| Reverse Proxy | Nginx 1.27 |
| API Testing | Postman |
| Containers | Docker, Docker Compose |
| Local Kubernetes | Minikube, `kubectl` *(M7–M9)* |
| Cloud | Azure ACR, Azure Container Apps, AKS *(M10–M11)* |
| CI/CD | GitHub Actions *(M12)* |
| Monitoring | Prometheus, Grafana *(M13)* |

---

## Quick Start (Full Stack with Docker Compose)
```powershell
docker compose up -d --build
```
Then open:
- **App UI (via Nginx):** `http://localhost:8080/`
- **Interactive API Docs (Swagger):** `http://localhost:8080/docs`
- **Health Check:** `http://localhost:8080/health`

To stop the stack **without** losing PostgreSQL data:
```powershell
docker compose down
```

### Run Automated Tests (Local Python)
```powershell
python -m pytest -v
```

---

## Documentation Map
- [ARCHITECTURE.md](./ARCHITECTURE.md) — System architecture, data flow, folder structure, and design decisions.
- [PROJECT_PLAN.md](./PROJECT_PLAN.md) — 13-milestone roadmap and live status checklist.
- [LEARNING_NOTES.md](./LEARNING_NOTES.md) — Plain-language explanations and analogies for every concept learned.
- [COMMAND_REFERENCE.md](./COMMAND_REFERENCE.md) — Every CLI command explained flag by flag.
- [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) — Real bugs we hit, root causes, and fixes.
