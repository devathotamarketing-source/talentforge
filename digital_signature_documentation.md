# Digital Signature Implementation Documentation

## 📋 Overview

The system now supports both password-based and digital signature verification for candidates, along with terms and conditions acceptance. This implementation provides a flexible electronic signature solution that can handle both traditional password verification and uploaded signature images.

## 🗄️ Database Schema

### New Fields Added to `talentforge_candidate_users` table:

```sql
digital_signature_url VARCHAR(500) NULL COMMENT 'URL to uploaded signature image'
terms_accepted BOOLEAN NOT NULL DEFAULT FALSE COMMENT 'Terms and conditions acceptance status'
terms_accepted_at TIMESTAMP WITH TIME ZONE NULL COMMENT 'When terms were accepted'
signature_method VARCHAR(20) NULL COMMENT 'Method used: password or digital_signature'
```

## 🚀 API Endpoints

### 1. POST `/candidate-users/verify-password` (Enhanced)

**Description**: Verify candidate password and record electronic signature with terms acceptance.

**Authentication**: Required (Bearer token)

**Request Body** (`VerifyPasswordRequest`):
```json
{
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
  "message": "Signature verified successfully using Password. Decision recorded.",
  "candidate_id": "uuid",
  "email": "candidate@example.com",
  "name": "John Doe",
  "signature_method": "password",
  "terms_accepted_at": "2026-05-04T19:30:00Z",
  "digital_signature_url": null,
  "failed_attempts": 0
}
```

**Signature Methods**:
- `password`: Traditional password-based signature
- `digital_signature`: Uploaded signature image verification

**Error Responses**:
- 400 Bad Request: Terms not accepted, invalid signature method, missing digital_signature_url
- 403 Forbidden: Invalid password, account locked
- 500 Internal Server Error: Database or processing error

---

### 2. POST `/candidate-users/upload-signature` (New)

**Description**: Upload digital signature image for the candidate.

**Authentication**: Required (Bearer token)

**Request**: Multipart form data with file upload
- `file`: Image file (JPEG, PNG, etc.)

**Response**:
```json
{
  "success": true,
  "message": "Digital signature uploaded successfully.",
  "signature_url": "/static/uploads/digital_signatures/signature_uuid_123.jpg",
  "candidate_id": "uuid"
}
```

**File Validation**:
- **Type**: Only image files allowed (JPEG, PNG)
- **Size**: Maximum 2MB
- **Storage**: Saved to `static/uploads/digital_signatures/` directory

**Error Responses**:
- 400 Bad Request: Invalid file type, file too large
- 500 Internal Server Error: Upload failed

---

## 🔄 Workflow Process

### Method 1: Password-Based Signature
1. User logs in with candidate credentials
2. User calls `POST /candidate-users/verify-password` with:
   - `password`: Their password
   - `terms_accepted`: `true`
   - `signature_method`: `"password"`
3. System verifies password and records signature
4. Terms acceptance timestamp is recorded

### Method 2: Digital Signature Image
1. User logs in with candidate credentials
2. User calls `POST /candidate-users/upload-signature` to upload signature image
3. User calls `POST /candidate-users/verify-password` with:
   - `password`: Their password
   - `terms_accepted`: `true`
   - `signature_method`: `"digital_signature"`
   - `digital_signature_url`: URL from upload step
4. System verifies password and links signature image
5. Terms acceptance timestamp is recorded

---

## 🛡️ Security Features

### Password Security
- Password verification using bcrypt hashing
- Failed attempt tracking (max 3 attempts)
- Account lockout after failed attempts
- Failed attempt reset on successful verification

### File Upload Security
- File type validation (images only)
- File size limits (5MB max)
- Secure file storage with unique naming
- Organization-scoped file storage

### Data Validation
- Terms acceptance is mandatory
- Signature method validation
- Digital signature URL required for digital_signature method
- Proper error handling and logging

---

## 📊 Database Changes

### Migration Applied
```sql
-- Migration: d43412643598_add_digital_signature_fields_to_candidate_users
ALTER TABLE talentforge_candidate_users 
ADD COLUMN digital_signature_url VARCHAR(500) NULL,
ADD COLUMN terms_accepted BOOLEAN NOT NULL DEFAULT FALSE,
ADD COLUMN terms_accepted_at TIMESTAMP WITH TIME ZONE NULL,
ADD COLUMN signature_method VARCHAR(20) NULL;
```

### Model Updates
The `CandidateUser` model now includes:
```python
digital_signature_url: Mapped[str | None]
terms_accepted: Mapped[bool]
terms_accepted_at: Mapped[datetime | None]
signature_method: Mapped[str | None]
```

---

## 🧪 Testing Scenarios

### Test Case 1: Password-Based Signature
```bash
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "password": "user_password",
    "terms_accepted": true,
    "signature_method": "password"
  }'
```

### Test Case 2: Digital Signature Upload
```bash
# Step 1: Upload signature
curl -X POST "http://localhost:8000/candidate-users/upload-signature" \
  -H "Authorization: Bearer <token>" \
  -F "file=@signature.jpg"

# Step 2: Verify with digital signature
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "password": "user_password",
    "terms_accepted": true,
    "signature_method": "digital_signature",
    "digital_signature_url": "https://example.com/static/digital_signatures/signature_uuid.jpg"
  }'
```

### Test Case 3: Terms Not Accepted
```bash
curl -X POST "http://localhost:8000/candidate-users/verify-password" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "password": "user_password",
    "terms_accepted": false,
    "signature_method": "password"
  }'
# Expected: 400 Bad Request - Terms must be accepted
```

---

## 🔧 Frontend Integration

### Frontend Workflow
1. **Display Terms & Conditions**: Show terms to user with checkbox
2. **Signature Method Selection**: Allow user to choose between password or digital signature
3. **Digital Signature Upload**: If digital signature selected, provide file upload interface
4. **Form Submission**: Submit verification request with all required fields
5. **Success Handling**: Display success message with signature details

### Frontend Validation
- Ensure terms checkbox is checked
- Validate signature method selection
- Require file upload for digital signature method
- Handle file upload progress and errors

---

## 📈 Benefits

1. **Flexibility**: Supports both traditional and modern signature methods
2. **Audit Trail**: Complete record of when terms were accepted and how
3. **Security**: Maintains password security while adding digital signatures
4. **User Experience**: Allows users to choose their preferred signature method
5. **Compliance**: Provides proper electronic signature records

---

## 🔍 Monitoring and Logging

### Key Events to Monitor
- Successful signature verifications
- Failed password attempts
- Digital signature uploads
- Terms acceptance events
- Account lockouts

### Log Messages
- `Signature verified successfully using {method}`
- `Digital signature uploaded successfully`
- `Terms accepted by candidate {email}`
- `Account locked due to multiple failed attempts`

---

## 🚀 Future Enhancements

1. **Signature Templates**: Pre-defined signature templates
2. **Mobile Support**: Touch-based signature drawing
3. **Audit Reports**: Detailed signature verification reports
4. **Signature Expiry**: Time-limited signature validity
5. **Multi-step Workflows**: Complex signature processes

---

## 📞 Support

For any issues with the digital signature functionality:
1. Check server logs for detailed error messages
2. Verify file upload permissions and storage
3. Ensure database migration is applied
4. Validate API request format and authentication
