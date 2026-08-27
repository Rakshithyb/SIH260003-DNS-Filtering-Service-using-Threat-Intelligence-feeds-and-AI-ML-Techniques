from sqlalchemy import Column, String, Float, Boolean, Integer, JSON
from app.db import Base

class Settings(Base):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, default=1)
    ml_threshold = Column(Float, default=85.0)
    notify_email = Column(Boolean, default=True)
    notify_slack = Column(Boolean, default=False)
    blocked_tlds = Column(JSON, default=list)
    blocked_patterns = Column(JSON, default=list)
    
    auto_block_threshold = Column(Float, default=80.0)
    auto_flag_threshold = Column(Float, default=60.0)
    dga_detection_enabled = Column(Boolean, default=True)
    tunneling_detection_enabled = Column(Boolean, default=True)
