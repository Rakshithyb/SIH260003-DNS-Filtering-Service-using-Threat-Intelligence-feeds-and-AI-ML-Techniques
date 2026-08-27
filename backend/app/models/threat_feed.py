from sqlalchemy import Column, String, DateTime, Integer
from app.db import Base
from datetime import datetime, timezone

class ThreatFeedEntry(Base):
    __tablename__ = "threat_feed_entries"
    
    domain = Column(String, primary_key=True, index=True)
    source = Column(String) # e.g. "PhishTank", "URLhaus", "OpenPhish"
    category = Column(String)
    date_added = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class FeedStatus(Base):
    __tablename__ = "feed_status"
    
    name = Column(String, primary_key=True)
    status = Column(String) # "ACTIVE", "ERROR", "DOWN", "SYNCING"
    last_sync = Column(DateTime, nullable=True)
    indicator_count = Column(Integer, default=0)
    error_message = Column(String, nullable=True)
