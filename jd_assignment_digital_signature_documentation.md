# JD Assignment Digital Signature Implementation

## 📋 Overview

The digital signature functionality has been updated to work with specific Job Description (JD) assignments instead of candidate profiles. When a candidate accepts a JD, the signature and terms acceptance are recorded in the `candidate_jd_assignments` table for that specific JD.

## 🗄️ Database Schema Updates

### New Fields Added to `talentforge_candidate_jd_assignments` table:

```sql
digital_signature_url VARCHAR(500) NULL COMMENT 'URL to uploaded signature image'
terms_accepted BOOLEAN NOT NULL DEFAULT FALSE COMMENT 'Terms and conditions acceptance status'
terms_accepted_at TIMESTAMP WITH TIME ZONE NULL COMMENT 'When terms were accepted'
signature_method VARCHAR(20) NULL COMMENT 'Method used: password or digital_signature'
```

### Updated Assignment Status:
- **Before**: `status = "pending"`
- **After**: `status = "accepted"` (when signature verification succeeds)

## 🚀 Updated API Endpoint

### POST `/candidate-users/verify-password` (Updated)

**Description**: Verify candidate password and record electronic signature for specific JD assignment with terms acceptance.

**Authentication**: Required (Bearer token)

**Request Body** (`VerifyPasswordRequest`):
```json
{
  "jd_id": "uuid-of-job-description",
  "password": "candidate_password",
  "terms_accepted": true,
  "signature_method": "password", // or "digital_signature"
  "digital_signature_url": "https://example.com/signatures/signature_123.jpg" // Required only if signature_method is "digital_signature"
}
```

**Response** (`VerifyPasswordResponse`):
```json
{
  "success": true,
  "message": "JD assignment accepted successfully using Password. Decision recorded.",
  "candidate_id": "uuid",
  "email": "candidate@example.com",
  "name": "John Doe",
  "jd_id": "uuid-of-job-description",
  "assignment_status": "accepted",
  "signature_method": "password",
  "terms_accepted_at": "2026-05-04T20:30:00Z",
  "digital_signature_url": null,
  "failed_attempts": 0
}
```

---

## 🔄 Updated Workflow Process

### Method 1: Password-Based JD Acceptance
1. User logs in with candidate credentials
2. User calls `POST /candidate-users/verify-password` with:
   - `jd_id`: Specific JD they want to accept
   - `password`: Their password
   - `terms_accepted`: `true`
   - `signature_method`: `"password"`
3. System verifies password and updates JD assignment
4. JD assignment status changes to "accepted"
5. Terms acceptance timestamp recorded for that assignment

### Method 2: Digital Signature JD Acceptance
1. User logs in with candidate credentials
2. User calls `POST /candidate-users/upload-signature` to upload signature image
3. User calls `POST /candidate-users/verify-password` with:
   - `jd_id`: Specific JD they want to accept
   - `password`: Their password
   - `terms_accepted`: `true`
   - `signature_method`: `"digital_signature"`
   - `digital_signature_url`: URL from upload step
4. System verifies password and links signature image to JD assignment
5. JD assignment status changes to "accepted"
6. Terms acceptance timestamp recorded for that assignment

---

## 📊 Database Changes

### Migration Applied
```sql
-- Migration: 572f0842ac31_add_digital_signature_fields_to_candidate_jd_assignments
ALTER TABLE talentforge_candidate_jd_assignments 
ADD COLUMN digital_signature_url VARCHAR(500) NULL,
ADD COLUMN terms_accepted BOOLEAN NOT NULL DEFAULT FALSE,
ADD COLUMN terms_accepted_at TIMESTAMP WITH TIME ZONE NULL,
ADD COLUMN signature_method VARCHAR(20) NULL;
```

### Model Updates
The `CandidateJDAssignment` model now includes:
```python
digital_signature_url: Mapped[str | None]
terms_accepted: Mapped[bool]
terms_accepted_at: Mapped[datetime | None]
signature_method: Mapped[str | None]
```

### Assignment Status Flow
1. **Assigned**: `status = "pending"`
2. **Accepted**: `status = "accepted"` (after signature verification)
3. **Completed**: `status = "completed"` (when JD work is done)

---

## 🛡️ Security Features

### JD-Specific Security
- Signature is linked to specific JD assignment
- Candidates can only accept JDs assigned to them
- Each JD acceptance is recorded separately
- Audit trail per JD assignment

### Password Security
- Password verification using bcrypt hashing
- Failed attempt tracking (max 3 attempts)
- Account lockout after failed attempts
- Failed attempt reset on successful verification

### Data Validation
- Terms acceptance is mandatory per JD
- Signature method validation
- Digital signature URL required for digital_signature method
- Proper error handling and logging

---

## 🧪 Testing Scenarios

### Test Case 1: Accept JD with Password
```bash
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_id": "jd-uuid-123",
    "password": "user_password",
    "terms_accepted": true,
    "signature_method": "password"
  }'
```

### Test Case 2: Accept JD with Digital Signature
```bash
# Step 1: Upload signature
curl -X POST "http://localhost:8000/candidate-users/upload-signature" \
  -H "Authorization: Bearer <token>" \
  -F "file=@signature.jpg"

# Step 2: Accept JD with digital signature
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_id": "jd-uuid-123",
    "password": "user_password",
    "terms_accepted": true,
    "signature_method": "digital_signature",
    "digital_signature_url": "/static/uploads/digital_signatures/uuid.jpg"
  }'
```

### Test Case 3: Invalid JD Assignment
```bash
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "jd_id": "non-existent-jd-uuid",
    "password": "user_password",
    "terms_accepted": true,
    "signature_method": "password"
  }'
# Expected: 404 Not Found - JD assignment not found
```

---

## 📈 Benefits

1. **JD-Specific Tracking**: Each JD acceptance is recorded separately
2. **Audit Trail**: Complete record per JD assignment
3. **Flexible Acceptance**: Candidates can accept specific JDs
4. **Status Management**: Clear assignment status progression
5. **Compliance**: Proper electronic signature records per JD

---

## 🔍 Monitoring and Logging

### Key Events to Monitor
- JD assignment acceptance events
- Digital signature uploads per JD
- Terms acceptance per JD assignment
- Assignment status changes
- Failed verification attempts

### Log Messages
- `JD assignment accepted successfully using {method}`
- `Digital signature uploaded for JD {jd_id}`
- `Terms accepted for JD assignment {assignment_id}`
- `JD assignment status changed to accepted`

---

## 🚀 Future Enhancements

1. **Bulk JD Acceptance**: Accept multiple JDs at once
2. **Conditional Acceptance**: Accept with specific conditions
3. **Signature Templates**: Different signature templates per JD
4. **Expiry Management**: JD acceptance expiry dates
5. **Rejection Tracking**: Track JD rejections with reasons

---

## 📞 Support

For any issues with the JD assignment digital signature functionality:
1. Check server logs for detailed error messages
2. Verify JD assignment exists for the candidate
3. Ensure proper authentication with valid JWT token
4. Validate API request format and required fields
