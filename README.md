# Talent Forge Backend (FastAPI)

A production-ready AI-powered Job Description generation and management API built with FastAPI, PostgreSQL, Redis, and NVIDIA Mistral AI.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Local Setup](#local-setup)
   - [Clone & Virtual Environment](#1-clone--virtual-environment)
   - [Install Dependencies](#2-install-dependencies)
   - [PostgreSQL Setup](#3-postgresql-setup)
   - [Redis Setup](#4-redis-setup)
   - [Environment Variables](#5-environment-variables)
   - [Run Database Migrations](#6-run-database-migrations)
   - [Start the Server](#7-start-the-server)
3. [API Documentation](#api-documentation)
4. [Endpoints](#endpoints)
   - [Health Checks](#0-health-checks)
   - [Authentication](#1-authentication-auth)
   - [Email OTP Verification](#2-email-otp-verification-auth)
   - [Job Descriptions](#3-job-descriptions-job_descriptions)
   - [Templates](#4-templates-templates)
   - [Organizations](#5-organizations-organizations)
   - [Organization Members](#6-organization-members-org)
   - [Sessions & Audit](#7-sessions--audit-sessions)
   - [Skill Taxonomy](#8-skill-taxonomy-skill-taxonomy)
   - [JD Assignments](#9-jd-assignments-jd)
   - [Integrations (CSOD)](#10-integrations-integrations)
   - [Candidate User Portal](#11-candidate-user-portal-candidate-users)
   - [Internal Chat System](#12-internal-chat-system-chat)
   - [Bulk CSOD Pipeline](#13-bulk-csod-pipeline-bulk)
   - [Approval Workflows](#14-approval-workflows-jdworkflow)
   - [JD Sign-Off & Assignment](#15-jd-sign-off--assignment-assigned-jds)
   - [Organization Branding & Images](#16-organization-branding--images-organizationsimages)
   - [Secure File Access](#17-secure-file-access-private)
   - [Admin & Misc](#18-admin--misc-extra)
5. [Common Notes](#common-notes)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- Python 3.11+
- PostgreSQL 14+ (local or Docker)
- Redis 7+ (local or Docker)
- Git

---

## Local Setup

### 1. Clone & Virtual Environment

```bash
git clone <repo-url>
cd talentforge-backend

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Activate (Linux/macOS)
source .venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Key libraries installed:
| Package | Purpose |
|---|---|
| `fastapi==0.135.1` | Web framework |
| `uvicorn[standard]==0.24.0` | ASGI server |
| `SQLAlchemy==2.0.48` | ORM |
| `asyncpg==0.29.0` | Async PostgreSQL driver |
| `alembic==1.18.4` | DB migrations |
| `psycopg2-binary==2.9.11` | Sync PostgreSQL driver |
| `redis==7.1.0` | Redis client |
| `python-jose[cryptography]==3.3.0` | JWT tokens |
| `passlib[bcrypt]==1.7.4` | Password hashing |
| `pydantic[email]==2.12.5` | Data validation |
| `openai>=1.30.0` | NVIDIA NIM (Mistral AI) |
| `reportlab==4.0.7` | PDF generation |
| `python-docx==1.1.2` | Word export |
| `tenacity==9.1.2` | Retry logic |
| `slowapi==0.1.9` | Rate limiting |
| `loguru` | Structured logging |

### 3. PostgreSQL Setup

#### Option A - Local Installation (Windows)

1. Download and install from https://www.postgresql.org/download/windows/
2. During install, set a password for the `postgres` superuser (e.g. `root`)
3. After install, open **pgAdmin** or **psql** and run:

```sql
CREATE DATABASE talentforge;
```

4. Start/verify the service:

```bash
# Start service (Windows)
net start postgresql-x64-14

# Verify it is running
pg_isready -h localhost -p 5432
```

#### Option B - Docker

```bash
docker run --name talentforge-postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=root \
  -e POSTGRES_DB=talentforge \
  -p 5432:5432 \
  -d postgres:15
```

#### Test the connection

```bash
psql -h localhost -U postgres -d talentforge -W
# Enter password: root
```

### 4. Redis Setup

#### Option A - Local Installation (Windows)

Download from https://github.com/microsoftarchive/redis/releases and run:

```bash
redis-server
# Verify
redis-cli ping   # should return PONG
```

#### Option B - Docker

```bash
docker run --name talentforge-redis \
  -p 6379:6379 \
  -d redis:7-alpine
```

### 5. Environment Variables

Create a `.env` file in the project root:

```env
# Database
DB_URL=postgresql://postgres:root@localhost:5432/talentforge

# JWT
SECRET_KEY=your-very-long-random-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=525600

# Redis
REDIS_URL=redis://localhost:6379/0

# NVIDIA Mistral AI (NIM endpoint)
NVIDIA_API_KEY=your-nvidia-api-key-here

# Email (SMTP)
SMTP_EMAIL=your-smtp-email@example.com
SMTP_PASSWORD=your-smtp-password

# CORS (comma-separated  leave empty to allow all)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# DB Retry settings (optional  defaults apply)
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=1800

# Debug endpoints (set true only in dev)
ENABLE_DEBUG_ENDPOINTS=false
```

### 6. Run Database Migrations

```bash
# Create all tables via Alembic
alembic upgrade head
```

If tables aren't created, you can also trigger creation at startup  the app calls `init_db()` on launch.

### 7. Start the Server

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

---

## API Documentation

Once running, visit:

- **Swagger UI**: http://127.0.0.1:8001/docs
- **ReDoc**: http://127.0.0.1:8001/redoc
- **OpenAPI JSON**: http://127.0.0.1:8001/openapi.json

---

## Endpoints

> **Authentication**: All endpoints (except signup, login, OTP flow, and health checks) require a Bearer token in the `Authorization` header:
> ```
> Authorization: Bearer <access_token>
> ```

---

### 0. Health Checks

#### `GET /` - Root

**Response `200`:**
```json
{ "message": "Talent Forge backend running successfully..." }
```

---

#### `GET /healthz` - Liveness Probe

**Response `200`:**
```json
{ "status": "ok" }
```

---

#### `GET /readyz` - Readiness Probe

**Response `200`:**
```json
{
  "status": "ready",
  "db": true,
  "redis": true,
  "cache": true,
  "db_circuit": { "state": "closed", "failure_count": 0 }
}
```

**Response `503` (DB unavailable):**
```json
{
  "status": "not_ready",
  "db": false,
  "redis": true,
  "cache": false,
  "db_circuit": { "state": "open", "failure_count": 5 }
}
```

---

### 1. Authentication (`/auth`)

#### `POST /auth/signup` - Register User

**Rate limit**: 30/minute - 
**Auth required**: No

**Request Body:**
```json
{
  "full_name": "john_doe",
  "email": "john@example.com",
  "password": "Password123!",
  "confirm_password": "Password123!",
  "role": "Admin",
  "company_name": "Phenomecloud"
}
```

| Field | Type | Required | Notes |
|---|---|---|---|
| `full_name` | string |  | 3-50 chars, alphanumeric/underscores |
| `email` | string (email) |  | Must be unique |
| `password` | string |  | Min 8 chars, must have uppercase, digit, special char |
| `confirm_password` | string |  | Must match `password` |
| `role` | string |  | One of: `Admin`, `Manager`, `HR` |
| `company_name` | string |  | 2-100 chars. Only `Admin` can create a **new** company |

**Response `200`:**
```json
{ "message": "User created successfully. Please login to continue." }
```

**Errors:**
- `400`  Email or username already exists
- `403`  Non-Admin tried to create a new company
- `500`  Internal error

---

#### `POST /auth/login` - Login

**Rate limit**: 5/minute - 
**Auth required**: No

**Request Body:**
```json
{
  "username_or_email": "john@example.com",
  "password": "Password123!"
}
```

**Response `200`:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpX...",
  "token_type": "bearer",
  "role": "Admin",
  "country": "US",
  "region": "US",
  "previous_session_logged_out": {
    "device_type": "desktop",
    "ip_address": "192.168.1.1",
    "logged_in_at": "2025-03-01T10:00:00+00:00",
    "session_duration_sec": 3600
  }
}
```

> `previous_session_logged_out` is `null` if no prior active session existed.

**Errors:**
- `401`  Invalid credentials

---

#### `GET /auth/me` - Get Current User

**Auth required**: Yes

**Response `200`:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "full_name": "john_doe",
  "email": "john@example.com",
  "role": "Admin",
  "region": "US",
  "org_id": "456e7890-e89b-12d3-a456-426614174001",
  "created_at": "2025-01-15T08:30:00"
}
```

---

#### `PATCH /auth/update_profile` - Update Profile

**Auth required**: Yes

**Request Body** (all fields optional - send only what you want to change):
```json
{
  "full_name": "new_username",
  "email": "newemail@example.com"
}
```

**Response `200`:**
```json
{
  "message": "Profile updated successfully",
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "full_name": "new_username",
    "email": "newemail@example.com",
    "role": "Admin",
    "region": "US"
  }
}
```

---

#### `DELETE /auth/delete_user` - Delete Account

**Auth required**: Yes

**Response `200`:**
```json
{
  "message": "User deleted successfully",
  "cache_cleared": true,
  "query_caches_cleared": 4
}
```

---

#### `POST /auth/logout` - Logout

**Auth required**: Yes

**Response `200`:**
```json
{
  "message": "Logout successful",
  "cache_cleared": true,
  "query_caches_cleared": 3
}
```

---

#### `POST /auth/refresh_token` - Refresh Token

**Auth required**: Yes

**Response `200`:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpX...",
  "token_type": "bearer"
}
```

---

#### `GET /auth/token_info` - Token Info

**Auth required**: Yes

**Response `200`:**
```json
{
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "token_type": "bearer",
  "expires_in_minutes": 525600,
  "expires_at": "2026-03-15T10:00:00+00:00",
  "issued_at": "2025-03-15T10:00:00+00:00"
}
```

---

#### `POST /auth/forgot_password/initiate` - Request Password Reset OTP

**Rate limit**: 3/minute
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com"
}
```

**Response `200`:**
```json
{
  "message": "Password reset code sent to your email. It expires in 5 minutes."
}
```

---

#### `POST /auth/forgot_password/verify` - Verify Password Reset OTP

**Rate limit**: 5/minute
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com",
  "otp_code": "123456"
}
```

**Response `200`:**
```json
{
  "message": "OTP verified successfully.",
  "verified": true
}
```

---

#### `POST /auth/forgot_password/reset` - Complete Password Reset

**Rate limit**: 3/minute
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com",
  "new_password": "NewPassword123!",
  "confirm_password": "NewPassword123!"
}
```

**Response `200`:**
```json
{
  "message": "Your password has been updated. Please login with your new password."
}
```

---

#### `POST /auth/forgot_password` - Forgot Password (Legacy Combined Reset)

**Rate limit**: 3/minute
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com",
  "otp": "123456",
  "new_password": "NewPassword123!",
  "confirm_password": "NewPassword123!"
}
  "confirm_password": "NewPassword123!"
}
```

**Response `200`:**
```json
{ "message": "Password updated successfully. Please login with your new password." }
```

**Errors:**
- `404`  Email not found

---

#### `POST /auth/reset_password` - Reset Password (Authenticated)

**Rate limit**: 3/minute - 
**Auth required**: Yes (identity comes from token, not body)

**Request Body:**
```json
{
  "new_password": "NewPassword123!",
  "confirm_password": "NewPassword123!"
}
```

**Response `200`:**
```json
{ "message": "Password changed successfully. Please log in again with your new password." }
```

---

### 2. Email OTP Verification (`/auth`)

#### `POST /auth/request_otp` - Request OTP

**Rate limit**: 3 per 5 minutes - 
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com",
  "password": "Password123!",
  "username": "john_doe",
  "role": "Admin",
  "company_name": "Phenomecloud"
}
```

**Response `200`:**
```json
{
  "message": "OTP sent to your email address",
  "expires_in_minutes": 5
}
```

**Errors:**
- `409`  Email already registered
- `500`  Failed to send OTP

---

#### `POST /auth/verify_otp` - Verify OTP

**Rate limit**: 10 per 5 minutes - 
**Auth required**: No

**Request Body:**
```json
{
  "email": "john@example.com",
  "otp_code": "847291"
}
```

**Response `200`:**
```json
{
  "message": "Email verified successfully",
  "verified": true
}
```

**Errors:**
- `400`  Invalid or expired OTP

---

#### `POST /auth/complete_signup` - Complete Signup

**Rate limit**: 3 per 5 minutes - 
**Auth required**: No

**Request Body:** (same as `request_otp`)
```json
{
  "email": "john@example.com",
  "password": "Password123!",
  "username": "john_doe",
  "role": "Admin",
  "company_name": "Phenomecloud"
}
```

**Response `200`:**
```json
{
  "message": "Account created successfully",
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "john@example.com",
  "username": "john_doe"
}
```

**Errors:**
- `400`  Email not OTP-verified yet
- `409`  Email already registered

---

#### `POST /auth/resend_otp` - Resend OTP

**Rate limit**: 3 per 5 minutes - 
**Auth required**: No

**Request Body:**
```json
{ "email": "john@example.com" }
```

**Response `200`:**
```json
{
  "message": "New OTP sent to your email",
  "expires_in_minutes": 5
}
```

**Errors:**
- `429`  Must wait 60 seconds before resending

---

#### `GET /auth/test_email` - Test Email Service

**Auth required**: No

**Response `200`:**
```json
{
  "status": "success",
  "message": "Email service is working"
}
```

---

#### `GET /auth/debug_otp/{email}` - Debug OTP (Dev only)

Requires `ENABLE_DEBUG_ENDPOINTS=true` in `.env`.

**Response `200`:**
```json
{
  "email": "john@example.com",
  "otp_code": "847291",
  "created_at": "2025-03-15T10:00:00+00:00",
  "expires_at": "2025-03-15T10:05:00+00:00",
  "attempts": 1,
  "verified_status": false,
  "is_expired": false
}
```

---

### 3. Job Descriptions (`/job_descriptions`)

All JD endpoints require authentication.

---

#### `POST /job_descriptions/check_job_id` - Check Job ID Uniqueness

**Request Body:**
```json
{ "job_id": "PHE_SRE_001" }
```

**Response `200`:**
```json
{
  "job_id": "PHE_SRE_001",
  "exists": true,
  "count": 2,
  "jd_ids": [
    "123e4567-e89b-12d3-a456-426614174000",
    "789a0123-e89b-12d3-a456-426614174001"
  ],
  "records": [
    {
      "jd_id": "123e4567-e89b-12d3-a456-426614174000",
      "title": "Senior Reliability Engineer",
      "status": "draft",
      "created_at": "2025-03-01T09:00:00"
    }
  ]
}
```

---

#### `POST /job_descriptions/generate` - Generate JD with AI

**Request Body:**
```json
{
  "title": "Senior Software Engineer",
  "company_name": "Phenomecloud",
  "job_id": "PHE_SSE_001",
  "job_family": "Software",
  "job_level": "L4",
  "industry": "Technology",
  "department": "Engineering",
  "location": "Dallas, TX",
  "city": "Dallas",
  "country_code": "US",
  "seniority": "Senior",
  "salary_range": "$120k-$160k",
  "salary_symbol": "$",
  "salary_min_value": "120",
  "salary_max_value": "160",
  "salary_unit": "k",
  "key_skills_and_requirements": "Python, FastAPI, PostgreSQL, Docker",
  "core_competencies": "Leadership, Communication, Strategic Thinking",
  "functional_competencies": "System Design, API Development, Cloud Architecture",
  "additional_context": "Looking for someone with startup experience"
}
```

| Field | Required | Notes |
|---|---|---|
| `title` |  | Max 100 chars |
| `industry` |  | Max 50 chars |
| `company_name` |  | Max 100 chars |
| `job_id` |  | Max 50 chars |
| `job_family` |  | Max 50 chars |
| `job_level` |  | Max 10 chars (e.g. L3, L4) |
| `department` |  | Max 100 chars |
| `location` |  | Max 200 chars |
| `city` |  | Max 100 chars |
| `country_code` |  | Default: `US` |
| `seniority` |  | Junior/Mid/Senior/Lead |
| `salary_range` |  | Direct e.g. `$120k-$160k` |
| `salary_symbol` |  | `$`, ``, `` etc. |
| `salary_min_value` |  | Without symbol |
| `salary_max_value` |  | Without symbol |
| `salary_unit` |  | `k`, `M` etc. |
| `key_skills_and_requirements` |  | Max 200 chars |
| `core_competencies` |  | Max 300 chars |
| `functional_competencies` |  | Max 300 chars |
| `additional_context` |  | Max 500 chars |

**Response `200`:**
```json
{
  "message": "JD generated successfully",
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "creator_id": "456e7890-e89b-12d3-a456-426614174001",
  "job_description": {
    "summary": "We are seeking a Senior Software Engineer...",
    "essential_duties_and_responsibilities": "As a Senior Software Engineer you will...",
    "key_duties": [
      { "point": "Design and develop scalable APIs", "weight": 25 },
      { "point": "Lead code reviews and architecture discussions", "weight": 25 }
    ],
    "core_competencies": [
      { "point": "Strategic Leadership", "weight": 34 },
      { "point": "Communication", "weight": 33 },
      { "point": "Problem Solving", "weight": 33 }
    ],
    "functional_competencies": [
      { "point": "Python & FastAPI", "weight": 40 },
      { "point": "PostgreSQL", "weight": 30 },
      { "point": "Docker & Kubernetes", "weight": 30 }
    ],
    "qualifications_required": [
      { "point": "Bachelor's degree in Computer Science", "weight": 34 },
      { "point": "5+ years backend development experience", "weight": 33 },
      { "point": "Experience with cloud platforms", "weight": 33 }
    ],
    "qualifications_preferred": [
      { "point": "Master's degree", "weight": 50 },
      { "point": "AWS/Azure certification", "weight": 50 }
    ],
    "eeo_statement": "Phenomecloud is an equal opportunity employer..."
  },
  "eeoc_flags": [],
  "word_count": 850
}
```

---

#### `POST /job_descriptions/generate_with_image` - Generate JD with Image Upload

**Content-Type**: `multipart/form-data`

| Form Field | Type | Required | Notes |
|---|---|---|---|
| `data` | string (JSON) |  | Serialized `JDGenerateRequest` JSON |
| `image` | file |  | PNG/JPG logo, max 2MB |

**Response**: Same as `/generate` plus `"image_url": "data:image/png;base64,..."`.

---

#### `POST /job_descriptions/create_from_template` - Create JD from Template

**Request Body:**
```json
{
  "title": "Senior Software Engineer",
  "industry": "Technology",
  "department": "Engineering",
  "location": "Dallas, TX",
  "city": "Dallas",
  "seniority": "Senior",
  "salary_range": "$120k-$160k",
  "key_skills": "Python, FastAPI, PostgreSQL",
  "additional_context": "Focus on cloud-native experience",
  "summary": "We are looking for a talented software engineer to join our team...",
  "responsibilities": [
    "Design and develop RESTful APIs",
    "Collaborate with cross-functional teams",
    "Perform code reviews"
  ],
  "qualifications": {
    "required": ["BS in Computer Science", "5+ years experience"],
    "preferred": ["Master's degree", "AWS certification"]
  },
  "eeo_statement": "We are an equal opportunity employer...",
  "compliance_tag": "IT-Compliant"
}
```

**Response `200`:** Full `JobDescriptionResponse` object (same shape as `/generate` response `job_description` field, plus all JD metadata).

---

#### `POST /job_descriptions/create_from_template_with_image` - Create from Template + Image

**Content-Type**: `multipart/form-data`

| Form Field | Type | Required |
|---|---|---|
| `data` | string (JSON) |  |
| `image` | file |  |

**Response**: `JobDescriptionResponse` object.

---

#### `GET /job_descriptions/` - List My JDs

**Query Parameters:**

| Param | Type | Default | Notes |
|---|---|---|---|
| `status` | string |  | Filter: `draft`, `final`, `all` |
| `search` | string |  | Searches title, department, industry |
| `sort` | string | `newest_first` | `newest_first` or `oldest_first` |

**Response `200`:** Array of `JobDescriptionResponse`:
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "org_id": "456e7890-e89b-12d3-a456-426614174001",
    "creator_id": "789a0123-e89b-12d3-a456-426614174002",
    "creator_name": "john_doe",
    "title": "Senior Software Engineer",
    "company_name": "Phenomecloud",
    "job_id": "PHE_SSE_001",
    "job_family": "Software",
    "job_level": "L4",
    "department": "Engineering",
    "location": "Dallas, TX",
    "city": "Dallas",
    "country_code": "US",
    "seniority": "Senior",
    "industry": "Technology",
    "salary_range": "$120k-$160k",
    "key_skills": "Python, FastAPI, PostgreSQL",
    "core_competencies": "Leadership, Communication",
    "functional_competencies": "System Design, API Development",
    "additional_context": null,
    "image_url": null,
    "content": { "summary": "...", "key_duties": [], "..." : "..." },
    "eeoc_flags": [],
    "eeoc_cleared": false,
    "status": "draft",
    "word_count": 850,
    "generation_mode": "ai",
    "finalized_at": null,
    "created_at": "2025-03-15T10:00:00",
    "updated_at": "2025-03-15T10:00:00"
  }
]
```

> **Admin** sees all JDs in the org. **Manager/HR** see only their own.

---

#### `GET /job_descriptions/{jd_id}` - Get Single JD

**Path**: `jd_id` - UUID of the JD  
**Query**: `?mode=edit` - If the JD is `final`, reverts it to `draft` for editing.

**Response `200`:** Single `JobDescriptionResponse` (same shape as list above).

**Errors:**
- `403`  Not your JD and not an Admin of the same org
- `404`  JD not found or deleted

---

#### `PATCH /job_descriptions/{jd_id}/autosave` - Autosave Draft

**Request Body** (all fields optional - only send changed sections):
```json
{
  "summary": "Updated summary paragraph...",
  "essential_duties_and_responsibilities": "Updated duties paragraph...",
  "key_duties": [
    { "point": "Lead API design", "weight": 50 },
    { "point": "Conduct code reviews", "weight": 50 }
  ],
  "core_competencies": [
    { "point": "Strategic Leadership", "weight": 34 },
    { "point": "Communication", "weight": 33 },
    { "point": "Collaboration", "weight": 33 }
  ],
  "functional_competencies": [
    { "point": "Python", "weight": 60 },
    { "point": "FastAPI", "weight": 40 }
  ],
  "qualifications_required": [
    { "point": "BS in CS", "weight": 70 },
    { "point": "5+ years experience", "weight": 30 }
  ],
  "qualifications_preferred": [
    { "point": "Masters degree", "weight": 100 }
  ],
  "eeo_statement": "We are an equal opportunity employer..."
}
```

**Response `200`:**
```json
{ "message": "Draft autosaved successfully" }
```

---

#### `PATCH /job_descriptions/{jd_id}/update_section` - Update Single Section

**Query Parameter**: `section` - name of section to update (e.g. `summary`, `title`, `job_id`)

**Request Body:**
```json
{
  "value": { "summary": "New summary content here..." }
}
```

Or for top-level fields like title:
```json
{
  "value": { "title": "Principal Software Engineer" }
}
```

**Response `200`:**
```json
{
  "message": "Section updated successfully",
  "section": "summary",
  "updated_content": "New summary content here...",
  "full_content": { "summary": "New summary content here...", "..." : "..." },
  "updated_fields": {
    "title": "Senior Software Engineer",
    "job_id": "PHE_SSE_001",
    "department": "Engineering",
    "job_family": "Software",
    "job_level": "L4"
  }
}
```

---

#### `PATCH /job_descriptions/{jd_id}/finalize` - Finalize JD

No request body needed.

**Response `200`:**
```json
{
  "message": "JD marked as final",
  "finalized_at": "2025-03-15T12:00:00"
}
```

---

#### `PATCH /job_descriptions/{jd_id}/push-to-csod` - Mark for Manual CSOD Push

Directly updates the JD status to `push_to_csod` (intent to push). This is useful for tracking JDs that are ready for manual or external CSOD handling.

**Response `200`:**
```json
{
  "status": "success",
  "message": "JD marked for pushing to CSOD",
  "jd_id": "..."
}
```

---

---

#### `POST /job_descriptions/{jd_id}/export/pdf` - Export as PDF

No request body needed.

**Response**: Binary PDF file stream (`Content-Type: application/pdf`) - 
Downloads as `<job_title>.pdf`.

---

#### `POST /job_descriptions/{jd_id}/export/word` - Export as Word (.docx)

No request body needed.

**Response**: Binary `.docx` file stream (`Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document`)

---

#### `POST /job_descriptions/{jd_id}/export/clipboard` - Export as Text

No request body needed.

**Response `200`:**
```json
{
  "text": "Senior Software Engineer\n\nCompany: Phenomecloud\nDepartment: Engineering\n\nPROFESSIONAL SUMMARY\n...\n\nKEY DUTIES\n...",
  "message": "Logged clipboard export"
}
```

---

#### `POST /job_descriptions/regenerate_section` - Standalone Section Regeneration (No JD saved)

AI regenerates a section from provided content without touching the DB.

**Request Body:**
```json
{
  "section_name": "summary",
  "existing_data": "We are looking for a Senior Software Engineer to join our team...",
  "modification_request": "Make it more concise and emphasise leadership skills"
}
```

Valid `section_name` values: `summary`, `essential_duties_and_responsibilities`, `key_duties`, `core_competencies`, `functional_competencies`, `qualifications_required`, `qualifications_preferred`, `eeo_statement`

**Response `200`:**
```json
{
  "section": "summary",
  "new_content": "We are seeking an exceptional Senior Software Engineer to lead our engineering team...",
  "word_count": 120
}
```

---

#### `POST /job_descriptions/{jd_id}/regenerate_section` - AI Regenerate Saved JD Section

**Mode A - AI regeneration:**
```json
{
  "section": "summary",
  "context": "Make it more concise and emphasise leadership",
  "country_code": "US"
}
```

**Mode B - Direct value (bypass AI, just save):**
```json
{
  "value": {
    "eeo_statement": "Phenomecloud is an equal opportunity employer..."
  }
}
```

**Response `200` (AI mode):**
```json
{
  "message": "Section summary successfully expanded",
  "section": "summary",
  "new_content": "We are seeking an exceptional Senior Software Engineer...",
  "word_count": 890
}
```

**Response `200` (Direct mode):**
```json
{
  "message": "Section eeo_statement updated directly",
  "section": "eeo_statement",
  "new_content": "Phenomecloud is an equal opportunity employer...",
  "word_count": 820
}
```

> If AI quota is hit, a deterministic fallback is used and the message will include `"(AI quota limit)"`.

---

#### `DELETE /job_descriptions/{jd_id}` - Delete JD (Soft Delete)

**Response `200`:**
```json
{ "message": "JD deleted successfully" }
```

---

#### `PATCH /job_descriptions/word_limits` - Set AI Word Limits

**Request Body** (all sections optional - only send what you want to change):
```json
{
  "summary": { "min": 80, "max": 200 },
  "key_duties": { "min": 50, "max": 150 },
  "core_competencies": { "min": 30, "max": 100 },
  "functional_competencies": { "min": 30, "max": 100 },
  "qualifications_required": { "min": 30, "max": 100 },
  "qualifications_preferred": { "min": 20, "max": 80 },
  "eeo_statement": { "min": 40, "max": 120 }
}
```

**Response `200`:**
```json
{
  "summary": { "min": 80, "max": 200 },
  "key_duties": { "min": 50, "max": 150 },
  "core_competencies": { "min": 30, "max": 100 },
  "functional_competencies": { "min": 30, "max": 100 },
  "qualifications_required": { "min": 30, "max": 100 },
  "qualifications_preferred": { "min": 20, "max": 80 },
  "eeo_statement": { "min": 40, "max": 120 }
}
```

---

### 4. Templates (`/templates`)

All template endpoints require authentication.

---

#### `GET /templates/` - List System Templates

**Query Parameters:**

| Param | Type | Notes |
|---|---|---|
| `industry` | string | Filter by industry name |

**Response `200`:** Array of template objects:
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "template_code": "TECH001",
    "title": "Software Engineer Template",
    "industry": "Technology",
    "compliance_tag": "IT-Compliant",
    "content": {
      "summary": "We are looking for...",
      "responsibilities": ["Develop code", "Test applications"],
      "qualifications": ["BS in CS", "3+ years experience"]
    },
    "is_active": true,
    "created_at": "2025-01-01T00:00:00"
  }
]
```

---

#### `GET /templates/industries` - List Template Industries

**Response `200`:** Array of strings:
```json
["Technology", "Healthcare", "Finance", "Manufacturing", "Retail"]
```

---

#### `GET /templates/{template_id}` - Get Template by ID

**Response `200`:** Single template object (same shape as list above).

**Errors:**
- `404`  Template not found

---

#### `POST /templates/regenerate_section` - Regenerate Template Section with AI

**Request Body:**
```json
{
  "section_name": "summary",
  "existing_data": "We are looking for a talented Software Engineer...",
  "modification_request": "Make it more concise and emphasise leadership skills"
}
```

**Response `200`:**
```json
{
  "section": "summary",
  "new_content": "We seek an exceptional Software Engineer to drive innovation...",
  "word_count": 95
}
```

---

### 5. Organizations (`/organizations`)

#### `POST /organizations/` - Create Organization

**Auth required**: Yes (Admin only)

**Request Body:**
```json
{
  "name": "Acme Corp",
  "industry": "Technology"
}
```

**Response `201`:**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "name": "Acme Corp",
  "industry": "Technology",
  "image_url": null,
  "created_at": "2025-03-15T10:00:00",
  "updated_at": "2025-03-15T10:00:00"
}
```

**Errors:**
- `403`  Only Admin can create organizations
- `409`  Organization name already exists

---

#### `POST /organizations/with_image` - Create Organization with Logo

**Auth required**: Yes (Admin only) - 
**Content-Type**: `multipart/form-data`

| Form Field | Type | Required | Notes |
|---|---|---|---|
| `name` | string | Required | |
| `industry` | string | Optional | |
| `image` | file | Optional | PNG/JPG, max 2MB |

**Response `201`:** `OrganizationResponse` with `image_url` as base64 data URL.

---

#### `GET /organizations/` - List Organizations

**Query Parameters:**

| Param | Default |
|---|---|
| `skip` | 0 |
| `limit` | 100 |

**Response `200`:** Array of `OrganizationResponse` objects.

---

#### `GET /organizations/{org_id}` - Get Organization

**Response `200`:** Single `OrganizationResponse`.

**Errors:**
- `404`  Not found

---

#### `PUT /organizations/{org_id}` - Update Organization

**Request Body** (fields optional):
```json
{
  "name": "Acme Corporation",
  "industry": "Software"
}
```

**Response `200`:** Updated `OrganizationResponse`.

---

#### `DELETE /organizations/{org_id}` - Delete Organization

Soft-deletes only if zero users remain.

**Response `204`:** No content.

**Errors:**
- `400`  Cannot delete org with existing users
- `404`  Not found

---

#### `POST /organizations/seed_phenomecloud` - Seed Default Org

Idempotent - creates Phenomecloud org if it doesn't exist.

**Response `201`:** `OrganizationResponse` for Phenomecloud.

---

### 6. Organization Members (`/org`)

All endpoints require authentication.

---

#### `GET /org/members` - List Org Members

- **Admin**: Returns all members in the org
- **Manager/HR**: Returns only their own data

**Response `200`:**
```json
[
  {
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "john_doe",
    "email": "john@example.com",
    "role": "Admin"
  },
  {
    "user_id": "456e7890-e89b-12d3-a456-426614174001",
    "name": "jane_smith",
    "email": "jane@example.com",
    "role": "HR"
  }
]
```

---

#### `POST /org/members` - Create Org Member (Admin Only)

**Request Body:**
```json
{
  "name": "jane_smith",
  "email": "jane@example.com",
  "password": "SecurePass123!",
  "role": "HR"
}
```

> `role` must be `Manager` or `HR` (Admin is not allowed here).

**Response `201`:**
```json
{
  "user_id": "456e7890-e89b-12d3-a456-426614174001",
  "name": "jane_smith",
  "email": "jane@example.com",
  "role": "HR"
}
```

**Errors:**
- `403`  Only Admin can create members
- `409`  Email already exists
- `422`  Invalid payload or invalid role

---

### 7. Sessions & Audit (`/sessions`)

All endpoints require authentication.

---

#### `GET /sessions/me` - My Session History

**Query Parameters:**

| Param | Default | Max |
|---|---|---|
| `limit` | 30 | 100 |

**Response `200`:** Array of `SessionResponse`:
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "user_id": "456e7890-e89b-12d3-a456-426614174001",
    "org_id": "789a0123-e89b-12d3-a456-426614174002",
    "ip_address": "192.168.1.10",
    "user_agent": "Mozilla/5.0...",
    "device_type": "desktop",
    "login_method": "email",
    "login_status": "success",
    "failure_reason": null,
    "jwt_expires_at": "2025-04-15T10:00:00",
    "logged_in_at": "2025-03-15T10:00:00",
    "logout_at": "2025-03-15T12:00:00",
    "session_duration_sec": 7200,
    "last_activity_at": "2025-03-15T12:00:00",
    "jds_created": 3,
    "jds_exported": 1,
    "sections_regenerated": 5,
    "profile_updates": 0
  }
]
```

---

#### `GET /sessions/active` - All Active Sessions (Admin Only)

**Query Parameters:**

| Param | Default | Max |
|---|---|---|
| `limit` | 50 | 200 |

**Response `200`:** Array of `SessionResponse` (sessions where `logout_at` is null).

---

#### `GET /sessions/all` - Full Audit Log (Admin Only)

**Query Parameters:**

| Param | Notes |
|---|---|
| `login_status` | Filter: `success` or `failed` |
| `ip_address` | Filter by IP |
| `limit` | Default 100, max 500 |

**Response `200`:** Array of `SessionResponse` for all users.

---

### 8. Skill Taxonomy (`/skill-taxonomy`)

All endpoints require authentication.

---

#### `GET /skill-taxonomy/get-organization-types` - List Organization Types

**Query Parameters:**

| Param | Notes |
|---|---|
| `search` | Filter by organization type name |
| `skip` | Default 0 |
| `limit` | Default 100, max 500 |

**Response `200`:**
```json
[
  {
    "organization_type_id": "ORG_TYPE_001",
    "organization_type_name": "Healthcare"
  },
  {
    "organization_type_id": "ORG_TYPE_002",
    "organization_type_name": "Technology"
  }
]
```

---

#### `GET /skill-taxonomy/get-organization-type-by-id/{organization_type_id}` - Get Organization Type

**Response `200`:**
```json
{
  "organization_type_id": "ORG_TYPE_001",
  "organization_type_name": "Healthcare"
}
```

---

#### `POST /skill-taxonomy/create-organization-type` - Create Organization Type

**Request Body:**
```json
{
  "organization_type_id": "ORG_TYPE_003",
  "organization_type_name": "Finance"
}
```

> `organization_type_id` is optional - auto-generated if omitted.

**Response `201`:**
```json
{
  "organization_type_id": "ORG_TYPE_003",
  "organization_type_name": "Finance"
}
```

---

#### `GET /skill-taxonomy/get-job-sets` - List Job Sets

**Query Parameters:**

| Param | Notes |
|---|---|
| `search` | Filter by job set name |
| `organization_type_id` | Filter by org type |
| `skip` | Default 0 |
| `limit` | Default 100, max 500 |

**Response `200`:**
```json
[
  {
    "talentforge_job_title_id": "JOB_SET_001",
    "name": "Software Engineer",
    "organization_type_id": "ORG_TYPE_002",
    "description": "Software engineering roles",
    "created_on": "2025-01-01T00:00:00",
    "updated_on": "2025-01-01T00:00:00"
  }
]
```

---

#### `GET /skill-taxonomy/get-job-set-by-id/{talentforge_job_title_id}` - Get Job Set

**Response `200`:** Single `TalentForgeJobSetResponse` object.

---

#### `POST /skill-taxonomy/create-job-set` - Create Job Set

**Request Body:**
```json
{
  "talentforge_job_title_id": "JOB_SET_002",
  "name": "Data Engineer",
  "organization_type_id": "ORG_TYPE_002",
  "description": "Data engineering and pipeline roles"
}
```

**Response `201`:** `TalentForgeJobSetResponse`.

---

#### `GET /skill-taxonomy/get-skill-sets` - List Skill Sets

**Query Parameters:**

| Param | Notes |
|---|---|
| `search` | Filter by skill name |
| `talentforge_job_set_id` | Filter by job set |
| `organization_type_id` | Filter by org type |
| `skip` | Default 0 |
| `limit` | Default 100, max 500 |

**Response `200`:**
```json
[
  {
    "talentforge_skill_id": "SKILL_001",
    "name": "Python",
    "description": "Python programming language",
    "talentforge_job_set_id": "JOB_SET_001"
  }
]
```

---

#### `GET /skill-taxonomy/get-skill-set-by-id/{talentforge_skill_id}` - Get Skill Set

**Response `200`:** Single `TalentForgeSkillSetResponse`.

---

#### `POST /skill-taxonomy/create-skill-set` - Create Skill Set

**Request Body:**
```json
{
  "talentforge_skill_id": "SKILL_002",
  "name": "FastAPI",
  "description": "Python async web framework",
  "talentforge_job_set_id": "JOB_SET_001"
}
```

**Response `201`:** `TalentForgeSkillSetResponse`.

---

### 9. JD Assignments (`/jd`)

All endpoints require authentication and user must belong to an organization.

---

#### `POST /jd/assign` - Assign JD for Review

**Request Body:**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "assignee_user_id": "456e7890-e89b-12d3-a456-426614174001",
  "comment": "Please review this JD before we post it"
}
```

**Response `200`:**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "waiting_for_approval"
}
```

**Errors:**
- `404`  JD not found, or assignee not in your company
- `409`  JD already pending with another user
- `422`  Missing required fields

---

#### `POST /jd/forward` - Forward / Approve / Decline JD

**Request Body (Approve - forward to next person):**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "decision": "approved",
  "comment": "Looks good! Forwarding to HR Director.",
  "next_assignee_user_id": "789a0123-e89b-12d3-a456-426614174002"
}
```

**Request Body (Decline):**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "decision": "declined",
  "comment": "Need to revise the salary range section."
}
```

**Response `200` (Approved):**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "waiting_for_approval",
  "message": "JD approved and forwarded to next assignee"
}
```

**Response `200` (Declined):**
```json
{
  "jd_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "declined",
  "returned_to": "456e7890-e89b-12d3-a456-426614174001",
  "message": "JD declined and returned to sender"
}
```

**Errors:**
- `403`  Not the current assignee
- `404`  JD or next assignee not found
- `409`  Concurrent assignment conflict

---

#### `GET /jd/my_jds` - My JD Dashboard

**Response `200`:**
```json
{
  "created": [
    {
      "jd_id": "...",
      "title": "Senior Software Engineer",
      "status": "final",
      "created_at": "2025-03-15T10:00:00"
    }
  ],
  "assigned": [
    {
      "assignment_id": "...",
      "jd_id": "...",
      "title": "Product Manager",
      "status": "waiting_for_approval",
      "comment": "Please review",
      "sent_by": "john_doe",
      "assigned_at": "2025-03-16T09:00:00"
    }
  ]
}
```

---

#### `GET /jd/sent` - My Sent Assignments

**Response `200`:** Array of assignment objects for JDs the current user sent to others.

---

#### `GET /jd/received` - My Received Assignments

**Response `200`:** Array of assignment objects for JDs assigned to the current user.

---

#### `GET /jd/history/{jd_id}` - JD Assignment History

**Response `200`:** Full approval chain for the JD:
```json
[
  {
    "assignment_id": "...",
    "sent_by": "john_doe",
    "sent_to": "jane_smith",
    "status": "approved",
    "comment": "Looks good!",
    "assigned_at": "2025-03-16T09:00:00",
    "resolved_at": "2025-03-16T10:00:00"
  }
]
```

**Errors:**
- `403`  No access to this JD's history
- `404`  JD not found

---

### 10. Integrations (`/integrations`)

All endpoints require authentication.

---

#### `GET /integrations/csod/status` - CSOD Connection Status

**Response `200` (connected):**
```json
{
  "connected": true,
  "status": "active",
  "base_url": "https://yourcompany.csod.com",
  "default_openings": 1,
  "default_expiry_days": 90,
  "default_country": "US",
  "last_tested_at": "2025-03-15T10:00:00",
  "last_error": null
}
```

**Response `200` (not connected):**
```json
{
  "connected": false,
  "message": "No CSOD connection configured"
}
```

---

#### `POST /integrations/csod/connect` - Configure CSOD Connection

**Request Body:**
```json
{
  "base_url": "https://yourcompany.csod.com",
  "client_id": "your-csod-client-id",
  "client_secret": "your-csod-client-secret",
  "default_openings": 1,
  "default_expiry_days": 90,
  "default_country": "US"
}
```

| Field | Required | Notes |
|---|---|---|
| `base_url` | Required | |
| `client_id` | Required | |
| `client_secret` | Required | |
| `default_openings` | Optional | Default 1 |
| `default_expiry_days` | Optional | Default 90 |
| `default_country` | Optional | Default `US` |

**Response `200`:**
```json
{
  "message": "CSOD connection saved successfully",
  "status": "pending"
}
```

---

#### `POST /integrations/csod/test` - Test CSOD Connection

No request body needed.

**Response `200` (success):**
```json
{
  "success": true,
  "message": "Connection successful"
}
```

**Response `200` (failure):**
```json
{
  "success": false,
  "message": "Auth failed: invalid_client"
}
```

---

#### `POST /integrations/csod/push` - Push JDs to CSOD

**Request Body:**
```json
{
  "jd_ids": [
    "123e4567-e89b-12d3-a456-426614174000",
    "456e7890-e89b-12d3-a456-426614174001"
  ]
}
```

Only **finalized** JDs belonging to the current user will be pushed.

**Response `200`:**
```json
{
  "message": "2 JD(s) queued for push",
  "results": [
    {
      "jd_id": "123e4567-e89b-12d3-a456-426614174000",
      "title": "Senior Software Engineer",
      "status": "queued",
      "message": "JD queued for push to CSOD"
    }
  ]
}
```

**Errors:**
- `400`  No active CSOD connection (test first), or no JD IDs provided
- `404`  No finalized JDs found for given IDs

---

#### `POST /foundation/process` - CSOD Foundation Pipeline

Automated high-performance endpoint to push multiple JDs to CSOD as Organizational Units (OUs).

- **Global Incremental Counter**: Enforces a sequential `TALENTFORGE_XX` naming convention for all `externalId` fields (from `01` to infinity).
- **Automated Validation**: Strictly enforces a **4000 character limit** on the description payload to prevent CSOD API rejections.
- **Rich Formatting**: Automatically includes the weight percentage for all weighted list items (e.g., "Design APIs - 25%").
- **Audit Tracking**: Every push is logged in the `CSODPipelinePush` table for full auditability.

**Request Body:**
```json
{
  "jd_ids": [
    "56b08707-41bc-4c56-9051-535ad4fb4f29"
  ]
}
```

**Response `200`:**
```json
{
  "summary": {
    "submitted": 1,
    "succeeded": 1,
    "failed": 0
  },
  "results": [
    {
      "jd_id": "56b08707-41bc-4c56-9051-535ad4fb4f29",
      "status": "success",
      "ou_id": "3248",
      "ou_ref_id": "TALENTFORGE_46--56b08707-41bc-4c56-9051-535ad4fb4f29"
    }
  ]
}
```

---

### 11. Candidate User Portal (`/candidate-users`)

Dedicated endpoints for external candidates to sign in, view assigned JDs, and provide digital sign-offs.

#### `POST /candidate-users/login` - Candidate Login
Returns a JWT token specifically for the candidate role.

#### `GET /candidate-users/me` - Get My Profile
Returns the authenticated candidate's information, including digital signature URL.

#### `POST /candidate-users/forgot_password/initiate` - Reset Password OTP
Sends a 5-minute OTP to the candidate's email.

#### `POST /candidate-users/upload-signature` - Upload Digital Signature
Uploads a PNG/JPG signature image (max 2MB) to be used on signed PDFs.

#### `GET /candidate-users/my-tasks` - Candidate Inbox
Lists all pending, completed, or overdue sign-off tasks.

---

### 12. Internal Chat System (`/chat`)

Real-time messaging between organization members.

#### `GET /chat/members` - Organization Directory
Lists all colleagues in the organization with their real-time 'online' presence.

#### `GET /chat/conversations` - My Conversations
Lists private chats and the organization's global chat, sorted by recent activity.

#### `POST /chat/send` - Send Message
Sends a message to a user (via `recipient_id`) or the global chat (if `recipient_id` is null).

#### `POST /chat/presence/ping` - Update Presence
Updates the user's online status. Should be called periodically by the client.

---

### 13. Bulk CSOD Pipeline (`/bulk`)

#### `POST /bulk/process` - High-Volume CSOD Import
Pushes up to **1,000 JDs** to CSOD in a single batch.
- Automatically handles chunking into batches of 100.
- Provides a detailed `BulkSummary` with error breakdowns for each JD.
- Strictly async; status can be checked via the CSOD audit logs.

---

### 14. Approval Workflows (`/jd/workflow`)

Multi-step approval chains for JDs.

#### `POST /jd/workflow/create_workflow` - Create Template (Admin)
Define a named workflow with N steps, assigning reviewers by email.

#### `POST /jd/workflow/start_workflow_event` - Trigger Approval
Start a specific workflow template on a finalized JD.

#### `POST /jd/workflow/workflow_decision` - Approve/Decline
Submit a decision at the current step. Approving moves it to the next step; declining returns it to the start.

---

### 15. JD Sign-Off & Assignment (`/assigned-jds`)

#### `GET /assigned-jds/list` - List All Assignments
View all JDs assigned to candidates across the organization.

#### `GET /assigned-jds/download-signed-pdf/{assignment_id}` - Get Signed Document
Generates a PDF of the JD with the candidate's name, timestamp, and signature image embedded. **Only available for completed sign-offs.**

---

### 16. Organization Branding & Images (`/organizations/images`)

#### `POST /organizations/images/` - Upload Org Logo (Admin)
Upload shared images (logos, headers) that any member of the org can use in their JDs.

#### `GET /organizations/images/` - List Org Library
Browse all shared images for the current organization.

---

### 17. Secure File Access (`/private`)

Authenticated endpoints to serve sensitive files stored on disk.
- `/private/uploads/digital_signatures/{filename}` (Candidate only)
- `/private/uploads/org_images/{filename}` (Org members only)

---

### 18. Admin & Misc (`/extra`)

#### `PATCH /extra/user/role` - Update Member Role (Admin)
Change a colleague's role to `Admin`, `HR`, or `Manager`.

#### `POST /extra/competencies` - Global Competency Library
Add standardized competencies to the organization's shared library.

---

### 18b. JD Template System (`/api/jd-templates`, `/api/jd-documents`)

Section-based JD templates and editable JD document instances. Templates are never mutated when users edit cloned documents.

#### Templates

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| GET | `/api/jd-templates` | Staff | List active templates. Query: `category`, `skip`, `limit` |
| GET | `/api/jd-templates/{id}` | Staff | Template detail with sections |
| POST | `/api/jd-templates` | Admin | Create template. Body: `{ name, category, description?, is_active?, sections[] }` |
| PUT | `/api/jd-templates/{id}` | Admin | Update template (replaces sections if `sections` provided) |
| DELETE | `/api/jd-templates/{id}` | Admin | Soft-deactivate template |

**Section shape (template):** `{ section_heading, section_content: {}, section_order, default_visibility, default_lock_state }`

#### JD Documents

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/api/jd-documents/from-template/{template_id}` | Staff | Clone template into new document. Body: `{ title? }` |
| GET | `/api/jd-documents` | Staff | List current user's documents |
| GET | `/api/jd-documents/{id}` | Staff | Document with all sections (including hidden) |
| PUT | `/api/jd-documents/{id}` | Staff | Update `{ title?, status?: draft\|published }` |
| DELETE | `/api/jd-documents/{id}` | Staff | Delete document |

#### JD Document Sections

| Method | Path | Description |
|--------|------|-------------|
| PUT | `/api/jd-documents/{id}/sections/{section_id}` | Edit heading/content. **422 if locked** |
| PUT | `/api/jd-documents/{id}/sections/{section_id}/visibility` | Body: `{ is_visible: bool }` |
| PUT | `/api/jd-documents/{id}/sections/{section_id}/lock` | Body: `{ is_locked: bool }` — always allowed |
| POST | `/api/jd-documents/{id}/sections` | Add section |
| DELETE | `/api/jd-documents/{id}/sections/{section_id}` | Remove section |
| PUT | `/api/jd-documents/{id}/sections/reorder` | Body: `{ sections: [{ section_id, section_order }] }` |

---

## 19. Common Notes

### Rate Limits

| Endpoint | Limit |
|---|---|
| `POST /auth/signup` | 30 / minute |
| `POST /auth/login` | 5 / minute |
| `POST /auth/forgot_password/initiate` | 3 / minute |
| `POST /auth/forgot_password/verify` | 5 / minute |
| `POST /auth/forgot_password/reset` | 3 / minute |
| `POST /auth/forgot_password` | 3 / minute |
| `POST /auth/reset_password` | 3 / minute |
| `POST /auth/request_otp` | 3 / 5 minutes |
| `POST /auth/verify_otp` | 10 / 5 minutes |
| `POST /auth/complete_signup` | 3 / 5 minutes |
| `POST /auth/resend_otp` | 3 / 5 minutes |

Exceeding a limit returns `429 Too Many Requests`.

### AI Quota

Heavy AI routes (`/generate`, `/regenerate_section`) can return `429` with a `Retry-After` header if the NVIDIA NIM quota is hit. Section regeneration (saved JD) uses a deterministic fallback automatically.

### Weighted Sections

These JD sections use `[{ "point": "...", "weight": N }]` format where weights sum to 100:
- `key_duties`
- `core_competencies`
- `functional_competencies`
- `qualifications_required`
- `qualifications_preferred`

### Role-Based Access

| Role | Permissions |
|---|---|
| **Admin** | Full org access  all JDs, all members, create orgs/members |
| **Manager** | Own JDs, assign/forward, view own profile |
| **HR** | Own JDs, assign/forward, view own profile |

---

## Troubleshooting

### PostgreSQL not connecting
```bash
# Check it is running
pg_isready -h localhost -p 5432

# Verify port
netstat -an | findstr 5432

# Restart service (Windows)
net stop postgresql-x64-14
net start postgresql-x64-14
```

### Redis not connecting
```bash
# Check if running
redis-cli ping

# Start locally
redis-server

# Or via Docker
docker start talentforge-redis
```

### Dependency issues
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### Tables not created
```bash
# Run migrations
alembic upgrade head

# Or check alembic history
alembic history
```

### Environment variable not loading
Ensure `.env` is in the **project root** (same level as `alembic.ini`), not inside `app/`.

