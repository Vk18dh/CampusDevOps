# Campus Event Registration & Live Waitlist Management Platform

A hands-on, learn-by-building DevOps project. We are building a production-style university event platform **incrementally**, teaching every technology from first principles as we go.

## The Problem
Universities run workshops, hackathons, seminars, and club events with strict seat limits. Manually tracking registrations, cancellations, and waitlists leads to empty seats, double-booking, and frustrated students.

This platform automates:
- Student and admin authentication
- Event creation and management
- Event registration and cancellation with enforced seat limits
- **Automatic waitlist promotion** when a registered student cancels
- Asynchronous notifications (via Redis + Celery)
- Admin dashboard and registration statistics

## Target Tech Stack

| Layer | Technology | Milestone |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | M2+ |
| Backend API | Python, FastAPI | M1–M2 |
| Database | PostgreSQL (via SQLAlchemy) | M2 / M6 |
| Cache & Broker | Redis | M2 / M6 |
| Background Tasks | Celery | M2 / M6 |
| Reverse Proxy | Nginx | M6 |
| API Testing | Postman | M2 |
| Containers | Docker, Docker Compose | M3–M6 |
| Local Kubernetes | Minikube, `kubectl` | M7–M9 |
| Azure Cloud | ACR, Azure Container Apps, AKS | M10–M11 |
| CI/CD | GitHub Actions | M12 |
| Monitoring | Prometheus, Grafana | M13 |

## Current Status
- **Milestone 1 (Complete):** Environment inspection, architecture design, documentation baseline, and smallest working FastAPI API (in-memory store).
- **Next:** Milestone 2 — Expand the REST API (auth, PostgreSQL, Redis/Celery async flow, frontend, Postman collection).

## Documentation Map
- [ARCHITECTURE.md](./ARCHITECTURE.md) — System architecture, data flow, folder structure, and design decisions.
- [PROJECT_PLAN.md](./PROJECT_PLAN.md) — 13-milestone roadmap and live status checklist.
- [LEARNING_NOTES.md](./LEARNING_NOTES.md) — Beginner-friendly notes and analogies for every concept learned.
- [COMMAND_REFERENCE.md](./COMMAND_REFERENCE.md) — Every command we run, explained flag by flag.
- [TROUBLESHOOTING.md](./TROUBLESHOOTING.md) — Issues encountered, root causes, and fixes.

## Quick Start (Milestone 1)
```powershell
# From c:\Users\dhyan\CampusDevOps
python -m uvicorn backend.main:app --reload --port 8000
```
Then open:
- Health check: `http://127.0.0.1:8000/health`
- Interactive API docs (Swagger UI): `http://127.0.0.1:8000/docs`
