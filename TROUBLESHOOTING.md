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
