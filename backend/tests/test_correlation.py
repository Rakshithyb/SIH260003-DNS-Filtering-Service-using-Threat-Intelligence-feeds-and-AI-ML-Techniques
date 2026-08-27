import pytest
from app.services.rule_engine import evaluate_domain
from app.db import SessionLocal

@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()

def test_correlation_behavior_override(db):
    # A normal domain with no ML/Threat signs, but high behavioral scores
    domain = "google.com" # Normally benign
    
    # We inject tunneling score 90, anomaly score 80
    result = evaluate_domain(db, domain, tunneling_score=90.0, anomaly_score=80.0, behavior_reasons=["High TXT queries"])
    
    assert result.verdict == "blocked"
    assert result.confidence_score == 90.0
    assert result.detection_source == "behavioral_model"
    assert "High TXT queries" in result.reasons

def test_correlation_dga_override(db):
    domain = "sdfghjklzxcvbnmqwertyuiop.com"
    
    result = evaluate_domain(db, domain)
    # The ml_engine will extract features and calculate DGA
    assert result.verdict == "blocked"
    assert result.detection_source == "dga_model"
    assert result.confidence_score > 85.0
    
def test_correlation_highest_wins(db):
    domain = "example.com"
    # Provide various scores
    result = evaluate_domain(db, domain, tunneling_score=50.0, anomaly_score=60.0)
    
    # ML is probably low. Tunneling 50, anomaly 60.
    # So max is 60.
    # threshold is 60 for flag. 60 >= 60 -> TRUE. So "flagged"
    assert result.verdict == "flagged"
    assert result.confidence_score == 60.0
    assert result.detection_source == "behavioral_model"
