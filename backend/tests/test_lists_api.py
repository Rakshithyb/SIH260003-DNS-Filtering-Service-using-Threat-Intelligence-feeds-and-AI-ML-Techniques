import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app
from app.security import get_current_user
from app.db import SessionLocal, engine, Base
from app.models.list_entry import ListEntry
from app.services.dns_server import AegisDNSProtocol

def override_get_current_user():
    return {"email": "test@test.com"}

app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture
def clean_lists():
    db = SessionLocal()
    db.query(ListEntry).delete()
    db.commit()
    db.close()

def test_create_block_rule(clean_lists):
    resp = client.post("/lists", json={"domain": "block.test", "listType": "blocklist", "reason": "test block"})
    assert resp.status_code == 200
    assert resp.json()["domain"] == "block.test"

def test_create_allow_rule(clean_lists):
    resp = client.post("/lists", json={"domain": "allow.test", "listType": "allowlist", "reason": "test allow"})
    assert resp.status_code == 200
    assert resp.json()["domain"] == "allow.test"

def test_duplicate_rule(clean_lists):
    resp1 = client.post("/lists", json={"domain": "dup.test", "listType": "blocklist", "reason": "test"})
    assert resp1.status_code == 200
    
    resp2 = client.post("/lists", json={"domain": "dup.test", "listType": "blocklist", "reason": "test"})
    assert resp2.status_code == 409
    assert "Domain already in this list" in resp2.json()["detail"]

def test_invalid_list_type(clean_lists):
    resp = client.post("/lists", json={"domain": "invalid.test", "listType": "invalid", "reason": "test"})
    assert resp.status_code == 422 # Pydantic validation error

@pytest.mark.asyncio
async def test_rule_enforced_by_dns(clean_lists):
    # Create block rule
    client.post("/lists", json={"domain": "dns-block.test", "listType": "blocklist", "reason": "DNS block test"})
    
    protocol = AegisDNSProtocol()
    # Mock transport
    from unittest.mock import MagicMock
    protocol.transport = MagicMock()
    
    # We need to test if rule engine blocks it.
    from app.services.rule_engine import evaluate_domain
    db = SessionLocal()
    result = evaluate_domain(db, "dns-block.test")
    db.close()
    
    assert result.verdict == "blocked"
    assert result.detection_source == "manual_rule"
    assert "Matched administrative blocklist" in result.reasons
