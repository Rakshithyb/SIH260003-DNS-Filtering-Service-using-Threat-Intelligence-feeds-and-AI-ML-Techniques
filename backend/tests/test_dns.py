import pytest
import asyncio
import socket
from dnslib import DNSRecord, QTYPE, RCODE
from app.config import settings
from app.services.dns_server import start_dns_server, stop_dns_server
from app.db import SessionLocal
from app.models.list_entry import ListEntry
from app.models.query import Query as QueryModel

import pytest_asyncio

@pytest.fixture(scope="module")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

import os

# Global counter for port
_test_port = 5400

@pytest_asyncio.fixture(autouse=True)
async def setup_test_env():
    global _test_port
    _test_port += 1
    
    # Configure test settings
    settings.DNS_HOST = "127.0.0.1"
    settings.DNS_PORT = _test_port
    settings.UPSTREAM_DNS = "8.8.8.8"
    settings.UPSTREAM_DNS_PORT = 53
    settings.DNS_ENABLED = True

    # Insert test data
    db = SessionLocal()
    # Add phase1-block.test to blocklist
    existing = db.query(ListEntry).filter(ListEntry.domain == "phase1-block.test").first()
    if not existing:
        entry = ListEntry(domain="phase1-block.test", list_type="blocklist", added_by="admin")
        db.add(entry)
        db.commit()
    db.close()

    await start_dns_server()
    yield
    await stop_dns_server()

async def send_dns_query(domain, qtype="A"):
    global _test_port
    port = _test_port
    q = DNSRecord.question(domain, qtype)
    
    loop = asyncio.get_running_loop()
    
    # We use a simple UDP socket for the client
    on_con_lost = loop.create_future()
    on_response = loop.create_future()
    
    class ClientProtocol(asyncio.DatagramProtocol):
        def __init__(self, message, on_response):
            self.message = message
            self.on_response = on_response
            self.transport = None

        def connection_made(self, transport):
            self.transport = transport
            self.transport.sendto(self.message)

        def datagram_received(self, data, addr):
            if not self.on_response.done():
                self.on_response.set_result(data)
            self.transport.close()

        def error_received(self, exc):
            if not self.on_response.done():
                self.on_response.set_exception(exc)

        def connection_lost(self, exc):
            on_con_lost.set_result(True)

    transport, protocol = await loop.create_datagram_endpoint(
        lambda: ClientProtocol(q.pack(), on_response),
        remote_addr=('127.0.0.1', port)
    )

    try:
        data = await asyncio.wait_for(on_response, timeout=5.0)
        return DNSRecord.parse(data), q
    finally:
        transport.close()

@pytest.mark.asyncio
async def test_a_allowed_forwarded():
    resp, req = await send_dns_query("example.com")
    assert resp.header.rcode == getattr(RCODE, 'NOERROR', 0)
    assert len(resp.rr) > 0
    assert resp.header.id == req.header.id

@pytest.mark.asyncio
async def test_aaaa_allowed_forwarded():
    resp, req = await send_dns_query("example.com", "AAAA")
    assert resp.header.rcode == getattr(RCODE, 'NOERROR', 0)
    assert len(resp.rr) > 0
    assert resp.header.id == req.header.id

@pytest.mark.asyncio
async def test_phase1_block_nxdomain():
    resp, req = await send_dns_query("phase1-block.test")
    assert resp.header.rcode == getattr(RCODE, 'NXDOMAIN', 3)
    assert len(resp.rr) == 0

@pytest.mark.asyncio
async def test_unsupported_query_type():
    resp, req = await send_dns_query("example.com", "MX")
    assert resp.header.rcode == getattr(RCODE, 'NOTIMP', 4)

@pytest.mark.asyncio
async def test_domain_normalization():
    resp, req = await send_dns_query("PHASE1-BLOCK.TEST.")
    assert resp.header.rcode == getattr(RCODE, 'NXDOMAIN', 3)

@pytest.mark.asyncio
async def test_query_model_logging():
    # Allow some time for async DB write
    await asyncio.sleep(0.5)
    db = SessionLocal()
    q = db.query(QueryModel).filter(QueryModel.domain == "phase1-block.test").order_by(QueryModel.timestamp.desc()).first()
    assert q is not None
    assert q.verdict == "blocked"
    assert q.detection_source == "manual_rule"
    db.close()

@pytest.mark.asyncio
async def test_upstream_dns_not_tracked_as_device():
    # Send query FROM UPSTREAM_DNS IP
    # Since we can't easily spoof source IP on loopback in a normal socket,
    # we'll just mock the device tracking function or test the logic directly.
    # Actually, we can just check if 8.8.8.8 exists in the DB, it shouldn't.
    db = SessionLocal()
    from app.models.device import Device
    upstream_device = db.query(Device).filter(Device.current_ip == settings.UPSTREAM_DNS).first()
    assert upstream_device is None, "Upstream DNS server should never be tracked as a client device"
    
    resolved_ip_device = db.query(Device).filter(Device.current_ip == "93.184.216.34").first()
    assert resolved_ip_device is None, "Resolved destination IPs should not be tracked as client devices"
    db.close()
