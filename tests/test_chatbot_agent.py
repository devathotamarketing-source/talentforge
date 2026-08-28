import uuid
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException
from types import SimpleNamespace

from app.routers.chatbot_routes import require_admin_or_super_admin, query_chatbot, get_chatbot_dashboard_page
from app.schemas.chatbot_schemas import ChatbotQueryRequest, ChatbotQueryResponse, VisualizationWidget

@pytest.mark.asyncio
async def test_require_admin_or_super_admin_allows_admin():
    admin_user = SimpleNamespace(role="Admin")
    res = await require_admin_or_super_admin(admin_user)
    assert res == admin_user

@pytest.mark.asyncio
async def test_require_admin_or_super_admin_allows_super_admin():
    super_admin = SimpleNamespace(role="Super_Admin")
    res = await require_admin_or_super_admin(super_admin)
    assert res == super_admin

@pytest.mark.asyncio
async def test_require_admin_or_super_admin_denies_regular_user():
    regular_user = SimpleNamespace(role="User")
    with pytest.raises(HTTPException) as exc_info:
        await require_admin_or_super_admin(regular_user)
    assert exc_info.value.status_code == 403
    assert "restricted" in exc_info.value.detail

@pytest.mark.asyncio
async def test_query_chatbot_success(monkeypatch):
    mock_user = SimpleNamespace(id=uuid.uuid4(), role="Admin", org_id=uuid.uuid4())
    payload = ChatbotQueryRequest(message="Show me organization metrics")
    
    mock_response = ChatbotQueryResponse(
        message="Here are the metrics:",
        visualizations=[
            VisualizationWidget(
                chart_type="bar",
                title="Status counts",
                data=[{"label": "draft", "value": 5}],
                metrics=None
            )
        ]
    )
    
    async def mock_query_agent(db, user, query):
        assert query == "Show me organization metrics"
        assert user == mock_user
        return mock_response
        
    monkeypatch.setattr("app.routers.chatbot_routes.chatbot_service.query_agent", mock_query_agent)
    
    result = await query_chatbot(payload=payload, db=object(), current_user=mock_user)
    assert result == mock_response
    assert result.message == "Here are the metrics:"
    assert len(result.visualizations) == 1
    assert result.visualizations[0].chart_type == "bar"
