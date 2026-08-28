# Local development: UV + Uvicorn

This project is a **FastAPI** app (`main.py`) with **PostgreSQL**, **Redis** (ARQ jobs), and optional **.env** configuration. Use this guide to run the API and workers on your machine with **[uv](https://docs.astral.sh/uv/)** and **[Uvicorn](https://www.uvicorn.org/)**.

---

## 1. Prerequisites

| Dependency | Role |
|------------|------|
| **Python** 3.10+ | Runtime (uv can install a version for you) |
| **uv** | Installs dependencies into a virtual environment |
| **PostgreSQL** | App database (async URL: `postgresql+asyncpg://...`) |
| **Redis** | Required for `POST /TalentForge/JD/migratecsod` background jobs (ARQ) |

Install **uv** (once per machine):

- **Windows (PowerShell):**  
  `irm https://astral.sh/uv/install.ps1 | iex`
- **macOS / Linux:**  
  `curl -LsSf https://astral.sh/uv/install.sh | sh`

Confirm: `uv --version`

---

## 2. Project layout (important)

All commands below assume the **project root** is the folder that contains **`main.py`** and **`requirements.txt`** (e.g. `Pipelines\`).

```text
Pipelines/
  main.py
  requirements.txt
  .env                 # optional; see section 4
  app/
  docs/
```

If you run Uvicorn from the wrong directory, `main:app` will not import.

---

## 3. Create a venv and install dependencies with UV

From the project root in a terminal:

**Windows (PowerShell)**

```powershell
cd c:\path\to\Pipelines
uv venv
.\.venv\Scripts\activate
uv pip install -r requirements.txt
```

**macOS / Linux (bash/zsh)**

```bash
cd /path/to/Pipelines
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

This creates `.venv/`, installs everything in `requirements.txt` (FastAPI, Uvicorn, SQLAlchemy, ARQ, Redis, etc.).

**Optional — pin a Python version**

```bash
uv venv --python 3.12
```

---

## 4. Environment variables (`.env`)

The app loads **`.env`** from the project root (see `app/core/config.py`). You can also set the same names in the shell or in your process manager.

| Variable | Required | Description |
|----------|----------|-------------|
| `DATABASE_URL` | **Yes** for real use | Async PostgreSQL URL. Must use the **`asyncpg`** driver, e.g. `postgresql+asyncpg://USER:PASS@localhost:5432/DBNAME` |
| `CREDENTIAL_FERNET_KEY` | **Yes** for credentials / pipelines | Fernet key (32-byte, url-safe base64) for encrypting `client_id` / `client_secret`. Generate: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"` |
| `REDIS_URL` | If you use migrate jobs | Default `redis://localhost:6379/0` — must match a running Redis instance when using ARQ |

Pydantic Settings maps these from environment names (typical: `DATABASE_URL`, `CREDENTIAL_FERNET_KEY`, `REDIS_URL` — uppercase, underscores).

**Example `.env` (do not commit secrets to public repos)**

```env
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/pipelines
CREDENTIAL_FERNET_KEY=paste_fernet_key_here
REDIS_URL=redis://localhost:6379/0
```

Create the database in PostgreSQL before first run (e.g. `createdb pipelines` or via GUI).

---

## 5. Run the API with Uvicorn

With the **virtual environment activated** and **current directory = project root**:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

| Flag | Meaning |
|------|--------|
| `main:app` | ASGI app `app` in `main.py` |
| `--reload` | Auto-reload on code changes (dev only) |
| `--host 0.0.0.0` | Listen on all interfaces (handy for Docker/WSL/phones) |
| `--port 8000` | Port (change if 8000 is taken) |

**URLs**

- API: `http://127.0.0.1:8000`
- OpenAPI / Swagger: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

**Run without activating the venv (still from project root)**

```bash
.venv\Scripts\uvicorn main:app --reload --port 8000
```

(Adjust path to `.venv` on macOS/Linux: `.venv/bin/uvicorn ...`.)

---

## 6. Redis + ARQ worker (JD migration jobs)

`POST /TalentForge/JD/migratecsod` enqueues work to Redis. Without a **worker**, jobs stay `queued`.

1. Start **Redis** (local install, Docker, or WSL), e.g. default port **6379**.
2. In a **second** terminal, same project root, **same venv activated**:

```bash
arq app.worker.settings.WorkerSettings
```

If imports fail, set `PYTHONPATH` to the project root (or run from that directory so `app` is importable):

**Windows (PowerShell)**

```powershell
$env:PYTHONPATH = "c:\path\to\Pipelines"
arq app.worker.settings.WorkerSettings
```

**Linux / macOS**

```bash
export PYTHONPATH=/path/to/Pipelines
arq app.worker.settings.WorkerSettings
```

You should see the worker connect to Redis and wait for jobs.

---

## 7. Quick checklist

1. [ ] PostgreSQL running; database created; `DATABASE_URL` in `.env`
2. [ ] `CREDENTIAL_FERNET_KEY` set
3. [ ] `uv venv` + `uv pip install -r requirements.txt`
4. [ ] `uvicorn main:app --reload` from project root
5. [ ] For migration API: Redis running, `REDIS_URL` if not default, **ARQ worker** process running

---

## 8. Troubleshooting

| Symptom | What to check |
|--------|----------------|
| `ModuleNotFoundError: app` | Run Uvicorn from the **Pipelines** root; set `PYTHONPATH` to that folder. |
| DB connection errors | `DATABASE_URL` uses `postgresql+asyncpg://...`; user/password/db exist. |
| Jobs stay `queued` | Redis up; worker running; `REDIS_URL` correct. |
| Decrypt / credential errors | `CREDENTIAL_FERNET_KEY` matches the key used when data was encrypted. |
| Port in use | Use `--port 8001` (or another free port). |

---

## 9. Optional: one command with `uv run` (if you add a `pyproject.toml` later)

If you later convert the project to a **uv project** with `[project]` and dependencies in `pyproject.toml`, you can use:

```bash
uv run uvicorn main:app --reload
```

The steps above use **`requirements.txt` + `uv pip install`**, which matches the current repository layout.

---

## 10. Related docs

- [MIGRATE_JD_API.md](./MIGRATE_JD_API.md) — migration endpoints, idempotency, polling
