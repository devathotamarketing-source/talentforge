import uuid
from types import SimpleNamespace
from datetime import datetime
import pytest
from fastapi import HTTPException

from app.schemas.org_template import OrgTemplateCreate, OrgTemplateUpdate
from app.schemas.schemas import JDCreateFromTemplate
from app.routers.org_template_routes import (
    create_org_template,
    list_org_templates,
    get_org_template,
    update_org_template,
    patch_org_template,
    delete_org_template,
    create_jd_from_org_template
)

class MockDb:
    def __init__(self):
        self.added = []
        self.committed = False
        self.refreshed = []
        self.rolled_back = False
        self.deleted = []

    def add(self, item):
        self.added.append(item)

    async def commit(self):
        self.committed = True

    async def refresh(self, item):
        self.refreshed.append(item)

    async def rollback(self):
        self.rolled_back = True
        
    async def delete(self, item):
        self.deleted.append(item)

    async def execute(self, stmt):
        class MockResult:
            def __init__(self, data):
                self._data = data
            def scalar_one_or_none(self):
                return self._data[0] if self._data else None
            def scalars(self):
                class MockScalars:
                    def __init__(self, data):
                        self._data = data
                    def all(self):
                        return self._data
                return MockScalars(self._data)
        
        # Simple mocking for select statements
        return MockResult(self._data if hasattr(self, "_data") else [])

@pytest.mark.asyncio
async def test_create_org_template():
    db = MockDb()
    org_id = uuid.uuid4()
    user_id = uuid.uuid4()
    current_user = SimpleNamespace(id=user_id, org_id=org_id, role="User")
    
    payload = OrgTemplateCreate(
        name="Engineering Custom Design",
        description="Template for engineers",
        design_config={"color": "#00ff00", "font": "Inter"},
        structure={"sections": ["Summary", "Duties"]}
    )

    result = await create_org_template(payload=payload, db=db, current_user=current_user)
    
    assert len(db.added) == 1
    assert db.committed is True
    assert result.name == "Engineering Custom Design"
    assert result.org_id == org_id
    assert result.created_by == user_id
    assert result.design_config == {"color": "#00ff00", "font": "Inter"}

@pytest.mark.asyncio
async def test_list_org_templates():
    db = MockDb()
    org_id = uuid.uuid4()
    current_user = SimpleNamespace(id=uuid.uuid4(), org_id=org_id, role="User")
    
    mock_template = SimpleNamespace(
        id=uuid.uuid4(),
        org_id=org_id,
        name="Design A",
        is_active=True,
        created_at=datetime.now()
    )
    db._data = [mock_template]
    
    result = await list_org_templates(db=db, current_user=current_user)
    
    assert len(result) == 1
    assert result[0].name == "Design A"

@pytest.mark.asyncio
async def test_get_org_template_not_found():
    db = MockDb()
    org_id = uuid.uuid4()
    current_user = SimpleNamespace(id=uuid.uuid4(), org_id=org_id, role="User")
    db._data = []
    
    with pytest.raises(HTTPException) as exc:
        await get_org_template(template_id=uuid.uuid4(), db=db, current_user=current_user)
    assert exc.value.status_code == 404

@pytest.mark.asyncio
async def test_update_org_template_unauthorized():
    db = MockDb()
    org_id = uuid.uuid4()
    creator_id = uuid.uuid4()
    current_user = SimpleNamespace(id=uuid.uuid4(), org_id=org_id, role="User") # Different user, role User
    
    mock_template = SimpleNamespace(
        id=uuid.uuid4(),
        org_id=org_id,
        created_by=creator_id,
        name="Old Name",
        description="Old Desc",
        design_config={},
        structure={},
        is_active=True
    )
    db._data = [mock_template]
    
    payload = OrgTemplateUpdate(name="New Name")
    with pytest.raises(HTTPException) as exc:
        await update_org_template(template_id=mock_template.id, payload=payload, db=db, current_user=current_user)
    assert exc.value.status_code == 403

@pytest.mark.asyncio
async def test_delete_org_template():
    db = MockDb()
    org_id = uuid.uuid4()
    user_id = uuid.uuid4()
    current_user = SimpleNamespace(id=user_id, org_id=org_id, role="User")
    
    mock_template = SimpleNamespace(
        id=uuid.uuid4(),
        org_id=org_id,
        created_by=user_id,
        name="To Delete",
        description="Desc",
        design_config={},
        structure={},
        is_active=True
    )
    db._data = [mock_template]
    
    await delete_org_template(template_id=mock_template.id, db=db, current_user=current_user)
    assert len(db.deleted) == 1
    assert db.committed is True
