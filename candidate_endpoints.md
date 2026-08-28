# Candidate User API Endpoints

This document describes all available endpoints for the Candidate User API.

## Base Path
`/candidate-users`

## Authentication
- Most endpoints require authentication with a valid JWT token (Admin only)
- The `/login` endpoint is public for candidate authentication
- The `/verify-password` endpoint requires candidate authentication (Bearer token)

---

## Endpoints

### 1. Create Candidate User
**Endpoint:** `POST /candidate-users/`

**Description:** Creates a new candidate user account. Only administrators can create candidate users. Automatically sends a welcome email with login credentials and a login button.

**Authentication:** Required (Admin only)

**Request Body:** `CandidateUserCreate`
- `name`: Candidate's full name
- `email`: Candidate's email address
- `password`: Candidate's password
- `company_name`: Company name (optional)
- `employee_id`: Employee ID (optional)

**Response:** `CandidateUserResponse` (201 Created)
- Returns the created candidate user details

**Email Sent Automatically:**
- ✅ Welcome email with login credentials
- ✅ Login button: http://40.74.210.82:83/login
- ✅ Security reminders and support information
- ✅ Professional company branding

**Note:** This endpoint is also used when creating organization members with role="User" via `POST /organizations/members`. The same email functionality applies.

**Error Responses:**
- 400 Bad Request: Forbidden, Conflict, Validation Error, Password Validation Error
- 500 Internal Server Error: Database or service error

---

### 2. List All Candidate Users
**Endpoint:** `GET /candidate-users/`

**Description:** Retrieves a list of all candidate users for the organization. Only administrators can view the candidate list.

**Authentication:** Required (Admin only)

**Response:** `CandidateUserListResponse`
- `candidates`: Array of `CandidateUserResponse` objects
- `total`: Total number of candidates

**Error Responses:**
- 403 Forbidden: Insufficient permissions
- 500 Internal Server Error: Database or service error

---

### 3. Get Candidate User by Email
**Endpoint:** `GET /candidate-users/by-email/{email}`

**Description:** Retrieves details of a specific candidate user by their email address. Only administrators can view candidate details.

**Authentication:** Required (Admin only)

**Path Parameters:**
- `email`: Candidate's email address

**Response:** `CandidateUserResponse`
- Returns the candidate user details

**Error Responses:**
- 404 Not Found: Candidate not found
- 403 Forbidden: Insufficient permissions
- 500 Internal Server Error: Database or service error

---

### 4. Update Candidate User
**Endpoint:** `PATCH /candidate-users/by-email/{email}`

**Description:** Updates candidate user information by email address. Only administrators can update candidate details.

**Authentication:** Required (Admin only)

**Path Parameters:**
- `email`: Candidate's email address

**Request Body:** `CandidateUserUpdate` (all fields optional)
- `name`: Updated name (optional)
- `email`: Updated email (optional)
- `password`: Updated password (optional)
- `company_name`: Updated company name (optional)
- `employee_id`: Updated employee ID (optional)

**Response:** `CandidateUserResponse`
- Returns the updated candidate user details

**Error Responses:**
- 404 Not Found: Candidate not found
- 400 Bad Request: Forbidden, Conflict, Validation Error
- 500 Internal Server Error: Database or service error

---

### 5. Delete Candidate User
**Endpoint:** `DELETE /candidate-users/by-email/{email}`

**Description:** Soft deletes a candidate user by email address. Only administrators can delete candidates.

**Authentication:** Required (Admin only)

**Path Parameters:**
- `email`: Candidate's email address

**Response:** Success message

**Error Responses:**
- 404 Not Found: Candidate not found
- 403 Forbidden: Insufficient permissions
- 500 Internal Server Error: Database or service error

---

### 6. Allot JD to Candidate
**Endpoint:** `POST /candidate-users/by-email/{email}/allot-jd`

**Description:** Assigns a Job Description (JD) to a candidate user. Only administrators can allot JDs to candidates.

**Authentication:** Required (Admin only)

**Path Parameters:**
- `email`: Candidate's email address

**Request Body:** `AllotJDRequest`
- `jd_id`: Job Description ID
- `due_date`: Due date for the assignment (optional)
- `status`: Assignment status (optional)

**JD Template Structure:**
The Job Description (JD) assigned to candidates follows this comprehensive structure:

```json
{
    "title": "Senior React Developer",
    "company_name": "Acme Tech",
    "job_id": "ENG_SEN",
    "job_family": "Software Development",
    "job_level": "L4",
    "industry": "Technology",
    "department": "Engineering",
    "location": "Hyderabad, India",
    "city": "Hyderabad",
    "country_code": "IN",
    "seniority": "Senior",
    "salary_range": "₹20L/yr - ₹35L/yr",
    "salary_symbol": "₹",
    "salary_min_value": "20",
    "salary_max_value": "35",
    "salary_period": "/yr",
    "key_skills_and_requirements": "React.js, TypeScript, Next.js",
    "core_competencies": [
        {
            "point": "Strong problem-solving orientation",
            "weight": 30
        },
        {
            "point": "Effective team collaboration",
            "weight": 30
        },
        {
            "point": "Clear communication of technical concepts",
            "weight": 20
        },
        {
            "point": "Commitment to continuous learning",
            "weight": 20
        }
    ],
    "functional_competencies": [
        {
            "point": "Deep expertise in React.js and TypeScript",
            "weight": 40
        },
        {
            "point": "Proficiency with Next.js for server-side rendering",
            "weight": 30
        },
        {
            "point": "Experience with Redux or Zustand state management",
            "weight": 30
        }
    ],
    "additional_context": "Acme Tech builds fintech platforms that empower users to manage finances securely",
    "job_description": {
        "summary": "Brief overview of the role and company",
        "essential_duties_and_responsibilities": "Detailed description of core responsibilities",
        "key_duties": [
            {
                "point": "Specific duty description",
                "weight": 30
            }
        ],
        "core_competencies": [
            {
                "point": "Core competency description",
                "weight": 30
            }
        ],
        "functional_competencies": [
            {
                "point": "Functional competency description",
                "weight": 40
            }
        ],
        "qualifications_required": [
            {
                "point": "Required qualification description",
                "weight": 20
            }
        ],
        "qualifications_preferred": [
            {
                "point": "Preferred qualification description",
                "weight": 34
            }
        ],
        "eeo_statement": "Equal opportunity employer statement"
    },
    "word_count": 421
}
```

**Template Endpoints Updated:**
All template endpoints have been updated to support the comprehensive JD structure:
- `POST /templates/public/create` - Create templates with all new fields
- `PATCH /templates/public/{template_id}` - Update templates with new fields
- `GET /templates/public/{template_id}` - Retrieve templates with new fields
- `POST /templates/public/bulk-import` - Import templates with new field support

**JD Generation Endpoint Updated:**
The JD generation endpoint now supports the comprehensive structure with updated Swagger documentation:
- `POST /job_descriptions/generate` - Generate JDs with all metadata fields and weighted sections
- Updated schema examples to match the comprehensive template format
- Enhanced Swagger documentation with detailed response examples

**Response:** Success message with assignment details

**Error Responses:**
- 404 Not Found: Candidate or JD not found
- 400 Bad Request: Forbidden, Validation Error, Conflict Error
- 500 Internal Server Error: Database or service error

---

### 7. Submit Candidate Decision
**Endpoint:** `POST /candidate-users/by-email/{email}/decision`

**Description:** Submit a candidate's decision for an assigned JD.

**Request Body:**
- `jd_id`: UUID - Job Description ID
- `decision`: String - Candidate's decision (accept/reject)
- `status`: String - Decision status
- `email`: Candidate's email
- `password`: Candidate's password (for verification)

**Note:** The `jd_id` references a JD with the comprehensive structure shown in the "Allot JD to Candidate" section above.

**Response:** Success message with assignment details

**Error Responses:**
- 404 Not Found: Candidate or JD not found
- 400 Bad Request: Forbidden, Validation Error, Conflict Error
- 500 Internal Server Error: Database or service error

---

### 8. Get Candidate JD Assignments (Admin)
**Endpoint:** `GET /candidate-users/by-email/{email}/assignments`

**Description:** Get all JD assignments for a specific candidate (Admin only).

**Authentication:** Required (Admin only)

**Path Parameters:**
- `email`: String - Candidate's email address

**Response:**
```json
{
  "candidate_id": "uuid",
  "candidate_email": "candidate@example.com",
  "candidate_name": "John Doe",
  "assignments": [
    {
      "assignment_id": "uuid",
      "jd_id": "uuid",
      "status": "pending",
      "decision": null,
      "due_date": "2024-01-15T23:59:59Z",
      "assigned_at": "2024-01-01T10:00:00Z",
      "completed_at": null
    }
  ]
}
```

**Error Responses:**
- 404 Not Found: Candidate not found
- 403 Forbidden: Not admin or different organization
- 500 Internal Server Error: Database or service error

---

### 9. Get My JD Assignments (Candidate)
**Endpoint:** `GET /candidate-users/my-assignments`

**Description:** Get all JD assignments for the current candidate user.

**Authentication:** Required (Candidate Bearer Token)

**Response:**
```json
{
  "candidate_id": "uuid",
  "candidate_email": "candidate@example.com",
  "candidate_name": "John Doe",
  "assignments": [
    {
      "assignment_id": "uuid",
      "jd_id": "uuid",
      "status": "pending",
      "decision": null,
      "due_date": "2024-01-15T23:59:59Z",
      "assigned_at": "2024-01-01T10:00:00Z",
      "completed_at": null
    }
  ]
}
```

**Error Responses:**
- 500 Internal Server Error: Database or service error

---

### 10. Candidate Login
**Endpoint:** `POST /candidate-users/login`

**Description:** Authenticates a candidate and returns an access token for subsequent API calls.

**Authentication:** None (Public endpoint)

**Request Body:** `CandidateLoginRequest`
- `email`: String - Candidate's email address
- `password`: String - Candidate's password

**Response:** `Token`
- `access_token`: JWT access token
- `token_type`: Token type (Bearer)

**Error Responses:**
- 401 Unauthorized: Invalid credentials
- 500 Internal Server Error: Database or service error

---

### 11. Verify Candidate Password
**Endpoint:** `POST /candidate-users/verify-password`

**Description:** Verifies a candidate's password for electronic signature purposes. This endpoint includes account lockout protection.

**Authentication:** Required (Candidate Bearer Token)

**Request Body:** `VerifyPasswordRequest`
- `password`: String - Candidate's password for verification

**Response:** Verification result
- Success: Password verified, failed attempts reset
- Failure: Wrong password increments failed attempts
- Account locked after 3 wrong attempts

**Error Responses:**
- 403 Forbidden: Account locked or invalid password
- 500 Internal Server Error: Database or service error

---

## Data Models

### CandidateUserResponse
- `id`: UUID - Candidate user ID
- `org_id`: UUID - Organization ID
- `name`: String - Candidate's full name
- `email`: String - Candidate's email
- `role`: String - User role (candidate)
- `company_name`: String - Company name (optional)
- `employee_id`: String - Employee ID (optional)
- `created_by`: UUID - ID of admin who created the candidate
- `created_at`: DateTime - Creation timestamp
- `updated_at`: DateTime - Last update timestamp

### CandidateUserListResponse
- `candidates`: Array of `CandidateUserResponse`
- `total`: Integer - Total count of candidates

### Token
- `access_token`: String - JWT access token
- `token_type`: String - Token type (Bearer)

### AllotJDRequest
- `jd_id`: UUID - Job Description ID
- `due_date`: DateTime - Due date for the assignment (optional)
- `status`: String - Assignment status (optional)

### CandidateDecisionRequest
- `jd_id`: UUID - Job Description ID (for decision endpoints)
- `decision`: String - Candidate's decision (accept/reject)
- `status`: String - Decision status
- `email`: String - Candidate's email address
- `password`: String - Candidate's password (for verification)

### CandidateLoginRequest
- `email`: String - Candidate's email address
- `password`: String - Candidate's password

### VerifyPasswordRequest
- `password`: String - Candidate's password (for verification)

### Job Description (JD) Template
- `title`: String - Job title
- `company_name`: String - Company name
- `job_id`: String - Unique job identifier
- `job_family`: String - Job family/category
- `job_level`: String - Job level (e.g., L1, L2, L3, L4)
- `industry`: String - Industry sector
- `department`: String - Department name
- `location`: String - Full location description
- `city`: String - City name
- `country_code`: String - ISO country code
- `seniority`: String - Seniority level
- `salary_range`: String - Salary range display
- `salary_symbol`: String - Currency symbol
- `salary_min_value`: String - Minimum salary value
- `salary_max_value`: String - Maximum salary value
- `salary_period`: String - Salary period (e.g., /yr, /hr)
- `key_skills_and_requirements`: String - Key technical skills and requirements
- `core_competencies`: Array - Core competencies with weights (leadership, behavioral)
- `functional_competencies`: Array - Functional competencies with weights (technical, operational)
- `additional_context`: String - Additional context or special requirements
- `job_description`: Object - Detailed job description with nested sections:
  - `summary`: String - Brief role overview
  - `essential_duties_and_responsibilities`: String - Detailed responsibilities
  - `key_duties`: Array - Key duties with weights
  - `core_competencies`: Array - Core competencies with weights
  - `functional_competencies`: Array - Functional competencies with weights
  - `qualifications_required`: Array - Required qualifications with weights
  - `qualifications_preferred`: Array - Preferred qualifications with weights
  - `eeo_statement`: String - Equal opportunity statement
- `word_count`: Integer - Total word count of the job description

### Template Create/Update Structure
- `template_code`: String - Unique template identifier
- `job_title`: String - Job title
- `company`: String - Company name
- `professional_summary`: String - Brief role overview
- `responsibilities_overview`: String - Detailed responsibilities
- `key_duties`: Array - Weighted duties with point/weight structure
- `core_competencies`: Array - Weighted core competencies
- `functional_competencies`: Array - Weighted functional competencies
- `qualifications_required`: Array - Weighted required qualifications
- `qualifications_preferred`: Array - Weighted preferred qualifications
- `required_licenses_certifications`: Array - License/certification requirements
- `compliance_requirements`: Array - Compliance requirements
- `tools_technologies`: Array - Required tools and technologies
- `equal_opportunity_statement`: String - EEO statement

---

## Error Handling

All endpoints follow consistent error handling:

- **400 Bad Request**: Validation errors, conflicts, forbidden operations
- **401 Unauthorized**: Authentication failures
- **403 Forbidden**: Permission denied, account locked
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Unexpected server errors

Error responses include descriptive messages to help identify the issue.

---

## Security Notes

1. **Account Lockout**: After 3 failed password verification attempts, candidate accounts are locked
2. **Soft Delete**: Candidate deletion is soft delete to preserve data integrity
3. **Admin-only Operations**: Most endpoints require admin privileges for security
4. **JWT Authentication**: All protected endpoints require valid JWT tokens
5. **Password Validation**: Strong password validation enforced during creation and updates
