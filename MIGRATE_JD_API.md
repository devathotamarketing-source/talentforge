# JD → CSOD migration API

This is the main entry point for pushing **Job Descriptions** from TalentForge into **Cornerstone OnDemand (CSOD)**. It supports two integration styles, each tied to a **credential** of the matching type.

- **Bulk** — uses the CSOD **Bulk API** (`ou.position` import). See `app/repos/bulk_api_pipeline.py`.
- **Foundational** — one **OU** per JD via `POST /services/api/x/organizations/v1/ous`, with parallel calls, retries, and a cap of **150** concurrent requests. See `app/repos/foundational_api_pipeline.py`.

All routes are under the prefix **`/TalentForge`**. Migrations are processed by **ARQ** workers using **Redis**; the API **accepts** the job and returns quickly.

**Infra:** set `REDIS_URL` (default `redis://localhost:6379/0`) in `.env`. Start the worker in a separate process:

```bash
arq app.worker.settings.WorkerSettings
```

Start **Redis** first. Start the **FastAPI** app as usual (`uvicorn main:app`).

---

## 1. Start a migration — `POST /TalentForge/JD/migratecsod`

Returns **`202 Accepted`** immediately. A row is created in **`import_pipeline_runs`** with `status: queued`, then a background job runs the pipeline. **Poll** `GET .../imports/{id}/status` until `status` is `succeeded` or `failed`.

### Optional header

| Header | Description |
|--------|-------------|
| `Idempotency-Key` | Opaque string (e.g. UUID) per logical operation. The **same** key always returns the **same** `import_run_id` (no duplicate job if the client retries). |

### Request body (JSON)

| Field | Type | Required | Description |
|--------|------|----------|-------------|
| `credential_id` | UUID | yes | Credential that stores OAuth `client_id` / `client_secret` and `base_url`. |
| `importType` | string | yes | `"bulk"` or `"foundational"` (snake_case `import_type` is also accepted). |
| `records` | integer | **Foundational only** | How many JD rows to process, **1–150**. Only rows with `migration_status = "Not Processed"` are considered, ordered by `created_at` using `sort`. |
| `sort` | string | optional (foundational) | `"asc"` or `"desc"` for **`created_at`**. Default **`"desc"`**. Ignored for bulk. |
| `createdBy` | UUID | optional | Who to log as the run owner in `import_pipeline_runs.created_by`. If omitted, **`credential.user_id`** is used. |

**Validation**

- For **`importType: "foundational"`**, `records` is **required** and must be between 1 and 150.
- The stored credential’s **`api_type`** must match the import: **BulkAPI** for bulk, **Foundational** for foundational. Otherwise the API returns **400**.

**Example — foundational (50 rows, oldest first)**

```http
POST /TalentForge/JD/migratecsod
Content-Type: application/json
```

```json
{
  "credential_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "importType": "foundational",
  "records": 50,
  "sort": "asc"
}
```

**Example — bulk**

```json
{
  "credential_id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "importType": "bulk"
}
```

### Response — `202 Accepted` — `MigrateJdResponse`

| Field | Type | Description |
|--------|------|-------------|
| `import_run_id` | UUID | Primary key; use for polling. |
| `import_type` | string | `"bulk"` or `"foundational"`. |
| `status` | string | State machine: **`queued`** → **`running`** → **`succeeded`** or **`failed`**. When you receive the response, it is still typically **`queued`** until a worker picks it up. |
| `outcome` | string or null | **`Success`** / **`Failure`**; **null** while `queued` or `running`. |
| `jds_in_batch` | integer | Filled when the run completes; often `0` in the 202 body. |
| `error_code` / `error_message` / `warnings` | | Usually null until the run finishes (unless you hit idempotent replay of a completed run). |
| `result_details` | object or null | Populated when the job completes (per-row for foundational, etc.). |

Use **`import_run_id`** with the **status** endpoint (below) for polling, dashboards, or support.

**Synchronous alternative (tests / admin):** call `MigrateCsodService.migrate_jd_sync(request)` in code to run a pipeline in-process without the queue (not exposed as an HTTP route by default).

### Errors (HTTP)

| Status | Meaning |
|--------|---------|
| 404 | `credential_id` not found. |
| 400 | Mismatch between `importType` and credential `api_type`, or invalid body (e.g. foundational without `records`). |
| 409 | Rare insert race on `Idempotency-Key` (retry or reuse key to load the run). |
| 422 | Pydantic validation (e.g. `records` out of 1..150). |

Unauthenticated **Rate limiting** is not implemented in this layer; add at the gateway if needed.

---

## 2. Get import status — `GET /TalentForge/JD/imports/{run_id}/status`

**High-churn, read-only** endpoint: a **primary-key lookup** on `import_pipeline_runs.id` (no heavy joins). Safe to call often from a UI or poller.

### Path

- `run_id` — the **`import_run_id`** returned from **`migratecsod`**.

### Response — `200 OK` — `ImportStatusResponse`

| Field | Type | Description |
|--------|------|-------------|
| `import_run_id` | UUID | Same as path `run_id`. |
| `status` | string | `queued`, `running`, `succeeded`, or `failed`. |
| `pipeline_type` | string | `BulkAPI` or `Foundational`. |
| `credential_id` | UUID | Credential used. |
| `outcome` | string or null | `Success` or `Failure` when finished; null while queued/running. |
| `jds_in_batch` | integer | |
| `error_code` / `error_message` / `warnings` | | Same semantics as in `MigrateJdResponse`. |
| `import_id` / `import_name` / `bulk_job_id` | | Bulk: CSOD job / import ids when available. Foundational: often `null` / label text. |
| `ran_at` / `created_at` | string (ISO 8601) | Timestamps for the run. |
| `created_by` | UUID | |
| `result_details` | object or null | **Foundational** failures: `succeeded` / `failed` lists, `record_limit`, `created_at_sort`, etc. |

### Errors

| Status | Meaning |
|--------|---------|
| 404 | No row with that `run_id`. |

---

## 3. Behaviour summary

| Topic | Bulk | Foundational |
|--------|------|----------------|
| OAuth | `POST …/services/api/oauth2/token` (shared client) | Same |
| Work | Create bulk job → push rows → wait → error CSV | Parallel `POST …/ous` (max **150** concurrent) with retries on 429 / network / 5xx |
| DB | Marks JDs `Processed` when the bulk error report is clean | Marks `Processed` **per successful** OU only |
| Import audit | `import_pipeline_runs` (one row per migrate call) | Same + `result_details` for row-level info |

**Foundational** also exposes `FoundationalAPIPipeline.run_streaming(...)` in code for event-by-event progress; the HTTP **migrate** endpoint returns **`202`** immediately—poll **status** for progress.

---

## 4. Error code reference (partial)

- **CFG-1001** — Credential not found.  
- **CFG-1002** — Wrong credential API type for the selected pipeline.  
- **CFG-1003** — Decrypt error.  
- **CFG-1004** — Invalid `base_url`.  
- **NET-200x** / **HTTP-300x** / **OAUTH-4xxx** / **BULK-5xxx** / **BIZ-6xxx** / **FND-7xxx** — See `app/core/custom_exception_codes.py`.

---

## 5. cURL examples

**Migrate (foundational)**

```bash
curl -sS -X POST "http://localhost:8000/TalentForge/JD/migratecsod" \
  -H "Content-Type: application/json" \
  -d "{\"credential_id\":\"<UUID>\",\"importType\":\"foundational\",\"records\":20,\"sort\":\"desc\"}"
```

**Status**

```bash
curl -sS "http://localhost:8000/TalentForge/JD/imports/<import_run_id>/status"
```

Replace host/port with your deployment.

OpenAPI / Swagger UI: **`/docs`** (FastAPI) lists the same operations with schemas and “Try it out”.

---

## 6. Operational notes

- **Workers:** You must run at least one `arq app.worker.settings.WorkerSettings` process (and Redis) or jobs will stay **`queued`**. Scale workers horizontally for throughput.  
- **Idempotency:** Send a stable **`Idempotency-Key`** per user action; duplicate submissions return the **same** `import_run_id` without enqueuing a second job. Without a key, each `POST` creates a **new** run. Re-running after **success** can re-import the same JDs if they are `Not Processed` again.  
- **CSOD throttling (150):** The foundational path uses a **semaphore** and **retries**; you should still stay within CSOD’s overall tenant limits.  
- **Stuck `running`:** If a worker dies mid-job, the row can stay `running`; add a sweeper or ARQ retries + monitoring (out of scope here).  

For credential **creation and secrets**, the separate **`/TalentForge/credentials`** API remains the place to store encrypted client credentials.
