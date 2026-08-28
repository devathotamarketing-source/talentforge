# Foundational API Pipeline Analysis Report

## Overview
The Foundational API pipeline (`FoundationalAPIPipeline`) handles job description migration to CSOD using individual OU creation via the Foundational API. It processes JDs in parallel with granular success/failure tracking.

## Step-by-Step Process

### 1. Initialization
```python
class FoundationalAPIPipeline:
    def __init__(self, record_limit: int, created_at_sort: str, client_timeout=None, import_run_id=None)
```
- **Purpose**: Configure pipeline with limits and sorting
- **Key Parameters**:
  - `record_limit`: Number of JDs to process (1-150, enforced)
  - `created_at_sort`: Sort order ("asc" or "desc")
  - `client_timeout`: HTTP client timeout (default: 120s connect, 30s read)
  - `import_run_id`: Optional pre-existing run ID for ARQ job updates

### 2. Credential Validation
```python
async def _get_credential(self, session: AsyncSession, cred_id: uuid.UUID) -> Credential
```
- **Purpose**: Retrieve and validate CSOD credential
- **Validations**:
  - Credential exists
  - API type is `Foundational` (not BulkAPI)
- **Error Codes**: CFG-1001 (not found), CFG-1002 (wrong API type)

### 3. Data Loading
```python
async def _load_batch(self, session: AsyncSession) -> list[JobDescription]
```
- **Purpose**: Fetch limited JDs with `migration_status = NOT_PROCESSED`
- **Query**: 
  - Filters by `NOT_PROCESSED` status and non-deleted
  - Orders by `created_at` (asc/desc based on parameter)
  - Limits to `record_limit` (max 150)
- **Returns**: List of JobDescription objects

### 4. OAuth Authentication
```python
token = await fetch_oauth_token(client, base, cid, csec)
```
- **Endpoint**: `POST {base_url}/services/api/oauth2/token`
- **Purpose**: Get Bearer token for API calls
- **Error Handling**: PipelineError on auth failures

### 5. Data Preparation
```python
def _ou_json(self, jd: JobDescription) -> dict[str, Any]
```
- **Purpose**: Convert JD to CSOD OU payload format
- **Mapping**:
  - `externalId`: JD's job_id or UUID
  - `name`: Same as externalId
  - `active`: True
  - `description`: JD content (template or input_prompt)
  - `typeId`: 4 (fixed OU type ID)

### 6. Parallel Processing Setup
```python
sem = asyncio.Semaphore(MAX_CONCURRENT_OU_POSTS)  # 150 concurrent
async with httpx.AsyncClient(timeout=self._timeout, limits=_DEFAULT_LIMITS) as client:
```
- **Concurrency Control**: Semaphore limits to 150 concurrent requests
- **HTTP Client**: Configured with connection pooling
- **Limits**: 200 max connections, 150 keepalive connections

### 7. Individual OU Creation (Parallel)
```python
async def _process_row(self, sem, client, base, token, jd) -> _RowResult
```

#### 7a. HTTP Request with Retries
```python
async def _post_one_ou(self, client, base, token, payload) -> httpx.Response
```
- **Endpoint**: `POST {base_url}/services/api/x/organizations/v1/ous`
- **Retry Logic**:
  - **Max Retries**: 6 attempts per OU
  - **429 Errors**: Honor `Retry-After` header or exponential backoff
  - **5xx Errors**: Exponential backoff (2^attempt * 0.2s, max 8s)
  - **Network Errors**: Exponential backoff with retry

#### 7b. Result Processing
```python
if 200 <= r.status_code < 300:
    return _RowResult(job_description_id=jd.id, ok=True, http_status=r.status_code)
else:
    pe = status_to_pipeline(r, "ous")
    return _RowResult(job_description_id=jd.id, ok=False, error=str(pe))
```
- **Success**: HTTP 2xx status codes
- **Failure**: Non-2xx with detailed error information

### 8. Progress Streaming (Real-time)
```python
async def run_streaming(self, credential_id, created_by) -> AsyncIterator[dict[str, Any]]
```

#### 8a. Start Event
```python
yield {
    "event": "start",
    "total": st.total,
    "import_name": imp_name,
}
```

#### 8b. Row Completion Events
```python
for i, res in enumerate(gather_out):
    # ... process result ...
    yield {
        "event": "row_done",
        "done": st.done,
        "total": st.total,
        "job_description_id": str(rr.job_description_id),
        "ok": rr.ok,
    }
```

#### 8c. Completion Event
```python
yield {
    "event": "complete",
    "outcome": "Success" if all_ok else "Failure",
    "succeeded": st.succeeded,
    "failed": st.failed,
    "import_run_id": str(rec.id),
}
```

### 9. Database Updates (Partial Success)
```python
ok_ids = [r.job_description_id for r in st.results if r.ok]
if ok_ids:
    await session.execute(
        update(JobDescription)
        .where(JobDescription.id.in_(ok_ids))
        .values(
            migration_status=MigrationStatus.PROCESSED,
            updated_at=datetime.now(timezone.utc),
        )
    )
```
- **Key Difference**: Only successful JDs are marked as processed
- **Failed JDs**: Remain `NOT_PROCESSED` for retry

### 10. Result Details Tracking
```python
def _result_details(self, state: _StreamState, jds: list[JobDescription]) -> dict[str, Any]
```
- **Success List**: IDs of successfully processed JDs
- **Failure Details**:
  - JD ID
  - Error code
  - Error message (truncated to 2000 chars)
- **Pipeline Metadata**: Record limit, sort order, attempted count

### 11. Run Persistence
```python
async def _persist_run_direct(self, ...) -> ImportPipelineRun
```
- **Stored Fields**:
  - `pipeline_type`: "Foundational"
  - `jds_in_batch`: Number attempted
  - `outcome`: Success (all succeeded) or Failure (any failed)
  - `result_details`: Detailed per-JD results
  - `status`: Succeeded/Failed based on overall outcome

## Error Handling

### Pipeline Errors
- **CFG-1001**: Credential not found
- **CFG-1002**: Wrong API type (expected Foundational)
- **CFG-1003**: Decrypt failure
- **CFG-1004**: Invalid base_url
- **FND-7xxx**: Foundational API specific errors

### Retry Strategy
- **Max Attempts**: 6 per individual OU
- **Backoff Strategy**: Exponential with jitter
- **Rate Limiting**: Respects CSOD `Retry-After` header
- **Circuit Breaking**: Fails fast on persistent errors

### HTTP Error Handling
- **429 Too Many Requests**: Exponential backoff with `Retry-After`
- **5xx Server Errors**: Retry with exponential backoff
- **Network Errors**: Retry with exponential backoff
- **4xx Client Errors**: No retry (permanent failure)

## Key Characteristics

### Advantages
- **Granular Success**: Individual JD success/failure tracking
- **Partial Processing**: Successful JDs marked processed immediately
- **Real-time Progress**: Streaming events for UI updates
- **High Concurrency**: Up to 150 parallel requests
- **Retry Logic**: Intelligent retry with backoff
- **Detailed Reporting**: Per-JD error details

### Limitations
- **Record Limit**: Max 150 JDs per batch
- **Complexity**: More complex than Bulk API
- **API Limits**: Subject to CSOD rate limiting
- **Memory Usage**: Higher memory for parallel processing

### Performance
- **Concurrency**: 150 max concurrent OU POSTs
- **Timeouts**: 120s timeout, 30s connect timeout
- **Limits**: 200 max connections, 150 keepalive connections
- **Throughput**: Higher than Bulk API for large batches

## Database Impact

### JobDescription Table
- **Partial Updates**: Only successful JDs marked `PROCESSED`
- **Failed JDs**: Remain `NOT_PROCESSED` for future retry
- **Timestamp**: Updates `updated_at` for successful JDs only

### ImportPipelineRun Table
- **Detailed Results**: Stores per-JD success/failure details
- **Result Details**: JSON with comprehensive error information
- **Outcome**: Success only if ALL JDs succeed

## Streaming Interface

### Event Types
1. **`start`**: Pipeline initialization with total count
2. **`row_done`**: Individual JD completion (success/failure)
3. **`complete`**: Final results with summary

### Usage Pattern
```python
async for event in pipeline.run_streaming(credential_id, user_id):
    if event["event"] == "start":
        print(f"Starting {event['total']} JDs")
    elif event["event"] == "row_done":
        status = "✅" if event["ok"] else "❌"
        print(f"{status} JD {event['job_description_id']}")
    elif event["event"] == "complete":
        print(f"Done: {event['succeeded']} success, {event['failed']} failed")
```

## Comparison with Bulk API

| Feature | Bulk API | Foundational API |
|---------|----------|------------------|
| **Processing** | All-or-nothing batch | Individual with partial success |
| **Concurrency** | Single client | 150 parallel requests |
| **Progress** | No real-time updates | Streaming events |
| **Success Criteria** | Error report must be clean | Individual JD success |
| **Retry Logic** | Pipeline-level retry | Per-JD retry with backoff |
| **Error Detail** | CSV error report | Per-JD error details |
| **Batch Size** | All pending JDs | Max 150 JDs |
| **Wait Time** | Fixed 300s wait | Immediate processing |

## Usage Pattern

```python
# Basic usage
pipeline = FoundationalAPIPipeline(
    record_limit=100,
    created_at_sort="desc",
    import_run_id=arq_job_id  # Optional
)
result = await pipeline.run(credential_id, user_id)

# Streaming usage
async for event in pipeline.run_streaming(credential_id, user_id):
    handle_progress_event(event)
```

## Summary

The Foundational API pipeline provides sophisticated, granular JD migration with real-time progress tracking and partial success handling. It's ideal for scenarios where individual JD success is important and users need visibility into the migration process. The parallel processing and intelligent retry logic make it more resilient and performant than the Bulk API, though with increased complexity.
