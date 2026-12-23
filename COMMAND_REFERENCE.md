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
