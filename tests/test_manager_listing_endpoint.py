import uuid
from types import SimpleNamespace

import pytest

from app.routers.organization_routes import list_managers


@pytest.mark.asyncio
async def test_list_managers_returns_org_name_and_status(monkeypatch):
    org_id = uuid.uuid4()
    current_user = SimpleNamespace(role="Admin", org_id=org_id)

    async def fake_list_users_by_org(db, org_id_value):
        assert org_id_value == org_id
        return [
            SimpleNamespace(
                id=uuid.uuid4(),
                full_name="Jane Manager",
                role="Manager",
                status="active",
                org_id=org_id,
            )
        ]

    async def fake_get_organization_by_id(db, org_id_value):
        assert org_id_value == org_id
        return SimpleNamespace(name="Acme Corp")

    monkeypatch.setattr("app.routers.organization_routes.user_repo.list_users_by_org", fake_list_users_by_org)
    monkeypatch.setattr("app.routers.organization_routes.org_repo.get_organization_by_id", fake_get_organization_by_id)

    result = await list_managers(db=object(), current_user=current_user)

    assert result == [
        {
            "id": str(result[0]["id"]),
            "name": "Jane Manager",
            "orgname": "Acme Corp",
            "status": "active",
        }
    ]
