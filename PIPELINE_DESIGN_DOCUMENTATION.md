# Pipeline Design Documentation

## RESEARCH FINDINGS

### Existing Authentication Methods
- **OAuth Token Fetch**: `fetch_oauth_token()` in `app.core.csod_client.py`
  - Endpoint: `POST {base_url}/services/api/oauth2/token`
  - Uses client credentials grant type
  - Returns Bearer token for API calls
  - Handles token refresh and expiry

### Existing HTML Conversion Function
- **Location**: `app.utils.html_text.py`
- **Function**: `format_jd_to_html(content: dict, max_chars: int = 3990) -> str`
  - Converts JD JSON content to clean HTML for CSOD
  - Handles section formatting (Summary, EEO, etc.)
  - Enforces 3999 character limit after tag stripping
  - Validates template length before conversion

### Existing Database Models
- **JobDescription**: `app.models.models.py` (lines 87-140)
  - Contains all JD fields: title, company_name, job_id, content, etc.
  - Has `migration_status` field for tracking pipeline processing
  
- **User**: `app.models.models.py` (lines 34-60)
  - Contains user authentication and organization relationships
  
- **Organization**: `app.models.models.py` (lines 10-33)
  - Contains org structure and relationships

### Existing API Client Infrastructure
- **CSOD Client**: `app.core.csod_client.py`
  - Contains `httpx_to_pipeline()`, `status_to_pipeline()`, `body_preview()`
  - Handles HTTP errors and converts to PipelineError format
  - Supports retry logic and exponential backoff

### Existing Error Handling
- **PipelineError**: `app.core.custom_exception_codes.py`
  - Structured error codes (CFG-xxxx, NET-xxxx, BULK-xxxx, FND-xxxx)
  - Detailed error context and logging
- **Logging**: `app.core.logging.py`
  - Structured logging with `get_logger()`

### CSOD Edge API Specifications
From the provided API documentation, the key endpoints are:

#### Foundational API (Edge Import)
- **POST /services/api/x/organizations/v1/ous**: Create individual OUs
- **GET /services/api/x/organizations/v1/ous/{ouId}**: Verify OU creation
- **Type ID for Position OU**: 4 (fixed)
- **Required Fields**: `externalId`, `name`, `active`, `description`, `typeId`

#### Bulk API
- **POST /services/api/x/bulk-api/v1/jobs**: Create bulk job
- **POST /services/api/x/bulk-api/v1/imports/{importId}**: Upload data
- **GET /services/api/x/bulk-api/v1/imports/{importId}/report/errors**: Get error report
- **Max Records**: 1,000,000 per import
- **Max Payload Size**: 20 MB
- **Throttling**: 5 requests/minute for jobs, 30/minute for imports

## IMPLEMENTATION PLAN

### Pipeline Architecture
Both pipelines will be implemented as separate modules in `app/routers/` directory:

1. **foundation_pipeline.py** - Individual OU creation with parallel processing
2. **bulk_pipeline.py** - Bulk import with batch processing

Each pipeline will have:
- Independent router and endpoints
- Separate result storage logic  
- No shared state or queues
- Use existing authentication and HTML conversion utilities

### Database Schema for Results
Need to create a new table for pipeline results with these fields:
```sql
CREATE TABLE csod_pipeline_results (
    id UUID PRIMARY KEY,
    pipeline_type VARCHAR(20) NOT NULL,  -- 'foundation' or 'bulk'
    jd_id UUID NOT NULL,
    ou_id UUID NULL,  -- CSOD OU ID if successful
    status VARCHAR(20) NOT NULL,  -- 'success' or 'failed'
    stage_of_failure VARCHAR(50) NULL,  -- where failure occurred
    our_error TEXT NULL,  -- our internal error message
    csod_error_code VARCHAR(50) NULL,  -- CSOD error code
    csod_error_message TEXT NULL,  -- CSOD error message
    csod_error_fields JSON NULL,  -- CSOD error fields array
    csod_http_status INTEGER NULL,  -- HTTP status code
    batch_id VARCHAR(50) NULL,  -- for bulk pipeline only
    verified BOOLEAN DEFAULT FALSE,  -- GET verification result
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Error Handling Strategy
Every failure point will be captured with:
- **JD ID**: Which JD failed
- **Stage**: fetch/conversion/auth/csod_create/csod_verify
- **Our Error**: Internal pipeline error details
- **CSOD Error**: Full error response from CSOD
- **Timestamp**: When failure occurred
- **HTTP Status**: Response code from CSOD

### Next Steps
1. Create database migration for results table
2. Implement foundation_pipeline.py with parallel OU creation
3. Implement bulk_pipeline.py with batch processing
4. Add Pydantic models for request/response validation
5. Add router endpoints for both pipelines
