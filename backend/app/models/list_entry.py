from sqlalchemy import Column, String, DateTime
from app.db import Base
from datetime import datetime, timezone
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class ListEntry(Base):
    __tablename__ = "list_entries"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    domain = Column(String, index=True)
    list_type = Column(String) # "blocklist" | "allowlist"
    added_by = Column(String) # "system" | "admin"
    reason = Column(String)
    date_added = Column(DateTime, default=lambda: datetime.now(timezone.utc))
