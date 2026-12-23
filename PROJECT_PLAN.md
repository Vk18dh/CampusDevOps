# Project Plan & Roadmap

We are building the **Campus Event Registration and Live Waitlist Management Platform** strictly step by step. We do **not** move to the next milestone until the current one is verified working and its fundamentals are clear.

## Milestone Tracker

- [x] **M1. Environment Inspection & Application Architecture**
  - Inspect local tools, Python packages, and C: drive capacity
  - Design target architecture and folder structure
  - Create baseline documentation (`README.md`, `ARCHITECTURE.md`, `PROJECT_PLAN.md`, `LEARNING_NOTES.md`, `COMMAND_REFERENCE.md`, `TROUBLESHOOTING.md`)
  - Build & verify the smallest working FastAPI app (events, register, cancel, automatic waitlist promotion)
- [x] **M2. Build the Working Application & REST APIs**
  - Student/admin authentication (JWT + bcrypt password hashing)
  - SQLAlchemy ORM schema (PostgreSQL-ready; SQLite default before Docker)
  - Celery/Redis notification dispatcher hook + `notifications` audit table
  - Admin stats endpoint (`/admin/stats`) + HTML/CSS/JS frontend (`/`)
  - Postman collection & environment (`postman/`) with automated test scripts
- [x] **M3. Docker Fundamentals, Architecture, Images & Containers**
  - Explain Docker Engine, daemon, CLI, images vs containers, layers, VMs vs containers
  - Verify Docker Desktop (`29.10.2`) & Compose (`v5.8.1`) and run `hello-world` container
- [x] **M4. Containerise Services Using Dockerfiles**
  - Write optimized `Dockerfile` (`python:3.13-slim`, layer caching, non-root `appuser`, `0.0.0.0:8000`) & `.dockerignore`
  - Built `campus-event-api:m4` (`274 MB`, `80.37 KB` build context) and verified `/health`, `/`, and non-root execution
- [x] **M5. Docker Networking, Volumes, Storage, Security & Optimisation**
  - Demonstrated named volume persistence across container destruction
  - Demonstrated user-defined bridge network DNS (`redis-demo` → `PONG`)
  - Documented volumes vs bind mounts & container security checklist
- [x] **M6. Run the Complete Application Using Docker Compose**
  - Compose stack: `nginx` (`:8080`), `api` (FastAPI), `db` (`postgres:15-alpine` + `pgdata` volume), `redis` (`redis:7-alpine`), `worker` (Celery)
  - Health checks, `depends_on: service_healthy`, verified end-to-end through Nginx with real Celery dispatch
- [ ] **M7. Kubernetes Architecture & Core Objects**
  - Control plane vs worker nodes, Pods, Deployments, ReplicaSets, Services, ConfigMaps, Secrets
- [ ] **M8. Deploy Locally Using Minikube**
  - Install/configure Minikube (right-sized for 16 GB RAM)
  - Apply YAML manifests and verify end-to-end access via `kubectl`
- [ ] **M9. Advanced Kubernetes: Scaling, Networking, Storage, Probes & Rollbacks**
  - Liveness/readiness probes, PVC storage, Ingress, HPA autoscaling, rolling updates & rollbacks
- [ ] **M10. Azure Container Registry (ACR) & Azure Container Apps (ACA)**
  - Cost estimate & explicit approval before creating any Azure resources
  - Push images to ACR and deploy to ACA; document cleanup commands
- [ ] **M11. Azure Kubernetes Service (AKS)**
  - Cost estimate & explicit approval
  - Deploy K8s manifests to AKS; document teardown/cleanup
- [ ] **M12. GitHub Actions CI/CD**
  - Automated lint/test, Docker build & push, deployment workflow
- [ ] **M13. Monitoring, Logging & Production Practices**
  - Prometheus metrics, Grafana dashboards, structured logs, production checklist

## Local Environment Snapshot (Inspected 2026-12-23)

| Tool / Resource | Status | Notes |
|---|---|---|
| Workspace | Empty | `c:\Users\dhyan\CampusDevOps` (not yet a Git repo) |
| C: Drive | 171.34 GB free / 930.33 GB total | Healthy space for Docker & Minikube |
| Python | `3.13.7` | `fastapi 0.136.0`, `uvicorn 0.43.0`, `pydantic 2.12.5`, `SQLAlchemy 2.0.49`, `psycopg2-binary 2.9.12`, `pytest 8.4.2`, `httpx 0.28.1` already installed |
| pip | `26.3.1` | Available |
| Git | `2.53.0.windows.2` | Available |
| Docker CLI | `29.8.0` | Installed at `C:\Program Files\Docker\Docker\resources\bin\docker.exe` |
| Docker Compose | Needs check outside sandbox | Sandbox blocked reading `C:\Users\dhyan\.docker\config.json` |
| `kubectl` | `v1.36.1` | Bundled with Docker Desktop |
| Minikube | Not installed | Will install before Milestone 8 (or evaluate Docker Desktop K8s) |
| Azure CLI (`az`) | Not installed | Will install before Milestone 10 |
| WSL | Installed | Access check blocked inside sandbox; check outside sandbox before M3 |
