from sqlalchemy import Column, String, DateTime, Integer, Float
from app.db import Base
from datetime import datetime, timezone
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Device(Base):
    __tablename__ = "devices"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    mac_address = Column(String, unique=True, index=True, nullable=True) # Optional, usually DNS servers only see IP unless DHCP is integrated
    current_ip = Column(String, index=True)
    hostname = Column(String, nullable=True)
    display_name = Column(String, nullable=True)
    device_type = Column(String, nullable=True, default="unknown")
    operating_system = Column(String, nullable=True, default="unknown")
    identity_source = Column(String, nullable=True, default="unknown")
    identity_confidence = Column(Float, nullable=True, default=0.0)
    first_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    last_seen = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    query_count = Column(Integer, default=1)
    blocked_queries = Column(Integer, default=0)
    status = Column(String, default="active") # "active", "offline"
