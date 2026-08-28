"""
Test script for Section CRUD operations.
Tests the unified section architecture with metadata-driven visibility.
"""
import pytest
from uuid import uuid4
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.mark.asyncio
async def test_add_section_success(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test successfully adding a new section to a JD."""
    # First create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Section CRUD",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a new section
    section_response = await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "company_benefits",
            "section_label": "Company Benefits",
            "content": "Health insurance, 401k matching, remote work",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    assert section_response.status_code == 200
    data = section_response.json()
    assert data["section_key"] == "company_benefits"
    assert data["section_label"] == "Company Benefits"
    assert data["include_in_pdf"] is True
    assert data["include_in_csod"] is True


@pytest.mark.asyncio
async def test_add_section_with_points(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test adding a section with weighted points."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Points Section",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section with weighted points
    section_response = await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "required_skills",
            "section_label": "Required Skills",
            "content": [
                {"point": "Python", "weight": 40},
                {"point": "JavaScript", "weight": 30},
                {"point": "SQL", "weight": 30}
            ],
            "section_type": "points",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    assert section_response.status_code == 200
    data = section_response.json()
    assert data["section_key"] == "required_skills"
    assert data["section_type"] == "points"


@pytest.mark.asyncio
async def test_add_section_duplicate_key(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that adding a section with duplicate key fails."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Duplicate Key",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add first section
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "test_section",
            "section_label": "Test Section",
            "content": "Test content",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Try to add duplicate
    duplicate_response = await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "test_section",
            "section_label": "Test Section 2",
            "content": "Different content",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    assert duplicate_response.status_code == 400
    assert "already exists" in duplicate_response.json()["detail"]


@pytest.mark.asyncio
async def test_add_section_20_limit(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that adding more than 20 sections fails."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for 20 Section Limit",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add 20 sections
    for i in range(20):
        response = await client.post(
            f"/job_descriptions/{jd_id}/sections",
            json={
                "section_key": f"section_{i}",
                "section_label": f"Section {i}",
                "content": f"Content {i}",
                "section_type": "text",
                "include_in_pdf": True,
                "include_in_csod": True
            },
            headers=auth_headers
        )
        assert response.status_code == 200
    
    # Try to add 21st section
    overflow_response = await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "section_21",
            "section_label": "Section 21",
            "content": "Content 21",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    assert overflow_response.status_code == 400
    assert "Maximum 20 sections" in overflow_response.json()["detail"]


@pytest.mark.asyncio
async def test_delete_section(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test deleting a section from a JD."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Delete Section",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "to_delete",
            "section_label": "To Delete",
            "content": "This will be deleted",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Delete the section
    delete_response = await client.delete(
        f"/job_descriptions/{jd_id}/sections/to_delete",
        headers=auth_headers
    )
    assert delete_response.status_code == 200
    assert "deleted successfully" in delete_response.json()["message"]


@pytest.mark.asyncio
async def test_rename_section(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test renaming a section's display label."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Rename Section",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "old_name",
            "section_label": "Old Name",
            "content": "Test content",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Rename the section
    rename_response = await client.patch(
        f"/job_descriptions/{jd_id}/sections/old_name/rename",
        json={"new_label": "New Name"},
        headers=auth_headers
    )
    assert rename_response.status_code == 200
    assert "renamed to 'New Name'" in rename_response.json()["message"]


@pytest.mark.asyncio
async def test_update_section_metadata(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test updating section metadata flags."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Metadata Update",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Add a section
    await client.post(
        f"/job_descriptions/{jd_id}/sections",
        json={
            "section_key": "metadata_test",
            "section_label": "Metadata Test",
            "content": "Test content",
            "section_type": "text",
            "include_in_pdf": True,
            "include_in_csod": True
        },
        headers=auth_headers
    )
    
    # Update metadata to exclude from PDF
    metadata_response = await client.patch(
        f"/job_descriptions/{jd_id}/sections/metadata_test/metadata",
        json={"include_in_pdf": False},
        headers=auth_headers
    )
    assert metadata_response.status_code == 200
    assert metadata_response.json()["metadata"]["include_in_pdf"] is False
    assert metadata_response.json()["metadata"]["include_in_csod"] is True
    
    # Update metadata to exclude from CSOD
    metadata_response2 = await client.patch(
        f"/job_descriptions/{jd_id}/sections/metadata_test/metadata",
        json={"include_in_csod": False},
        headers=auth_headers
    )
    assert metadata_response2.status_code == 200
    assert metadata_response2.json()["metadata"]["include_in_csod"] is False


@pytest.mark.asyncio
async def test_section_not_found(client: AsyncClient, db: AsyncSession, auth_headers):
    """Test that operations on non-existent sections return 404."""
    # Create a JD
    jd_response = await client.post(
        "/job_descriptions/generate",
        json={
            "title": "Test JD for Not Found",
            "industry": "Technology",
            "location": "Remote",
            "country_code": "US",
            "seniority": "Mid",
            "input_prompt": "A test job description"
        },
        headers=auth_headers
    )
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]
    
    # Try to delete non-existent section
    delete_response = await client.delete(
        f"/job_descriptions/{jd_id}/sections/non_existent",
        headers=auth_headers
    )
    assert delete_response.status_code == 404
    
    # Try to rename non-existent section
    rename_response = await client.patch(
        f"/job_descriptions/{jd_id}/sections/non_existent/rename",
        json={"new_label": "New Name"},
        headers=auth_headers
    )
    assert rename_response.status_code == 404
    
    # Try to update metadata for non-existent section
    metadata_response = await client.patch(
        f"/job_descriptions/{jd_id}/sections/non_existent/metadata",
        json={"include_in_pdf": False},
        headers=auth_headers
    )
    assert metadata_response.status_code == 404
