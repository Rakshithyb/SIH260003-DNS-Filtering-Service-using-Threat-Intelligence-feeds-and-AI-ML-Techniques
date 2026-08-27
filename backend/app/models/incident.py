from sqlalchemy import Column, String, DateTime, Float, JSON, Integer
from app.db import Base
from datetime import datetime, timezone
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Incident(Base):
    __tablename__ = "incidents"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    query_id = Column(String, nullable=True)
    severity = Column(String) # "high", "medium", "low"
    status = Column(String, default="active") # "active", "resolved"
    source_ip = Column(String, index=True)
    device_id = Column(String, nullable=True, index=True)
    domain = Column(String, nullable=True) # Specific domain
    base_domain = Column(String, index=True)
    action = Column(String, nullable=True) # "blocked", "allowed", "flagged"
    
    # Structured Security Evidence
    threat_category = Column(String, nullable=True)
    threat_score = Column(Float, nullable=True)
    ml_score = Column(Float, nullable=True)
    threat_intel_match = Column(String, nullable=True) # "true"/"false" as string, or boolean if supported. Let's use Boolean but SQLite handles it. We can use String for simplicity if we want, but SQLAlchemy Boolean is fine. Let's use String("true"|"false") or Integer(0|1) -> actually sqlalchemy Boolean works.
    threat_intel_match = Column(Integer, nullable=True) # 1 or 0 for boolean, SQLite compatible
    threat_intel_sources = Column(JSON, default=list, nullable=True)
    rule_match = Column(String, nullable=True)
    rule_reason = Column(String, nullable=True)
    final_reason = Column(String, nullable=True)
    dns_response = Column(String, nullable=True)
    
    start_time = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    query_count = Column(Integer, default=1)
    detection_signals = Column(JSON, default=list)
