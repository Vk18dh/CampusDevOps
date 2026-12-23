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
