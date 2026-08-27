import pytest
import time
from dnslib import QTYPE
from app.services.behavior_engine import behavior_tracker, BehaviorTracker

@pytest.fixture
def tracker():
    return BehaviorTracker(window_seconds=1)

def test_normal_behavior(tracker):
    tunneling, anomaly, reasons = tracker.analyze_behavior("192.168.1.1", "google.com", QTYPE.A)
    assert tunneling == 0.0
    assert anomaly == 0.0

def test_query_burst(tracker):
    ip = "10.0.0.1"
    domain = "example.com"
    for _ in range(101):
        tunnel, anom, reasons = tracker.analyze_behavior(ip, domain, QTYPE.A)
        
    assert anom >= 40.0
    assert any("burst" in r for r in reasons)

def test_txt_anomaly(tracker):
    ip = "10.0.0.2"
    domain = "tunnel.com"
    for _ in range(11):
        tunnel, anom, reasons = tracker.analyze_behavior(ip, domain, QTYPE.TXT)
        
    assert tunnel >= 40.0
    assert any("TXT" in r for r in reasons)

def test_subdomain_diversity(tracker):
    ip = "10.0.0.3"
    for i in range(25):
        domain = f"data{i}.evil.com"
        tunnel, anom, reasons = tracker.analyze_behavior(ip, domain, QTYPE.A)
        
    assert tunnel >= 40.0
    assert anom >= 20.0
    assert any("diversity" in r for r in reasons)

def test_sliding_window_expiration(tracker):
    ip = "10.0.0.4"
    domain = "expire.com"
    for _ in range(15): # Trigger some TXT
        tracker.analyze_behavior(ip, domain, QTYPE.TXT)
        
    tunnel, anom, reasons = tracker.analyze_behavior(ip, domain, QTYPE.TXT)
    assert tunnel > 0 # High score
    
    # Wait for window to expire
    time.sleep(1.1)
    
    tunnel2, anom2, reasons2 = tracker.analyze_behavior(ip, domain, QTYPE.TXT)
    assert tunnel2 == 0.0 # Score resets
