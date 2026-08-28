# Bulk API Pipeline Analysis Report

## Overview
The Bulk API pipeline (`BulkAPIPipeline`) handles job description migration to CSOD using the bulk import mechanism. It processes all pending JDs in a single batch operation.

## Step-by-Step Process

### 1. Initialization
```python
class BulkAPIPipeline:
    def __init__(self, status_wait_seconds=300.0, client_timeout=None, import_run_id=None)
```
- **Purpose**: Configure pipeline with timeout settings and optional import run ID
- **Key Parameters**:
  - `status_wait_seconds`: Time to wait after posting data before checking error report (default: 300s)
  - `client_timeout`: HTTP client timeout (default: 120s connect, 30s read)
  - `import_run_id`: Optional pre-existing run ID for ARQ job updates

### 2. Credential Validation
```python
async def _get_credential(self, session: AsyncSession, cred_id: uuid.UUID) -> Credential
```
- **Purpose**: Retrieve and validate CSOD credential
- **Validations**:
  - Credential exists
  - API type is `BulkAPI` (not Foundational)
- **Error Codes**: CFG-1001 (not found), CFG-1002 (wrong API type)

### 3. Data Preparation
```python
async def _get_pending_jds(self, session: AsyncSession) -> list[JobDescription]
```
- **Purpose**: Fetch all JDs with `migration_status = NOT_PROCESSED`
- **Query**: Selects non-deleted JDs pending migration
- **Returns**: List of JobDescription objects

```python
@staticmethod
def _ou_payload_row(jd: JobDescription) -> dict[str, Any]
```
- **Purpose**: Convert JD to CSOD OU payload format
- **Mapping**:
  - `ouRefId`: JD's job_id or UUID
  - `ouName`: Same as ouRefId
  - `active`: True
  - `ouDescription`: JD content (template or input_prompt)

### 4. OAuth Authentication
```python
access_token = await fetch_oauth_token(client, base, cid, csec)
```
- **Endpoint**: `POST {base_url}/services/api/oauth2/token`
- **Purpose**: Get Bearer token for API calls
- **Error Handling**: PipelineError on auth failures

### 5. Create Bulk Job
```python
create_body = {
    "label": f"JobDescriptionLoad from talentforge {timestamp}",
    "imports": [{
        "type": "ou.position",
        "include_protected_properties": False,
        "label": f"Pusing JD from Talent Forge _{timestamp}",
        "settings": {
            "datetime_culture": "en-US",
            "number_culture": "en-US",
            "AllowInactiveOuAndUser": False,
            "AllowReconcile": False,
            "use_default_when_missing": True,
            "default_culture": "en-US",
        }
    }]
}
```
- **Endpoint**: `POST {base_url}/services/api/x/bulk-api/v1/jobs`
- **Purpose**: Create bulk import job in CSOD
- **Response**: Contains `job_id` and `import_id`

### 6. Post JD Data
```python
p_url = f"{base}/services/api/x/bulk-api/v1/imports/{import_id}"
p_res = await client.post(p_url, json=ou_rows, headers=headers)
```
- **Endpoint**: `POST {base_url}/services/api/x/bulk-api/v1/imports/{import_id}`
- **Purpose**: Upload all JD data as OU rows
- **Data**: Array of OU payload objects
- **Success**: HTTP 200/201/202/204

### 7. Wait Period
```python
await asyncio.sleep(self._wait_s)  # Default 300 seconds
```
- **Purpose**: Allow CSOD time to process the bulk import
- **Configurable**: Via `status_wait_seconds` parameter

### 8. Fetch Error Report
```python
r_url = f"{base}/services/api/x/bulk-api/v1/imports/{import_id}/report/errors"
e_res = await client.get(r_url, headers={"Authorization": f"Bearer {access_token}"})
```
- **Endpoint**: `GET {base_url}/services/api/x/bulk-api/v1/imports/{import_id}/report/errors`
- **Purpose**: Get CSV error report from CSOD
- **Success**: HTTP 200/201

### 9. Parse Error Report
```python
@staticmethod
def _csod_error_report_is_clean(csv_text: str) -> tuple[bool, str | None]
```
- **Purpose**: Parse CSV error report to check for failures
- **Logic**:
  - Detect CSV dialect (comma or tab separated)
  - Find "Loaded" and "Errors" columns
  - Check each row for errors or failed loads
- **Returns**: (is_clean, error_message)

### 10. Update Database
```python
await session.execute(
    update(JobDescription)
    .where(JobDescription.id.in_(ids))
    .values(
        migration_status=MigrationStatus.PROCESSED,
        updated_at=datetime.now(timezone.utc),
    )
)
```
- **Purpose**: Mark all JDs as processed (only if error report is clean)
- **Condition**: Only successful if error report shows no failures

### 11. Persist Run Record
```python
async def _persist_run(self, session: AsyncSession, ...) -> ImportPipelineRun
```
- **Purpose**: Record pipeline execution details
- **Stored Fields**:
  - `import_id`: CSOD import ID
  - `import_name`: Human-readable label
  - `pipeline_type`: "BulkAPI"
  - `credential_id`: Used credential
  - `jds_in_batch`: Number of JDs processed
  - `outcome`: Success/Failure
  - `bulk_job_id`: CSOD job ID
  - `result_details`: Additional metadata
  - `status`: Succeeded/Failed

## Error Handling

### Pipeline Errors
- **CFG-1001**: Credential not found
- **CFG-1002**: Wrong API type (expected BulkAPI)
- **CFG-1003**: Decrypt failure
- **CFG-1004**: Invalid base_url
- **BULK-5xxx**: Bulk API specific errors

### HTTP Error Handling
- **OAuth failures**: Retries with exponential backoff
- **Network errors**: PipelineError with NET-200x codes
- **HTTP errors**: PipelineError with HTTP-300x codes
- **Bulk API errors**: PipelineError with BULK-5xxx codes

## Key Characteristics

### Advantages
- **Batch Processing**: Handles all pending JDs in one operation
- **Atomic**: Either all succeed or all fail (based on error report)
- **Simple**: Single flow with clear success/failure determination

### Limitations
- **All-or-Nothing**: If any JD fails, none are marked processed
- **Long Wait Time**: Fixed 300-second wait period
- **No Progress Visibility**: No real-time progress updates
- **CSV Parsing**: Relies on CSOD error report format

### Performance
- **Concurrent**: Single HTTP client with connection pooling
- **Timeouts**: 120s timeout, 30s connect timeout
- **Limits**: 100 max connections, 20 keepalive connections

## Database Impact

### JobDescription Table
- Updates `migration_status` to PROCESSED for all JDs (only on success)
- Updates `updated_at` timestamp

### ImportPipelineRun Table
- Inserts one record per pipeline execution
- Tracks bulk job ID, import ID, and outcome
- Stores detailed error information

## Usage Pattern

```python
pipeline = BulkAPIPipeline(
    status_wait_seconds=300.0,
    import_run_id=arq_job_id  # Optional
)
result = await pipeline.run(credential_id, user_id)
```

## Summary

The Bulk API pipeline provides a simple, all-or-nothing approach to JD migration. It's ideal for batch processing where atomicity is important, but lacks the granular progress tracking and partial success handling of the Foundational API.
