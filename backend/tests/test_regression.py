import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services.behavior_engine import BehaviorTracker
from dnslib import QTYPE
from unittest.mock import patch, MagicMock

client = TestClient(app)

def test_api_incidents_prefix():
    """
    Regression test: verify that the incidents API is mounted at /incidents,
    not /api/incidents, matching frontend expectations.
    """
    # Just need to check that a GET to /incidents/ returns 401 (unauthorized) or 200, but not 404
    response = client.get("/incidents/")
    assert response.status_code in (401, 200), f"Expected 401 or 200, got {response.status_code}. Did the prefix change to /api/incidents again?"

def test_behavior_tracker_memory_bounds():
    """
    Regression test: verify that BehaviorTracker caps the number of queries
    in a window to 1000 per client to prevent OOM on UDP floods.
    """
    tracker = BehaviorTracker(window_seconds=60, max_clients=10, max_domains_per_client=5)
    
    source_ip = "192.168.1.1"
    
    # Simulate a flood of 2000 queries instantly to the same base domain
    for i in range(2000):
        tracker.analyze_behavior(source_ip, f"sub{i}.example.com", QTYPE.A)
        
    client_data = tracker.clients[source_ip]
    assert len(client_data['queries']) <= 1000, f"Query list size is unbounded: {len(client_data['queries'])}"
    
    # Also verify max_domains_per_client works
    div_data = tracker.diversity[(source_ip, "example.com")]
    assert len(div_data['subdomains']) <= 5, f"Subdomains set size is unbounded: {len(div_data['subdomains'])}"
