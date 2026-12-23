# Troubleshooting Log

A running log of real errors we hit, their root causes, and how we fixed them.

---

## Entry 1: `Get-CimInstance` and `~/.docker/config.json` access errors during M1 inspection
- **Date:** 2026-12-23
- **Symptom:**
  - `Get-CimInstance : Access to a CIM resource was not available to the client.`
  - `WARNING: Error loading config file: open C:\Users\dhyan\.docker\config.json: Access is denied.`
  - `docker: unknown command: docker compose`
- **Root Cause:** The assistant's command runner executes in a restricted sandbox that cannot read CIM system counters or files inside `C:\Users\dhyan\.docker`. Because Docker couldn't read its config/plugin paths, `docker compose` wasn't loaded inside the sandbox.
- **Workaround / Next Step:**
  - Checked `C:` drive free space using `.NET` `[System.IO.DriveInfo]::new("C")` (succeeded: `171.34 GB free / 930.33 GB total`).
  - We will verify `docker compose version`, `docker info`, and `wsl --status` outside the sandbox (or directly in your terminal) when we begin **Milestone 3 (Docker fundamentals)**.
- **Status:** Documented / expected sandbox behavior.

## Entry 2: `py` launcher reported `No installed Python found!`
- **Date:** 2026-12-23
- **Symptom:** Running `py --version` printed `No installed Python found!`, while `python --version` printed `Python 3.13.7`.
- **Root Cause:** Python 3.13 is on `PATH` directly at `C:\Users\dhyan\AppData\Local\Programs\Python\Python313\python.exe`, so use `python` (and `python -m pip`, `python -m uvicorn`, `python -m pytest`) instead of `py`.
- **Status:** Resolved (standardized on `python -m ...`).

## Entry 3: Browser shows `ERR_ADDRESS_INVALID` at `http://0.0.0.0:8000/`
- **Date:** 2026-12-23
- **Symptom:** Chrome displays *"This site can't be reached — `http://0.0.0.0:8000/` — `ERR_ADDRESS_INVALID`"* after running the Docker container.
- **Root Cause:** `0.0.0.0` is a **server bind address** meaning "listen on all network interfaces" — it is **not** a valid destination URL for Windows browsers (Uvicorn prints `Running on http://0.0.0.0:8000`, which tricks almost every beginner into clicking it!).
- **Fix:** Always open **`http://localhost:8000/`** or **`http://127.0.0.1:8000/`** in your browser (and `http://localhost:8000/docs` for Swagger UI).
- **Status:** Resolved.

## Entry 4: Celery worker crash — `kombu.exceptions.VersionMismatch` (`redis-py 5.3.1` vs `6.1.0+`)
- **Date:** 2026-12-23
- **Symptom:** `worker` container kept restarting (`Restarting (1)`) and `POST /events/{id}/register` returned `500 Internal Server Error` when dispatching to Celery.
- **Root Cause:** `celery[redis]==5.4.0` installed `kombu 5.7.0` alongside `redis 5.3.1`, while `kombu 5.7.0`'s Redis transport requires `redis>=6.1.0`.
- **Fix:** Pinned `kombu==5.4.2` alongside `celery[redis]==5.4.0` (since `celery[redis] 5.4.0` requires `redis<6.0.0`, while `kombu 5.7.0` required `redis>=6.1.0`), rebuilt `campus-event-api:m6`, and restarted `api` & `worker`.
- **Status:** Resolved.
