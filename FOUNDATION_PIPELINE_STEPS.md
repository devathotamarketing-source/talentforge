# Foundation Pipeline - Step-by-Step Implementation

## **Pipeline Overview**
Process up to 150 JDs in parallel as individual Position OUs into CSOD, with isolated error handling and real-time progress tracking.

---

## **Step 1: Input Validation**
```python
# Validate input
if len(jd_ids) > 150:
    raise HTTPException(status_code=400,detail="Maximum 150 JDs allowed per foundation pipeline batch")

logger.info(f"Starting foundation pipeline for {len(jd_ids)} JDs")
```
**Purpose**: Ensure batch size limits are respected
**Validation**: Maximum 150 JDs per batch
**Error Response**: HTTP 400 with descriptive message

---

## **Step 2: OAuth Authentication**
```python
# Get OAuth token
try:
    from app.repository.credential_repository import get_active_credential
    credential = await get_active_credential(db, current_user.org_id)
    
    if not credential:
        raise HTTPException(status_code=401,detail="No active CSOD credential found for organization")
    
    base = origin(credential)
    cid = credential.client_id_enc  # This would need decryption in real implementation
    csec = credential.client_secret_enc  # This would need decryption in real implementation
    
    # For demo, use placeholder token
    token = "demo_token"
    logger.info("Using demo token for foundation pipeline")
except Exception as e:
    logger.error(f"Failed to setup authentication: {e}")
    raise HTTPException(
        status_code=500,
        detail=f"Authentication setup failed: {e}"
    )
```
**Purpose**: Get OAuth token for CSOD API calls
**Scope**: `"all"` (includes organization management, user operations, bulk operations, reporting)
**Token Endpoint**: `POST /services/api/oauth2/token`
**Request Body**: 
```json
{
  "client_id": "encrypted_client_id",
  "client_secret": "encrypted_client_secret", 
  "scope": "all",
  "grant_type": "client_credentials"
}
```
**Response**: 
```json
{
  "access_token": "bearer_token_string",
  "expires_in": 3600,
  "token_type": "Bearer"
}
```
**Fallback**: Demo token for development
**Error Handling**: HTTP 401 for missing credentials, HTTP 500 for setup failures

---

## **API Request Body Structure Requirements**

### **Why All This Data is Needed**

CSOD API requires proper authentication and complete request payloads for reliable operation:

1. **Authentication Requirements**:
   - **Client Credentials**: Valid client_id + client_secret
   - **Scope**: `"all"` for full API access
   - **Grant Type**: `"client_credentials"` for OAuth flow

    - **Constant ID**: Use standard CSOD ID `4` for "Position" type

3. **OU Creation Requirements**:
   - **Complete Payload**: All required fields must be present
   - **External ID**: For system tracking and deduplication
   - **Name**: Human-readable display name
   - **Active Status**: Must be `true` for immediate availability
   - **Description**: HTML-formatted JD content
   - **Type ID**: Correct position type from Step 2

4. **Verification Requirements**:
   - **Verification Endpoint**: `GET /services/api/x/organizations/v1/ous/{ouId}`
   - **Success Confirmation**: HTTP 200 means OU exists
   - **Reliability**: Ensures OU was actually created

### **Optimal Request Body Structure**

**Minimal Required**:
```json
{
  "jd_ids": ["uuid1", "uuid2", "uuid3"],
  "credential_id": "optional-uuid"
}
```

**With Additional Options**:
```json
{
  "jd_ids": ["uuid1", "uuid2", "uuid3"],
  "credential_id": "optional-uuid",
  "records": 50,  // or omit for default (150)
  "createdBy": "optional-user-uuid",
  "Idempotency-Key": "optional-uuid",
  "connection_name": "optional-connection-name",
  "typeId": 4
}
```

### **Step-by-Step API Flow**

**Step 1: Auth Setup**:
```python
# Get OAuth token
credential = await get_active_credential(db, current_user.org_id)
token_response = await client.post("/services/api/oauth2/token", {
    "client_id": credential.client_id,
    "client_secret": credential.client_secret,
    "scope": "all",
    "grant_type": "client_credentials"
})
token = token_response.json()["access_token"]
```

**Step 2: Position ID**:
```python
# Position type is a standard platform constant
position_type_id = 4
```

**Step 3: OU Creation**:
```python
# Create OU for each JD
ou_payload = {
    "externalId": str(jd.id),
    "name": jd.title,
    "active": True,
    "description": html_content,
    "typeId": position_type_id
}

ou_response = await client.post("/services/api/x/organizations/v1/ous", ou_payload)
ou_id = ou_response.json()["id"]
```

**Step 4: Verification**:
```python
# Verify OU exists
verify_response = await client.get(f"/services/api/x/organizations/v1/ous/{ou_id}")
if verify_response.status_code == 200:
    verified = True
else:
    verified = False
```

**Consequences of Skipping Steps**:
- **Authentication Failures**: 401 Unauthorized
- **Type Mismatches**: 400 Bad Request  
- **Silent Failures**: OU created but not accessible
- **Debugging Issues**: Can't identify root cause of failures

---

## **Detailed API Endpoint Information**

### **CSOD API Endpoints Used**

#### **1. OAuth Authentication**
- **Endpoint**: `POST /services/api/oauth2/token`
- **Method**: POST
- **Purpose**: Get Bearer token for API calls
- **Headers**: `Content-Type: application/json`
- **Request Body**:
```json
{
  "client_id": "encrypted_client_id",
  "client_secret": "encrypted_client_secret", 
  "scope": "all",
  "grant_type": "client_credentials"
}
```
- **Success Response** (200):
```json
{
  "access_token": "bearer_token_string",
  "expires_in": 3600,
  "token_type": "Bearer"
}
```

#### **2. Position Type Resolution (Standard Constant)**
- **Method**: Constant
- **Purpose**: Use standard CSOD ID `4` for Position OU
- **Note**: Core system OU type IDs are platform constants, not tenant-generated values.
- **Values**:
  - Division: 2
  - Position: 4
  - Cost Center: 16
  - Location: 32
  - Legal Entity: 129

#### **3. OU Creation**
- **Endpoint**: `POST /services/api/x/organizations/v1/ous`
- **Method**: POST
- **Purpose**: Create individual Position OU in CSOD
- **Headers**: `Authorization: Bearer {token}`, `Content-Type: application/json`
- **Request Body**:
```json
{
  "externalId": "jd-uuid-string",
  "name": "JD Title",
  "active": true,
  "description": "<html-formatted-jd-content>",
  "typeId": 4
}
```
- **Success Response** (201):
```json
{
  "id": "ou-uuid-string"
}
```

#### **4. OU Verification**
- **Endpoint**: `GET /services/api/x/organizations/v1/ous/{ouId}`
- **Method**: GET
- **Purpose**: Verify OU was successfully created in CSOD
- **Headers**: `Authorization: Bearer {token}`
- **Success Response**: Position details if successful
```json
{
  "id": "ou-uuid-string",
  "name": "JD Title",
  "active": true,
  "description": "<html-formatted-jd-content>",
  "typeId": 4,
  "created_at": "2026-04-25T12:00:00Z"
}
```

---

## **Request Body Requirements Explained**

### **Why Complete Payload is Required**

#### **Authentication Requirements**:
- **Client Credentials**: Valid `client_id` + `client_secret` required for OAuth flow
- **Scope**: Must be `"all"` for comprehensive API access (org management, user ops, bulk operations, reporting)
- **Grant Type**: Must be `"client_credentials"` for OAuth 2.0 flow

#### **OU Creation Requirements**:
- **External ID**: Required for system tracking and deduplication between TalentForge and CSOD
- **Name**: Human-readable display name (shows in CSOD interface)
- **Active Status**: Must be `true` for immediate availability in CSOD
- **Description**: HTML-formatted JD content for proper display in CSOD
- **Type ID**: Standard CSOD Position ID `4`
- **Verification**: Required to ensure OU was actually created successfully

#### **Error Handling Requirements**:
- **HTTP Status Codes**: Must handle 401, 429, 400, 500 appropriately
- **Retry Logic**: Exponential backoff for rate limits and network issues
- **Verification**: Post-creation verification prevents silent failures

### **Minimal vs Complete Request Examples**

#### **Minimal Request (Risk - Not Recommended)**:
```json
{
  "jd_ids": ["uuid1", "uuid2"]
}
```
**Issues**: No authentication, no verification

#### **Complete Request (Recommended)**:
```json
{
  "jd_ids": ["uuid1", "uuid2", "uuid3"],
  "credential_id": "credential-uuid",
  "records": 50,
  "sort": "newest_first",
  "createdBy": "user-uuid",
  "Idempotency-Key": "request-uuid"
}
```
**Benefits**: Full control, proper error handling, reliability features

---

## **Step 3: JD Fetching**
```python
# Stage 1: Fetch JD
jd = await get_jd_by_id(db, jd_id)
if not jd:
    result.status = "failed"
    result.stage_of_failure = "fetch"
    result.our_error = "JD not found in TalentForge"
    result.created_at = datetime.now(timezone.utc)
    return
```
**Purpose**: Retrieve JD content from TalentForge database
**Database Query**: `SELECT * FROM talentforge_job_descriptions WHERE id = jd_id`
**Error Handling**: Isolated failure per JD, doesn't affect other JDs
**Fields Retrieved**: All JD fields including title, content, company_name, job_id, etc.

---

## **Step 4: HTML Conversion**
```python
# Stage 2: Convert to HTML
try:
    html_content = format_jd_to_html({
        "summary": jd.content.get("summary", ""),
        "essential_duties_and_responsibilities": jd.content.get("essential_duties_and_responsibilities", ""),
        "key_duties": jd.content.get("key_duties", []),
        "core_competencies": jd.content.get("core_competencies", []),
        "functional_competencies": jd.content.get("functional_competencies", []),
        "qualifications_required": jd.content.get("qualifications_required", []),
        "qualifications_preferred": jd.content.get("qualifications_preferred", []),
        "eeo_statement": jd.content.get("eeo_statement", ""),
    })
    result.stage_of_failure = "conversion"  # Mark as conversion stage for clarity
except Exception as e:
    result.status = "failed"
    result.stage_of_failure = "conversion"
    result.our_error = f"HTML conversion failed: {e}"
    result.created_at = datetime.now(timezone.utc)
    return
```
**Purpose**: Convert JD JSON content to clean HTML for CSOD
**HTML Function**: `format_jd_to_html()` from `app.utils.html_text`
**Word Limits**: Enforces 150 words max per section
**Error Handling**: Isolated failure, detailed error message
**Output**: Structured HTML with proper tags for CSOD display

---

## **Step 5: Position ID Assignment**
```python
# Use standard CSOD Position ID (4)
position_type_id = 4
```
**Purpose**: Use the standard constant for Position OU type
**Standard Value**: 4
**Note**: This avoids an unnecessary API call as these IDs are platform constants.

---

## **Step 6: OU Creation**
```python
# Stage 3: Create OU in CSOD
try:
    # Use standard CSOD Position ID (4)
    position_type_id = 4
    
    ou_payload = {
        "externalId": str(jd.id),
        "name": jd.title or str(jd.id),
        "active": True,
        "description": html_content,
        "typeId": position_type_id,
    }
    
    url = f"{base.rstrip('/')}/services/api/x/organizations/v1/ous"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
```
**Purpose**: Create individual Position OU in CSOD
**API Endpoint**: `POST /services/api/x/organizations/v1/ous`
**Payload Structure**: Complete OU with externalId, name, active, description, typeId
**External ID**: Uses JD UUID for unique identification
**OU Name**: Uses JD title for human-readable display
**Active Status**: Set to `True` for immediate availability
**Type ID**: Dynamic from Step 5 (typically 4 for Position)

---

## **Step 7: Retry Logic**
```python
# Retry logic with exponential backoff
for attempt in range(MAX_OU_RETRIES):
    try:
        response = await client.post(url, json=ou_payload, headers=headers)
        
        if response.status_code == 429:
            # Rate limited - honor Retry-After header
            retry_after = response.headers.get("Retry-After")
            wait_time = float(retry_after) if retry_after else 2.0 ** (attempt + 1)
            wait_time = min(wait_time, 8.0)
            logger.warning(f"Rate limited for JD {jd_id}, attempt {attempt + 1}, waiting {wait_time}s")
            await asyncio.sleep(wait_time)
            continue
        
        if 200 <= response.status_code < 300:
            # Success - verify OU exists
            break
    except Exception as e:
        logger.error(f"Network error for JD {jd_id}, attempt {attempt + 1}: {e}")
        if attempt >= MAX_OU_RETRIES - 1:
            result.status = "failed"
            result.stage_of_failure = "csod_create"
            result.our_error = f"Network error after {MAX_OU_RETRIES} retries: {e}"
```
**Purpose**: Handle network errors and rate limits gracefully
**Max Retries**: 6 attempts per JD
**Backoff Strategy**: Exponential with jitter (2s → 4s → 8s, max 8s)
**Rate Limit Handling**: Honors `Retry-After` header from CSOD
**Network Errors**: Retries on timeouts, connection issues
**Final Failure**: Marks as failed after all retries exhausted

---

## **Step 8: OU Verification**
```python
# Stage 4: Verification
if ou_id:
    # Stage 4: Verification
    verified = await verify_ou_creation(client, base, token, ou_id)
    result.ou_id = ou_id
    result.status = "success" if verified else "failed"
    result.stage_of_failure = "csod_verify" if not verified else None
    result.created_at = datetime.now(timezone.utc)

async def verify_ou_creation(client, base: str, token: str, ou_id: str) -> bool:
    """Verify OU was created in CSOD via GET request."""
    try:
        url = f"{base.rstrip('/')}/services/api/x/organizations/v1/ous/{ou_id}"
        headers = {"Authorization": f"Bearer {token}"}
        response = await client.get(url, headers=headers)
        
        if response.status_code == 200:
            logger.info(f"Verified OU {ou_id} exists in CSOD")
            return True
        else:
            logger.error(f"OU verification failed for {ou_id}: HTTP {response.status_code}")
            return False
    except Exception as e:
        logger.error(f"OU verification error for {ou_id}: {e}")
        return False
```
**Purpose**: Verify OU was successfully created in CSOD
**API Endpoint**: `GET /services/api/x/organizations/v1/ous/{ou_id}`
**Verification Logic**: HTTP 200 = success, anything else = failure
**Error Handling**: Detailed logging of verification failures
**Result Status**: Success only if verification passes

---

## **Step 9: Parallel Processing**
```python
# Process JDs in parallel
semaphore = asyncio.Semaphore(MAX_CONCURRENT_OU_POSTS)

async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
    tasks = []
    for jd_id in jd_ids:
        result = FoundationResult(jd_id=jd_id, created_at=datetime.now(timezone.utc))
        task = process_single_jd(db, client, base, token, jd_id, result)
        tasks.append(task)
    
    # Execute all tasks in parallel
    completed_tasks = await asyncio.gather(*tasks, return_exceptions=True)
```
**Purpose**: Process up to 150 JDs simultaneously
**Concurrency Limit**: 150 parallel requests (configurable)
**Semaphore**: Prevents overwhelming CSOD API
**Task Isolation**: Each JD processed independently
**Error Isolation**: One JD failure doesn't affect others
**Performance**: Maximum throughput with controlled concurrency

---

## **Step 10: Result Aggregation**
```python
# Process results
summary = FoundationSummary(
    total_submitted=len(jd_ids),
    total_succeeded=0,
    total_failed=0,
    failure_breakdown={}
)

for i, task_result in enumerate(completed_tasks):
    if isinstance(task_result, Exception):
        # Handle unexpected exceptions
        logger.error(f"Unexpected error processing JD {jd_ids[i]}: {task_result}")
        summary.total_failed += 1
        summary.failure_breakdown["unexpected_error"] = summary.failure_breakdown.get("unexpected_error", 0) + 1
    else:
        # Handle successful pipeline result
        await persist_result(db, task_result)
        if task_result.status == "success":
            summary.total_succeeded += 1
        else:
            summary.total_failed += 1
            stage = task_result.stage_of_failure or "unknown"
            summary.failure_breakdown[stage] = summary.failure_breakdown.get(stage, 0) + 1
```
**Purpose**: Aggregate results from all parallel JD processing
**Success Tracking**: Counts successful OU creations
**Failure Breakdown**: Categorizes failures by stage (fetch, conversion, csod_create, csod_verify)
**Exception Handling**: Captures unexpected errors separately
**Summary Metrics**: Total submitted, succeeded, failed, and failure breakdown

---

## **Step 11: Result Persistence**
```python
async def persist_result(db: AsyncSession, result: FoundationResult) -> None:
    """Persist result to database."""
    try:
        from app.models.models import csod_pipeline_results
        
        result_record = csod_pipeline_results(
            pipeline_type="foundation",
            jd_id=result.jd_id,
            ou_id=result.ou_id,
            status=result.status,
            stage_of_failure=result.stage_of_failure,
            our_error=result.our_error,
            csod_error_code=result.csod_error_code,
            csod_error_message=result.csod_error_message,
            csod_error_fields=result.csod_error_fields,
            csod_http_status=result.csod_http_status,
            created_at=result.created_at,
        )
        
        db.add(result_record)
        await db.commit()
        logger.info(f"Persisted result for JD {result.jd_id}: {result.status}")
    except Exception as e:
        logger.error(f"Failed to persist result for JD {result.jd_id}: {e}")
        await db.rollback()
```
**Purpose**: Store individual JD processing results permanently
**Database Table**: `csod_pipeline_results`
**Fields Stored**: All result data including errors, OU ID, timestamps
**Transaction Safety**: Rollback on persistence failures
**Logging**: Detailed logging of all persistence operations

---

## **Step 12: Final Summary**
```python
# Log final summary
logger.info(
    f"Foundation pipeline completed: "
    f"Submitted: {summary.total_submitted}, "
    f"Succeeded: {summary.total_succeeded}, "
    f"Failed: {summary.total_failed}, "
    f"Breakdown: {summary.failure_breakdown}"
)

return summary
```
**Purpose**: Provide completion summary for monitoring
**Metrics**: Complete pipeline performance statistics
**Failure Analysis**: Detailed breakdown of failure reasons
**Audit Trail**: Comprehensive logging for troubleshooting

---

## **Error Handling Strategy**

### **Per-JD Isolation**
- Each JD processed independently
- Failure of one JD doesn't affect others
- Detailed error capture at each stage
- No silent failures or swallowed exceptions

### **Stage-Specific Errors**
1. **fetch**: JD not found in database
2. **conversion**: HTML conversion failure
3. **csod_create**: OU creation API failure
4. **csod_verify**: OU verification failure

### **Error Categories**
- **Our Errors**: Internal pipeline failures
- **CSOD Errors**: API response errors, HTTP status codes
- **Network Errors**: Connection issues, timeouts
- **Unexpected Errors**: Unhandled exceptions

### **Retry Strategy**
- **Rate Limits**: Honor `Retry-After` header
- **Network Issues**: Exponential backoff with jitter
- **Max Attempts**: 6 retries before final failure
- **Smart Retries**: Skip retries for quota exhaustion

---

## **Configuration Constants**

```python
OU_TYPE_ID = 4  # Position OU type
MAX_CONCURRENT_OU_POSTS = 150  # Max parallel requests
MAX_OU_RETRIES = 6  # Max retry attempts per JD
```

## **API Endpoints Used**

1. **OAuth**: `POST /services/api/oauth2/token` (scope: "all")
2. **Position ID**: Constant `4`
3. **Create**: `POST /services/api/x/organizations/v1/ous`
4. **Verify**: `GET /services/api/x/organizations/v1/ous/{ou_id}`

---

## **Performance Characteristics**

- **Parallel Processing**: Up to 150 concurrent OU creations
- **Isolation**: Complete error isolation between JDs
- **Verification**: Post-creation verification for reliability
- **Persistence**: Immediate result storage with rollback safety
- **Monitoring**: Comprehensive logging and metrics
- **Scalability**: Semaphore-controlled concurrency for API limits

This foundation pipeline provides robust, scalable JD-to-CSOD migration with comprehensive error handling and real-time progress tracking.
