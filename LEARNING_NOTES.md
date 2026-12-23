# Learning Notes

Plain-language explanations and real-world analogies for every concept we learn.

---

## Milestone 1: Environment, Architecture & Your First REST API

### 1. What is a REST API?
Imagine a **restaurant**:
- **Client** (your browser, Postman, or mobile app) = **Customer** reading the menu.
- **API** (FastAPI server) = **Waiter** carrying orders to the kitchen and bringing food back.
- **HTTP Method** = **What action you want**:
  - `GET` = read the menu ("list events")
  - `POST` = place a new order ("create an event" or "register for an event")
  - `DELETE` = cancel an order ("cancel my registration")
- **HTTP Status Code** = **The kitchen's quick answer**:
  - `200 OK` — request succeeded
  - `201 Created` — new resource was created
  - `404 Not Found` — that event/registration doesn't exist
  - `409 Conflict` — you already registered for this event
  - `422 Unprocessable Entity` — your input JSON was invalid (e.g., `capacity: 0`)

### 2. Why FastAPI + Pydantic + Uvicorn?
- **FastAPI** is the Python web framework that maps URLs (like `/events`) to Python functions. It also auto-generates interactive docs at `/docs` (Swagger UI).
- **Pydantic** is the **bouncer at the door** — it checks incoming JSON (e.g., making sure `capacity` is a positive integer) *before* your function even runs.
- **Uvicorn** is the **ASGI web server** that actually listens on a TCP port (like `8000`), accepts HTTP requests from the network, and hands them to FastAPI.

### 3. In-Memory Storage vs. a Real Database
In Milestone 1, we store events and registrations in Python dictionaries inside RAM.
- **Pro:** Fast and zero setup. Great for learning API logic.
- **Con:** If the server restarts, **all data vanishes**. Also, two server processes cannot share the same Python dictionary.
- This is the exact problem **PostgreSQL** solves in Milestone 2, and **Docker Volumes** protect when we containerize in Milestone 5.

### 4. FIFO Waitlist (First In, First Out)
A waitlist works like a **coffee shop line**: the first person who joined the waitlist is the first person promoted when a seat opens up.
- When a `CONFIRMED` student cancels, we pop the earliest `WAITLISTED` student (position #1), change their status to `CONFIRMED`, and recompute positions for everyone remaining.

---

## Milestone 2: Authentication, Databases, 12-Factor Config & Postman

### 1. Password Hashing (bcrypt) vs. Encryption
- **Never store plaintext passwords.** If the database leaks, every password is exposed.
- **bcrypt** turns `"secret123"` + a random **salt** into a one-way scrambled string (`$2b$12$...`). You cannot "decrypt" it — at login, we hash the incoming password again and verify if it matches.

### 2. JWT (JSON Web Tokens) — Like a Wristband at a Campus Fest
- At `/auth/login`, the server checks your password and hands you a **signed JWT wristband** containing your `sub` (user id), `email`, `role` (`student` or `admin`), and `exp` (expiration time).
- On every protected request, you show that wristband in the HTTP header:
  ```text
  Authorization: Bearer <your-jwt-token>
  ```
- Because the token is cryptographically signed with `JWT_SECRET_KEY`, a student **cannot** tamper with it to change `role: "student"` to `role: "admin"`.

### 3. SQLAlchemy ORM & 12-Factor App Config
- **ORM (Object-Relational Mapping)** lets us define database tables as Python classes (`User`, `Event`, `Registration`, `Notification`).
- Using `DATABASE_URL` from an environment variable means the **exact same code** runs on a local `campus_events.db` SQLite file today and switches to **PostgreSQL** in Docker Compose (Milestone 6) with zero code changes!

### 4. Postman Collections & Variables
- A **Postman Collection** is a saved, shareable folder of API requests.
- **Environment Variables** like `{{base_url}}` and `{{admin_token}}` avoid copy-pasting tokens into every request.
- **Test Scripts** in Postman run JavaScript right after each response — e.g. `pm.environment.set('admin_token', ...)` automatically saves the JWT for the next request.

---

## Milestone 3: Docker Fundamentals, Architecture, Images & Containers

### 1. Why Docker? ("It Works on My Machine!")
Without Docker, running an app requires installing the exact Python version, system libraries, PostgreSQL, Redis, and Nginx manually on every laptop and server.
**Docker** packages your app **plus its exact runtime, libraries, and dependencies** into a single portable box so it runs identically on Windows, Linux, and Azure.

### 2. Docker Architecture (3 Moving Parts)
```text
[ docker CLI ]  --->  [ Docker Daemon (dockerd) ]  --->  [ Containers ]
   (you type)           (background engine)                 (running apps)
```
- **Docker CLI (`docker`)**: The command-line client you type into PowerShell.
- **Docker Daemon (`dockerd`)**: The background engine running inside Docker Desktop (on WSL 2) that actually builds images, pulls from registries, and manages containers.
- **Docker Registry (Docker Hub / ACR)**: An "app store" for container images (e.g., `python:3.13-slim`, `postgres:16-alpine`, `redis:7-alpine`).

### 3. Image vs. Container (Simple Analogy)
- **Docker Image** = A **recipe / blueprint / class** (read-only, built in stacked layers).
- **Docker Container** = A **cooked meal / running instance / object** created from that image.
- You can run **10 identical containers** from **1 image**, just like baking 10 cakes from 1 recipe!

### 4. Containers vs. Virtual Machines (VMs)
- **VM**: Bundles a **full guest Operating System** (GBs of RAM, boots in ~30–60s).
- **Container**: Shares the **host Linux kernel** (MBs of RAM, boots in <1 second!). On Windows, Docker Desktop runs a lightweight WSL 2 Linux kernel under the hood.

### 5. Local Docker Resources (Inspected 2026-12-23)
- Docker Client & Server: `29.10.2`
- Docker Compose: `v5.8.1`
- Allocated to Docker: `16 CPUs`, `~7.4 GB RAM` (good default on a 16 GB Windows laptop).

---

## Milestone 4: Dockerfiles, Layer Caching & `.dockerignore`

### 1. What is a `Dockerfile`?
A step-by-step recipe Docker reads from top to bottom to build an **image**. Every instruction (`FROM`, `WORKDIR`, `COPY`, `RUN`, `USER`, `CMD`) creates a cached **layer**.

### 2. Why Copy `requirements.txt` Before Copying Code? (Layer Caching!)
Docker caches every unchanged layer.
- If you copy `requirements.txt` and run `pip install` **first**, then later change `backend/main.py`, Docker **reuses** the expensive `pip install` layer and rebuilds in ~1 second instead of re-downloading packages!

### 3. Why `.dockerignore` Matters
Without `.dockerignore`, Docker ships `.git/`, `__pycache__/`, `*.db`, and `.env` into the build context — slower builds and accidental secret leaks. With `.dockerignore`, our build context was only **80.37 KB** and our final image is just **274 MB**!

### 4. Why `0.0.0.0` (Not `127.0.0.1`) Inside a Container?
- `127.0.0.1` inside a container means *"only listen to myself inside this box."*
- `0.0.0.0` means *"listen on all container network interfaces"* so Docker's port mapping (`-p 8000:8000`) can forward your laptop's requests into the container.

### 5. Non-Root User (`appuser`)
By default, Docker containers run as **`root`**. Adding `USER appuser` limits damage if an attacker ever exploits the web app (principle of least privilege).

---

## Milestone 5: Docker Networking, Volumes, Storage & Security

### 1. Why Containers Need Volumes (Ephemeral Storage)
A container's writable filesystem is **ephemeral** — when the container is deleted (`docker rm`), everything inside vanishes (just like our in-memory dict in M1!).
- **Named Volume** (`-v pgdata:/var/lib/postgresql/data`): Managed by Docker. Survives container restarts, upgrades, and deletion! Used for **databases** in production/Compose.
- **Bind Mount** (`-v ./backend:/app/backend`): Links a folder on your Windows laptop straight into the container. Great for **live-reload development**, not for production databases.

### 2. Custom Bridge Networks (DNS by Service Name!)
Never hardcode container IP addresses — IPs change every time a container restarts.
- On a **user-defined bridge network**, Docker runs a **built-in DNS server**.
- Inside `campus-net`, our FastAPI container connects to PostgreSQL using hostname **`db`** and Redis using hostname **`redis`** — even if their IPs change!

### 3. Container Security & Optimisation Checklist
- Minimal base images (`python:3.13-slim`, `postgres:15-alpine`, `redis:7-alpine`)
- `.dockerignore` (keep build context tiny & block `.env`/`.git`/`*.db`)
- Layer caching (`requirements.txt` before source code)
- Non-root user (`USER appuser`)
- **No secrets baked into images** — pass passwords & `JWT_SECRET_KEY` at runtime via env vars / Secrets
- Never expose database ports publicly unless needed for local debugging

---

## Milestone 6: Docker Compose (Multi-Service Orchestration)

### 1. Why Docker Compose?
Running 5 containers (`db`, `redis`, `api`, `worker`, `nginx`) with manual `docker run` commands is error-prone.
**Docker Compose** lets you describe the entire stack in **one YAML file** (`docker-compose.yml`) and launch everything with `docker compose up -d --build`.

### 2. Why Only Nginx Exposes Port `8080`
Think of **Nginx** as the **front receptionist** at a university building:
- Visitors (your browser) only talk to Nginx on `http://localhost:8080`.
- PostgreSQL (`db:5432`), Redis (`redis:6379`), and FastAPI (`api:8000`) stay safely inside the private Compose network — unreachable directly from the outside internet.

### 3. `depends_on` with `service_healthy`
Without healthchecks, FastAPI might start 1 second before PostgreSQL finishes booting and crash.
With `condition: service_healthy`, Docker **waits** until `pg_isready` and `redis-cli ping` succeed before starting `api`.

### 4. Real Async Notifications (Redis + Celery)
- When a student registers or gets promoted, FastAPI drops a tiny message into **Redis** (the **mailbox/broker**) and returns HTTP `201` immediately.
- The **Celery Worker** picks up the message in the background and processes it — so slow emails/SMS never freeze the website!
