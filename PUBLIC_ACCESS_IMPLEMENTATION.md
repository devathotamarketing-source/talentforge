# Public Access to Job Descriptions - Implementation Guide

## Overview
The system now supports public access to Job Descriptions (JDs) marked with `public_view` status. Organization members can easily share job postings with anyone in their organization or externally.

## Workflow

### Step 1: Mark JD as Public View (Admin Only)
1. JD must be in **`final`** or **`approved`** status
2. Admin calls: `PATCH /job_descriptions/{jd_id}/status`
3. Request body: `{"status": "public_view"}`
4. System automatically creates a duplicate JD with `public_view` status
5. Returns both original JD ID and public JD ID

**Request Example:**
```bash
curl -X PATCH http://localhost:8000/job_descriptions/{jd_id}/status \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{"status": "public_view"}'
```

**Response Example:**
```json
{
  "status": "success",
  "message": "JD duplicated and published for public view",
  "original_jd_id": "550e8400-e29b-41d4-a716-446655440000",
  "public_jd_id": "550e8400-e29b-41d4-a716-446655440001",
  "new_status": "public_view"
}
```

## Access Endpoints

### For Authenticated Org Members
**Endpoint:** `GET /job_descriptions/org/public_jds`
- Requires: User authentication
- Shows: All public JDs in user's organization
- Query params: `employment_type`, `skip`, `limit`

**Example:**
```bash
curl http://localhost:8000/job_descriptions/org/public_jds?employment_type=Full-Time \
  -H "Authorization: Bearer {token}"
```

---

### For External Users (No Authentication Required)

#### 1. Browse Organization's Public Job Catalog
**Endpoint:** `GET /job_descriptions/public/catalog/{org_id}`
- **No authentication required**
- Shows: All public JDs for the organization
- Query params: `employment_type`, `skip`, `limit`

**Use Cases:**
- Embed on company career page
- Share public job listing URL
- Candidate can browse without account

**Example:**
```bash
curl http://localhost:8000/job_descriptions/public/catalog/550e8400-e29b-41d4-a716-446655440000
```

**Response:**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "title": "Senior Software Engineer",
    "company_name": "Acme Corp",
    "location": "San Francisco, CA",
    "employment_type": "Full-Time",
    "industry": "Technology",
    "status": "public_view",
    "content": { ... },
    "creator_name": "John Doe",
    ...
  }
]
```

#### 2. View Single Public JD
**Endpoint:** `GET /job_descriptions/public/{public_jd_id}`
- **No authentication required**
- Shows: Full JD details
- Perfect for direct links or embedded views

**Use Cases:**
- Direct link to specific job posting
- Share on social media or job boards
- External applicant portal

**Example:**
```bash
curl http://localhost:8000/job_descriptions/public/550e8400-e29b-41d4-a716-446655440001
```

---

## Implementation Details

### Database Schema
JD Model already supports:
- `status` field with `public_view` as valid status
- `public_jd_id` field to reference the public clone
- `parent_jd_id` field to track original JD

### Access Control
| Endpoint | Auth | Who Can Access |
|----------|------|-----------------|
| `PATCH /job_descriptions/{jd_id}/status` (set to public_view) | ✓ Required | Admin only |
| `GET /org/public_jds` | ✓ Required | Org members |
| `GET /public/catalog/{org_id}` | ✗ Not required | Anyone |
| `GET /public/{public_jd_id}` | ✗ Not required | Anyone |

---

## Use Cases

### 1. Share with Entire Organization
**Employee wants to show all open positions to everyone in company:**
- Use `/org/public_jds` (requires login)
- Perfect for internal job board

### 2. Public Career Page
**Company wants to embed on website:**
```html
<iframe src="https://api.yourcompany.com/job_descriptions/public/catalog/{org_id}"></iframe>
```

### 3. Job Board Integration
**Post specific job to external job boards:**
- Use public JD ID from Step 1
- Create link: `https://yourcompany.com/careers/{public_jd_id}`
- Share anywhere without authentication required

### 4. Candidate Application Link
**Include in job posting:**
```
Apply here: https://yourcompany.com/job/{public_jd_id}
```

---

## Query Parameters

### Filtering by Employment Type
```bash
# Filter to Full-Time jobs only
GET /job_descriptions/public/catalog/{org_id}?employment_type=Full-Time

# Filter to multiple types
GET /job_descriptions/public/catalog/{org_id}?employment_type=Full-Time,Contract
```

### Pagination
```bash
# Skip first 20, return next 10
GET /job_descriptions/public/catalog/{org_id}?skip=20&limit=10
```

---

## Frontend Integration Example

### React Component to Display Public Jobs
```javascript
import React, { useState, useEffect } from 'react';

function PublicJobCatalog({ orgId }) {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch(`/api/job_descriptions/public/catalog/${orgId}`)
      .then(res => res.json())
      .then(data => {
        setJobs(data);
        setLoading(false);
      });
  }, [orgId]);

  if (loading) return <div>Loading jobs...</div>;

  return (
    <div>
      <h1>Open Positions</h1>
      {jobs.map(job => (
        <div key={job.id}>
          <h2>{job.title}</h2>
          <p>{job.location}</p>
          <p>{job.employment_type}</p>
          <a href={`/jobs/${job.id}`}>View Details</a>
        </div>
      ))}
    </div>
  );
}
```

---

## Security Notes

✅ **What's Protected:**
- Only Admins can set JDs to `public_view`
- Original JD remains private (if not public)
- Public access is read-only
- No edit/delete permissions for public endpoints

⚠️ **What's Public:**
- Anyone with org_id can see the public catalog
- Anyone with public_jd_id can see that JD
- Consider sharing org_id/public_jd_id carefully if sensitive

---

## Troubleshooting

### "JD can only be moved to public_view from final or approved status"
**Solution:** Finalize the JD first
```bash
PATCH /job_descriptions/{jd_id}/finalize
```

### "Only Admin can publish JDs for public view"
**Solution:** Ensure user has Admin role

### Public endpoint returning 404
**Solution:** Verify the public_jd_id (not the original jd_id)
- Use the `public_jd_id` from the status update response

---

## Summary

**For Org Members:**
- Use `GET /org/public_jds` to see all public jobs (requires login)
- Admins use `PATCH /{jd_id}/status` to publish JDs

**For External Users:**
- Use `GET /public/catalog/{org_id}` to browse all public jobs (no login needed)
- Use `GET /public/{public_jd_id}` to view specific job (no login needed)
