import uuid
from types import SimpleNamespace
from datetime import datetime
import pytest
from fastapi import HTTPException

from app.schemas.org_template_jd import OrgTemplateJDCreate, OrgTemplateJDUpdate
from app.routers.org_template_jd_routes import (
    create_prepared_jd,
    list_prepared_jds,
    get_prepared_jd,
    update_prepared_jd,
    delete_prepared_jd
)

class MockDb:
    def __init__(self):
        self.added = []
        self.committed = False
        self.refreshed = []
        self.deleted = []
        self._get_results = {}

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.committed = True

    async def refresh(self, item):
        self.refreshed.append(item)
        
    async def delete(self, item):
        self.deleted.append(item)

    async def get(self, model_class, id):
        return self._get_results.get((model_class, id))

    async def execute(self, stmt):
        class MockResult:
            def __init__(self, data):
                self._data = data
            def scalars(self):
                class MockScalars:
                    def __init__(self, data):
                        self._data = data
                    def all(self):
                        return self._data
                return MockScalars(self._data)
        return MockResult(self._data if hasattr(self, "_data") else [])

@pytest.mark.asyncio
async def test_create_prepared_jd():
    db = MockDb()
    org_id = uuid.uuid4()
    user_id = uuid.uuid4()
    template_id = uuid.uuid4()
    current_user = SimpleNamespace(id=user_id, org_id=org_id)
    
    async def mock_get(model_class, id):
        return SimpleNamespace(id=template_id, org_id=org_id)
    db.get = mock_get

    payload = OrgTemplateJDCreate(
        org_template_id=template_id,
        title="Prepared Software Engineer",
        department="Engineering",
        location="Remote",
        employment_type="Full-Time",
        salary_range="100k-120k",
        key_skills="Python, FastAPI",
        banner_image_url="http://example.com/banner.png",
        design_config={"color": "#4f46e5"},
        sections_content={"Summary": "A prepared JD text"}
    )

    result = await create_prepared_jd(payload=payload, db=db, current_user=current_user)
    
    assert len(db.added) == 1
    assert db.committed is True
    assert result.title == "Prepared Software Engineer"
    assert result.org_id == org_id
    assert result.created_by == user_id
    assert result.banner_image_url == "http://example.com/banner.png"

@pytest.mark.asyncio
async def test_list_prepared_jds():
    db = MockDb()
    org_id = uuid.uuid4()
    current_user = SimpleNamespace(id=uuid.uuid4(), org_id=org_id)
    
    mock_jd = SimpleNamespace(
        id=uuid.uuid4(),
        org_id=org_id,
        title="Prepared Lead",
        created_at=datetime.now()
    )
    db._data = [mock_jd]
    
    result = await list_prepared_jds(db=db, current_user=current_user)
    
    assert len(result) == 1
    assert result[0].title == "Prepared Lead"

@pytest.mark.asyncio
async def test_get_prepared_jd_not_found():
    db = MockDb()
    current_user = SimpleNamespace(id=uuid.uuid4(), org_id=uuid.uuid4())
    
    async def mock_get(model_class, id):
        return None
    db.get = mock_get
    
    with pytest.raises(HTTPException) as exc:
        await get_prepared_jd(id=uuid.uuid4(), db=db, current_user=current_user)
    assert exc.value.status_code == 404
