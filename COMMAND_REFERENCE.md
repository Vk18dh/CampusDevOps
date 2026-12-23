# Command Reference

Every command we run, grouped by milestone, with plain-English explanations of what each flag does.

---

## Milestone 1: Running & Testing the FastAPI App

### Start the development server
```powershell
python -m uvicorn backend.main:app --reload --port 8000
```
- `python -m uvicorn` — runs the Uvicorn web server using Python's module runner (avoids PATH issues on Windows).
- `backend.main:app` — tells Uvicorn: go to `backend/main.py` and load the FastAPI object named `app`.
- `--reload` — watches your files and automatically restarts the server when you save a change (dev only — **never** use in production!).
- `--port 8000` — listens on `http://127.0.0.1:8000`.

### Run automated tests with pytest
```powershell
python -m pytest -v
```
- `python -m pytest` — discovers and runs test functions starting with `test_` in `tests/`.
- `-v` — verbose mode: prints each test name and whether it passed or failed.

### Quick API check with PowerShell (`Invoke-RestMethod`)
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```
- Sends an HTTP `GET` request to `/health` and automatically parses the JSON response into a readable PowerShell object.

### Check installed Python packages
```powershell
python -m pip list
```
- Lists every package and exact version installed in the current Python environment.

---

## Milestone 3: Docker Fundamentals

### Check Docker versions & engine health
```powershell
docker version
docker compose version
docker info
```
- `docker version` — shows both **Client** (CLI) and **Server** (daemon/engine) versions.
- `docker compose version` — confirms Compose v2+ plugin is available.
- `docker info` — shows allocated CPUs, RAM, and container counts.

### Run your first container (auto-cleanup)
```powershell
docker run --rm hello-world
```
- `docker run` — pulls the image (if missing locally), creates a container, and starts it.
- `--rm` — automatically deletes the stopped container after it exits (keeps your disk clean!).
- `hello-world` — tiny test image from Docker Hub.

### List images and containers
```powershell
docker images                  # list downloaded/built images
docker ps                      # list RUNNING containers
docker ps -a                   # list ALL containers (running + stopped)
```

---

## Milestone 4: Building & Running Custom Docker Images

### Build an image from a `Dockerfile`
```powershell
docker build -t campus-event-api:m4 .
```
- `-t campus-event-api:m4` — tags the image with a readable `name:tag`.
- `.` — the build context (current folder containing `Dockerfile` and `.dockerignore`).

### Run a container in the background with port mapping
```powershell
docker run -d --name campus-api-m4 -p 8000:8000 campus-event-api:m4
```
- `-d` — detached mode (runs in the background so your terminal stays free).
- `--name campus-api-m4` — gives the container a friendly name.
- `-p 8000:8000` — maps `HOST_PORT:CONTAINER_PORT` (your laptop's `8000` → container's `8000`).

### Inspect logs, run a command inside, and clean up
```powershell
docker logs campus-api-m4              # view stdout/stderr logs
docker exec campus-api-m4 whoami       # run a command inside the running container
docker rm -f campus-api-m4             # force-stop and remove the container
```

---

## Milestone 5: Volumes & Networks

### Volumes (Persistent Storage)
```powershell
docker volume create campus-demo-vol
docker volume ls
docker run --rm -v campus-demo-vol:/data redis:7-alpine cat /data/events.txt
docker volume rm campus-demo-vol
```
- `-v <volume-name>:/path/in/container` — mounts a persistent Docker-managed volume.

### Custom Bridge Networks (Service Discovery by Name)
```powershell
docker network create campus-demo-net
docker network ls
docker run -d --name redis-demo --network campus-demo-net redis:7-alpine
docker run --rm --network campus-demo-net redis:7-alpine redis-cli -h redis-demo ping
docker network rm campus-demo-net
```
- Containers on the same user-defined network resolve each other by **name** (`redis-demo`).

---

## Milestone 6: Docker Compose

```powershell
docker compose up -d --build   # build images & start all 5 services in background
docker compose ps              # check running services & health status
docker compose logs -f api     # follow logs for one service (Ctrl+C to stop watching)
docker compose logs worker     # verify Celery worker executed background tasks
docker compose down            # stop & remove containers (KEEPS PostgreSQL volume!)
docker compose down -v         # stop & DELETE volumes (wipes DB — careful!)
```
