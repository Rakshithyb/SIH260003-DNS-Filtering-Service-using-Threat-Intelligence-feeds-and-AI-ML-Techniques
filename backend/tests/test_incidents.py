import pytest
import asyncio
from app.services.dns_server import AegisDNSProtocol
from app.models.incident import Incident
from app.db import SessionLocal, engine, Base
from dnslib import DNSRecord, QTYPE
import datetime

@pytest.fixture
def db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    yield session
    session.close()

@pytest.mark.asyncio
async def test_incident_creation_and_grouping(db):
    # Clean up
    db.query(Incident).delete()
    db.commit()
    
    protocol = AegisDNSProtocol()
    
    domain = "dga-test-domain-asdfasdfasdf.com"
    ip = "192.168.1.55"
    
    # Simulate a query that gets blocked (DGA)
    await protocol.log_query(
        domain, ip, "blocked", "dga_model", 99.0, 99.0, "dga", ["High entropy"],
        "blocked", "dga", 99.0, 0, [], "dga_model", "High entropy", "DGA Block", "NXDOMAIN"
    )
    
    # Verify incident created
    db.expire_all()
    incident = db.query(Incident).filter(Incident.source_ip == ip).first()
    assert incident is not None
    assert incident.query_count == 1
    assert "High entropy" in incident.detection_signals
    assert incident.severity == "high"
    
    # Simulate a second query
    await protocol.log_query(
        domain, ip, "blocked", "dga_model", 99.0, 99.0, "dga", ["High entropy", "Long length"],
        "blocked", "dga", 99.0, 0, [], "dga_model", "High entropy, Long length", "DGA Block", "NXDOMAIN"
    )
    
    # Verify incident updated (not duplicated)
    db.expire_all()
    incidents = db.query(Incident).filter(Incident.source_ip == ip).all()
    assert len(incidents) == 1
    assert incidents[0].query_count == 2
    assert "Long length" in incidents[0].detection_signals
