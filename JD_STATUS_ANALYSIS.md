# JD Status: When Does It Become "pushed_to_csod"?

## Overview
The JD (Job Description) status changes to **"pushed_to_csod"** when a JD is **successfully pushed to CSOD** (Cornerstone OnDemand) through either the **Foundation Pipeline** or **Bulk Pipeline**.

---

## Two Pipelines That Set "pushed_to_csod" Status

### 1. **Foundation Pipeline** (`/app/routers/foundation_pipeline.py`)

#### Conditions for Status Change to "pushed_to_csod":

**File:** `app/routers/foundation_pipeline.py`, lines 301-312

```python
# 2) On success, also update the JD row regardless of OU ID availability
if result.status == "success":
    await db.execute(
        update(JobDescriptionModel)
        .where(JobDescriptionModel.id == uuid.UUID(result.jd_id))
        .values(
            csod_ou_id=str(result.ou_id) if result.ou_id else None,
            csod_pushed_at=result.created_at or datetime.now(timezone.utc),
            status="pushed_to_csod",
        )
    )
    logger.info(f"JD {result.jd_id} → stamped csod_ou_id={result.ou_id}, status=pushed_to_csod")
```

**When `result.status == "success"`:**

The JD status becomes "pushed_to_csod" when:
1. **JD is fetched successfully** from TalentForge
2. **OU (Organizational Unit) is created in CSOD**
3. **OU creation is verified** via GET request to CSOD API
4. **No errors occur** during the above stages

#### Success Path in Foundation Pipeline:

1. **Fetch JD** → Success (line ~95)
2. **Check JD lengths** → Pass validation (line ~120)
3. **Format JD to HTML** → Success (line ~145)
4. **Create OU in CSOD** → HTTP 2xx response with OU ID (line ~175)
5. **Verify OU creation** → GET request returns 200 (line ~200)
6. **result.status = "success"** ✓
7. **JD status set to "pushed_to_csod"** ✓

---

### 2. **Bulk Pipeline** (`/app/routers/bulk_pipeline.py`)

#### Conditions for Status Change to "pushed_to_csod":

**File:** `app/routers/bulk_pipeline.py`, lines 327-330

```python
# Update JD rows for successful pushes
if all_successful_ids:
    await db.execute(update(JobDescriptionModel).where(JobDescriptionModel.id.in_([uuid.UUID(j) for j in all_successful_ids]))
    .values(csod_pushed_at=now,status="pushed_to_csod"))
```

**When all_successful_ids is NOT empty:**

The JD status becomes "pushed_to_csod" when:
1. **JD successfully loaded into CSOD bulk import job**
2. **CSOD returns the JD ID in the success list**
3. **No errors during bulk import process**

#### Success Path in Bulk Pipeline:

1. **JDs are batched** (DEFAULT_CHUNK_SIZE = 100)
2. **Create bulk import job in CSOD** (line ~82)
3. **Upload all JDs** to the CSOD bulk job
4. **Poll CSOD** for report completion (line ~245)
5. **Parse CSOD report** → Identify successfully loaded JD IDs
6. **Collect successful JD IDs** in `all_successful_ids` list
7. **Update JD rows** with `csod_pushed_at` and `status="pushed_to_csod"`

---

## Failure Cases (Status NOT Changed)

### Foundation Pipeline - When Status Stays Unchanged:

The status does **NOT** become "pushed_to_csod" if:

1. **stage_of_failure = "fetch"**
   - JD not found in TalentForge (line ~99)

2. **stage_of_failure = "length_check"**
   - JD content doesn't meet length requirements (line ~120)

3. **stage_of_failure = "format"**
   - HTML formatting fails (line ~145)

4. **stage_of_failure = "csod_create"**
   - CSOD HTTP error (4xx/5xx) (line ~230)
   - CSOD returns 2xx but NO OU ID (line ~215)
   - Network error after max retries (line ~249)

5. **stage_of_failure = "csod_verify"**
   - OU verification GET request fails (line ~209)
   - Returns non-200 status code

### Bulk Pipeline - When Status Stays Unchanged:

The status does **NOT** become "pushed_to_csod" if:

1. **JD is in failure_breakdown** (line ~299)
   - CSOD returned an error during import

2. **JD is in pending_jd_ids** (line ~291)
   - Status unknown after bulk import completion

---

## Database Constraints

**File:** `app/models/models.py`, line 165

```python
CheckConstraint("status IN ('draft','final','in_review','approved','declined','pushed_to_csod','push_to_csod')", 
                name="check_jd_status")
```

Valid JD statuses:
- `draft` - Initial state
- `final` - JD finalized
- `in_review` - Under review
- `approved` - Approved
- `declined` - Rejected
- `pushed_to_csod` - ✓ **Successfully pushed to CSOD**
- `push_to_csod` - Legacy/deprecated status (unused in current code)

---

## Fields Stamped When Status Becomes "pushed_to_csod"

When status changes to "pushed_to_csod", these JD fields are also updated:

| Field | Set By | Description |
|-------|--------|-------------|
| `status` | Foundation/Bulk | Changed to "pushed_to_csod" |
| `csod_pushed_at` | Foundation/Bulk | Timestamp of successful push (UTC) |
| `csod_ou_id` | Foundation Only | CSOD OU ID (Organizational Unit ID) |

---

## Summary

**The JD status becomes "pushed_to_csod" when:**

✅ **Foundation Pipeline:** JD successfully creates an OU in CSOD AND OU creation is verified
✅ **Bulk Pipeline:** JD successfully loads into CSOD bulk import AND appears in success list

**Key Requirement:** The CSOD API must return a **successful response** (HTTP 2xx) AND the JD must be listed in the success results.

---

## Related Validation

**File:** `app/services/candidate_user_service.py`

```python
if jd.status not in ["approved", "pushed_to_csod"]:
    raise AppValidationError(f"Only approved or pushed_to_csod JDs can be assigned for sign-off...")
```

Only JDs with status "approved" or "pushed_to_csod" can be assigned for candidate sign-off.
