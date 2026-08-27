from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from app.db import Base
from datetime import datetime, timezone
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Query(Base):
    __tablename__ = "queries"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    domain = Column(String, index=True)
    source_ip = Column(String)
    verdict = Column(String) # "blocked" | "allowed" | "flagged"
    detection_source = Column(String) # "threat_intel" | "ai_model" | "manual_rule"
    confidence_score = Column(Float)
    category = Column(String, nullable=True) # "phishing" | "malware" | "dga" | "spam" | "typosquat" | null
    risk_score = Column(Float, default=0.0)
    reasons = Column(JSON, default=list) # Still keeping reasons for backward compat
    
    # Structured Security Evidence
    action = Column(String, nullable=True)
    threat_category = Column(String, nullable=True)
    ml_score = Column(Float, nullable=True)
    threat_intel_match = Column(Integer, nullable=True) # 1 or 0
    threat_intel_sources = Column(JSON, default=list, nullable=True)
    rule_match = Column(String, nullable=True)
    rule_reason = Column(String, nullable=True)
    final_reason = Column(String, nullable=True)
    dns_response = Column(String, nullable=True)
    
    incident_id = Column(String, nullable=True)
    device_id = Column(String, nullable=True)
