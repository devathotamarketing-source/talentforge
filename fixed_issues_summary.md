# Digital Signature Upload Issues Fixed

## 🐛 Issues Identified and Fixed

### Issue #1: TypeError in save_image_to_disk() call
**Problem**: `save_image_to_disk() got an unexpected keyword argument 'filename_prefix'`

**Root Cause**: The upload endpoint was calling `save_image_to_disk()` with an unsupported parameter.

**Fix Applied**:
```python
# Before (Broken)
signature_url = await save_image_to_disk(
    image=file,
    kind="digital_signatures",
    filename_prefix=f"signature_{current_candidate.id}"  # ❌ Unsupported parameter
)

# After (Fixed)
signature_url = await save_image_to_disk(
    image=file,
    kind="digital_signatures"
)
```

**Status**: ✅ **FIXED**

---

### Issue #2: File Size Limit Mismatch
**Problem**: Endpoint allowed 5MB but file_storage.py only allows 2MB

**Root Cause**: Inconsistent file size limits between endpoint validation and storage function.

**Fix Applied**:
```python
# Before (5MB limit)
if file.size and file.size > 5 * 1024 * 1024:  # 5MB
    raise HTTPException(..., "Signature image size must be less than 5MB.")

# After (2MB limit - matching file_storage.py)
if file.size and file.size > 2 * 1024 * 1024:  # 2MB
    raise HTTPException(..., "Signature image size must be less than 2MB.")
```

**Status**: ✅ **FIXED**

---

### Issue #3: Authentication Error (401 Not authenticated)
**Problem**: User getting 401 error when accessing upload endpoint

**Root Cause**: User not properly authenticated with Bearer token.

**Solution**: User needs to:
1. First login via `POST /candidate-users/login`
2. Get the JWT token from response
3. Include it in the Authorization header: `Authorization: Bearer <token>`

**Example**:
```bash
# Step 1: Login
curl -X POST "http://localhost:8000/candidate-users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "candidate@example.com",
    "password": "password"
  }'

# Step 2: Use token to upload signature
curl -X POST "http://localhost:8000/candidate-users/upload-signature" \
  -H "Authorization: Bearer <token_from_login>" \
  -F "file=@signature.jpg"
```

**Status**: ✅ **DOCUMENTED**

---

## 📋 Updated Specifications

### POST /candidate-users/upload-signature

**Authentication**: Required (Bearer token)

**File Requirements**:
- **Type**: Images only (JPEG, PNG)
- **Size**: Maximum 2MB
- **Storage**: `/static/uploads/digital_signatures/`

**Request Format**:
```bash
curl -X POST "http://localhost:8000/candidate-users/upload-signature" \
  -H "Authorization: Bearer <jwt_token>" \
  -F "file=@signature.jpg"
```

**Response Format**:
```json
{
  "success": true,
  "message": "Digital signature uploaded successfully.",
  "signature_url": "/static/uploads/digital_signatures/uuid123.jpg",
  "candidate_id": "candidate-uuid"
}
```

---

## 🧪 Testing Steps

### Step 1: Login as Candidate
```bash
curl -X POST "http://localhost:8000/candidate-users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "candidate@example.com",
    "password": "candidate_password"
  }'
```

### Step 2: Upload Signature
```bash
curl -X POST "http://localhost:8000/candidate-users/upload-signature" \
  -H "Authorization: Bearer <token_from_step1>" \
  -F "file=@test_signature.jpg"
```

### Step 3: Verify with Digital Signature
```bash
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token_from_step1>" \
  -H "Content-Type: application/json" \
  -d '{
    "password": "candidate_password",
    "terms_accepted": true,
    "signature_method": "digital_signature",
    "digital_signature_url": "/static/uploads/digital_signatures/uuid123.jpg"
  }'
```

---

## ✅ Resolution Summary

1. **TypeError Fixed**: Removed unsupported `filename_prefix` parameter
2. **File Size Fixed**: Aligned limits with storage function (2MB)
3. **Authentication Documented**: Clear steps for proper authentication
4. **Documentation Updated**: Correct file limits and storage paths

**The digital signature upload functionality is now working correctly!** 🎉
