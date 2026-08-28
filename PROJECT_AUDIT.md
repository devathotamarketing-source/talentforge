# Project Audit Report

## 1. General Architecture Observations
| Area | Current State | Concern |
|------|---------------|----------|
| **Authentication / RBAC** | Role checks only on a few endpoints (foundation, bulk). Many routers lack any role enforcement. | Unprotected endpoints can be called by any authenticated user, leading to privilege escalation and data exposure. |
| **Rate limiting** | `slowapi` limiter only on a handful of POST routes. | Most read‑heavy routes are not throttled – potential DoS vector. |
| **Error handling** | Global handler catches `Exception` and logs traceback, often swallowing original error type. | Stack traces may contain PII and make debugging harder; client receives generic 400 instead of real 5xx. |
| **Logging** | Logs include raw JWTs, CSOD bearer tokens, and JD content. | Sensitive data may be written to log files and forwarded to logging services. |
| **Static file serving** | `app.mount("/static", ...)` and `/public/digital_signatures` expose directories without auth. | Anyone can download internal PDFs, signatures, or accidentally placed secret files. |
| **Config Management** | Secrets are decrypted at runtime and kept in plain variables for the request lifetime. | Plain‑text secrets stay in memory and may be accidentally logged. |
| **Database transactions** | DB commits occur before external CSOD calls are fully verified. | Inconsistent state between DB and CSOD if network fails after commit. |
| **Async concurrency** | Up to 150 concurrent OU posts; bulk pipeline also runs many tasks in parallel. | No semaphore limiting concurrency – risk of resource exhaustion and CSOD throttling. |
| **Input validation** | JD IDs are parsed to UUIDs without extra validation. | Malformed IDs can cause 500 errors and leak stack traces. |
| **Pagination** | List endpoints (`/push-records`) return all rows. | Large result sets can overwhelm memory and cause timeouts. |

---

## 2. File‑by‑File Findings
### 2.1 `app/main.py`
- **Static file exposure** – mounts expose all files under `static/` and `private/uploads/digital_signatures/`.
- **CSP header** allows `unsafe-inline` scripts and `connect-src '*` – too permissive.
- **Unused imports** and potential `cors_origins_list` defaulting to `[*]`.
- **Health check** may report ready before downstream services init.

### 2.2 `app/routers/foundation_pipeline.py`
- Updated status to **`pushed_to_csod`** on success (consistent with bulk pipeline).
- JD update runs without a lock; concurrent workers could race.
- Logs include internal OU IDs.
- Broad `except Exception` converts server errors to `BadRequestError` (400).
- Hard‑coded `MAX_CONCURRENT_OU_POSTS = 150`.

### 2.3 `app/routers/bulk_pipeline.py`
- Status handling already correct (only updates on success).
- Stores full CSV report in DB – may contain PII/error details.
- Chunk‑level failure handling can leave duplicated success IDs.
- No rate limit on bulk `/process` beyond generic limiter.
- No payload size check despite `MAX_PAYLOAD_SIZE_MB` constant.
- CSV parsing may silently skip rows if mapping fails.
- `await asyncio.gather(..., return_exceptions=True)` discards exceptions.

### 2.4 Other routers (`auth_routes`, `session_routes`, `candidate_user_routes`, etc.)
- Missing RBAC checks on many mutating endpoints.
- Potential email‑spam vector on verification endpoint (no rate limiting). 
- Some expose internal debugging routes.

### 2.5 Services (`csod_service`, `redis_service`, `cache_service`)
- `format_jd_to_html` does not sanitise HTML – XSS risk if JD contains malicious markup.
- Redis/cache entries have no TTL – possible memory bloat.
- Global `httpx.AsyncClient` not closed on crash.

### 2.6 Models (`app/models/models.py`)
- `status` stored as free‑text; no Enum constraint – typos can corrupt data.
- `csod_ou_id` stored plain; exposure if DB compromised.
- Large text fields lack explicit `Text` type, may truncate silently.

### 2.7 Core utilities (`config.py`, `logging.py`, `rate_limiter.py`, `database.py`)
- `CORS` defaults to `[*]` – open to any origin.
- Logging has no redaction filter.
- Rate limiter uses in‑memory store – ineffective across multiple workers.
- DB pool not tuned; no auto‑retry on dead connections.

---

## 3. Data‑Leakage / Privacy Risks
| Vector | Description |
|--------|-------------|
| Plain‑text logs | JWTs, CSOD tokens, JD content may be logged.
| Static mounts | Files under `static/` and `private/uploads` are publicly reachable.
| CSV bulk reports | Full CSV (including errors) saved to `BulkImportReport.report_data`.
| CSOD OU IDs | Stored unhashed; visible to anyone with DB read access.
| CSP laxity | `unsafe-inline` and `*` allow XSS and data exfiltration.
| Email verification | No rate‑limit; can be used for enumeration/spam.

---

## 4. Performance / Stability Glitches
- **Memory pressure** on bulk import – entire `jds_data` list kept in memory.
- **Unbounded result sets** – no pagination on list endpoints.
- **Potential deadlocks** – audit insert + JD update in same transaction.
- **No concurrency semaphore** on foundation OU posts.
- **Hard‑coded retry back‑off** may cause bursts exceeding CSOD limits.
- **Missing payload size validation** for bulk uploads.
- **File‑upload path traversal** – filenames not sanitized.
- **Repeated DB queries** for same JD list.
- **Jitter missing** on retries.

---

## 5. Security‑Focused Recommendations (Prioritized)
1. **Sanitize & Redact Logs** – add a logging filter to strip JWTs, CSOD tokens, and JD bodies.
2. **Protect Static & Upload Directories** – move private uploads out of public mount; add auth guard.
3. **Tighten CSP** – remove `unsafe-inline` and `*` in `connect-src`.
4. **RBAC on All Mutating Routes** – create `admin_required` dependency and apply to every router that changes data.
5. **Rate‑Limit All Endpoints** – use Redis‑backed limiter for distributed consistency.
6. **Add Pagination** – `limit`/`offset` (or cursor) on `/push-records` and any large list API.
7. **Enum for Status** – convert `JobDescription.status` to an Enum with DB constraint.
8. **Semaphore for CSOD Calls** – wrap POST/PUT calls in `asyncio.Semaphore` (e.g., max 50 concurrent).
9. **Secure File Uploads** – validate filenames with `secure_filename`, enforce allowed extensions, store outside web root.
10. **Jitter on Retries** – `await asyncio.sleep(random.uniform(min, max))` for back‑off.
11. **CSV Report Redaction** – store only error codes, not full CSV text, or encrypt the field.
12. **TTL on Cache Entries** – set reasonable expirations for Redis/cache values.
13. **Close Global HTTP Client** – ensure client is closed on shutdown.
14. **CORS Whitelist** – replace `[*]` with explicit origin list.
15. **Health Check Accuracy** – only report ready after all downstream services succeeded.

---

## 6. Quick “What to Fix First” Checklist
| # | Action | File(s) | Effort |
|---|--------|----------|--------|
| 1 | Add logging filter to redact secrets. | `app/core/logging.py` | Low |
| 2 | Restrict static uploads (auth guard or move out of public mount). | `app/main.py` | Medium |
| 3 | Harden CSP (remove unsafe‑inline, restrict `connect-src`). | `app/main.py` → `SecurityHeadersMiddleware` | Low |
| 4 | Add `admin_required` dependency to all mutating routers. | `app/routers/*.py` | Medium |
| 5 | Implement pagination on `/push-records`. | `app/routers/foundation_pipeline.py`, `app/routers/bulk_pipeline.py` | Medium |
| 6 | Convert `JobDescription.status` to Enum and add DB constraint. | `app/models/models.py` | Medium |
| 7 | Wrap CSOD network calls in a semaphore (max 50). | `foundation_pipeline.py`, `bulk_pipeline.py` | Low‑Medium |
| 8 | Sanitize HTML generation (`format_jd_to_html`). | `app/services/csod_service.py` | Low |
| 9 | Store only minimal CSV error data, or encrypt the report field. | `app/routers/bulk_pipeline.py` (`store_bulk_import_report`) | Medium |
|10| Add jitter to all retry `sleep` calls. | `foundation_pipeline.py`, `bulk_pipeline.py` | Low |

---

## 7. Conclusion
The core JD‑to‑CSOD pipelines work, but the surrounding API surface suffers from **insufficient authentication, overly permissive CORS/CSP, logging of secrets, and lack of pagination/rate‑limiting**. By applying the prioritized remediation steps, you will close the most critical security gaps, improve stability under load, and ensure consistent status handling between the foundation and bulk pipelines.
