import pytest
import asyncio
from unittest.mock import patch, MagicMock
from app.services.dns_server import AegisDNSProtocol
from app.models.incident import Incident
from app.models.query import Query as QueryModel
from app.models.device import Device
from app.db import SessionLocal
from datetime import datetime, timezone

@pytest.fixture
def clean_db():
    db = SessionLocal()
    db.query(Incident).delete()
    db.query(QueryModel).delete()
    db.query(Device).delete()
    db.commit()
    yield db
    db.close()

@pytest.fixture
def mock_dns_server():
    server = AegisDNSProtocol()
    server.transport = MagicMock()
    
    # We need to initialize the global executor in dns_server for the test
    import app.services.dns_server as ds
    from concurrent.futures import ThreadPoolExecutor
    ds.executor = ThreadPoolExecutor(max_workers=1)
    
    yield server
    
    ds.executor.shutdown(wait=False)
    ds.executor = None

@pytest.mark.asyncio
async def test_phase5_log_query_blocked(clean_db, mock_dns_server):
    # Simulate a blocked query
    await mock_dns_server.log_query(
        domain="malicious.com",
        source_ip="192.168.1.50",
        verdict="blocked",
        detection_source="threat_intel",
        confidence_score=99.0,
        risk_score=99.0,
        category="phishing",
        reasons=["Matched threat feed: OpenPhish"],
        action="blocked",
        threat_category="phishing",
        ml_score=85.0,
        threat_intel_match=1,
        threat_intel_sources=["OpenPhish"],
        rule_match=None,
        rule_reason=None,
        final_reason="Known malicious domain (OpenPhish)",
        dns_response="NXDOMAIN"
    )
    
    # Give background task time to run
    await asyncio.sleep(0.1)
    
    # Check DB
    query = clean_db.query(QueryModel).filter(QueryModel.domain == "malicious.com").first()
    assert query is not None
    assert query.action == "blocked"
    assert query.threat_intel_match == 1
    assert query.dns_response == "NXDOMAIN"
    
    # Check Incident
    incident = clean_db.query(Incident).filter(Incident.base_domain == "malicious.com").first()
    assert incident is not None
    assert incident.query_count == 1
    assert incident.threat_category == "phishing"
    assert incident.query_id == query.id

@pytest.mark.asyncio
async def test_phase5_log_query_allowed_no_incident(clean_db, mock_dns_server):
    # Simulate an allowed query
    await mock_dns_server.log_query(
        domain="google.com",
        source_ip="192.168.1.50",
        verdict="allowed",
        detection_source="none",
        confidence_score=0.0,
        risk_score=0.0,
        category=None,
        reasons=["No suspicious indicators found"],
        action="allowed",
        threat_category=None,
        ml_score=0.0,
        threat_intel_match=0,
        threat_intel_sources=[],
        rule_match=None,
        rule_reason=None,
        final_reason="No suspicious indicators found",
        dns_response="SUCCESS"
    )
    
    await asyncio.sleep(0.1)
    
    # Query should exist
    query = clean_db.query(QueryModel).filter(QueryModel.domain == "google.com").first()
    assert query is not None
    assert query.action == "allowed"
    
    # Incident should NOT exist
    incident = clean_db.query(Incident).filter(Incident.base_domain == "google.com").first()
    assert incident is None
