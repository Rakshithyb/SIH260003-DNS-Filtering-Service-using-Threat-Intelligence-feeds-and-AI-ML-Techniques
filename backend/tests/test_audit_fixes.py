import pytest
import asyncio
from fastapi.testclient import TestClient
from app.main import app
from app.services.event_manager import event_manager
from app.services.dns_server import dns_transport, start_dns_server, stop_dns_server, executor, AegisDNSProtocol
from app.db import SessionLocal, Base, engine
from app.models.device import Device
from app.security import get_current_user
import threading

def override_get_current_user():
    return {"email": "test@test.com"}

app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield

@pytest.mark.asyncio
async def test_websocket_queue_boundedness():
    queue = await event_manager.subscribe()
    try:
        assert queue.maxsize == 100, "Queue maxsize should be 100 to prevent memory exhaustion"
        
        for i in range(100):
            queue.put_nowait({"test": i})
            
        await event_manager.publish({"test": "overflow"})
        
        assert queue.qsize() == 100
    finally:
        await event_manager.unsubscribe(queue)

def test_api_limit_validation():
    resp = client.get("/devices?limit=2000")
    assert resp.status_code == 422, "API should reject limits over 1000"
    
    resp_valid = client.get("/devices?limit=50")
    assert resp_valid.status_code in [200, 401], "API should accept valid limits"
    
    resp_threats = client.get("/threats?limit=2000")
    assert resp_threats.status_code == 422, "API should reject limits over 1000"

@pytest.mark.asyncio
async def test_concurrent_device_creation():
    protocol = AegisDNSProtocol()
    ip_to_test = "192.168.100.200"
    
    db = SessionLocal()
    db.query(Device).filter(Device.current_ip == ip_to_test).delete()
    db.commit()
    db.close()
    
    import app.services.dns_server
    if not app.services.dns_server.executor:
        from app.config import settings
        settings.DNS_PORT = 5401
        await start_dns_server()
        
    tasks = []
    for _ in range(10):
        tasks.append(
            protocol.log_query(
                domain="concurrent.test",
                source_ip=ip_to_test,
                verdict="allowed",
                detection_source="none",
                confidence_score=0.0,
                risk_score=0.0,
                category=None,
                reasons=[],
                action="allowed",
                threat_category=None,
                ml_score=0.0,
                threat_intel_match=0,
                threat_intel_sources=[],
                rule_match=None,
                rule_reason=None,
                final_reason="Testing",
                dns_response="SUCCESS"
            )
        )
        
    await asyncio.gather(*tasks)
    
    db = SessionLocal()
    devices = db.query(Device).filter(Device.current_ip == ip_to_test).all()
    db.close()
    
    assert len(devices) == 1, f"Expected 1 device, but found {len(devices)} due to race condition"
    assert devices[0].query_count >= 10, "Device query count should reflect all concurrent queries"
