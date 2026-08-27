from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.models.threat_feed import ThreatFeedEntry, FeedStatus as FeedStatusModel
from app.security import get_current_user
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from app.schemas import FeedStatus

router = APIRouter(prefix="/threats", tags=["threats"])

class ThreatSchema(BaseModel):
    id: str
    domain: str
    source: str
    category: str
    dateAdded: datetime

    model_config = ConfigDict(from_attributes=True)

class ThreatFeedResponse(BaseModel):
    total_indicators: int
    feeds: List[FeedStatus]
    threats: List[ThreatSchema]
    
    model_config = ConfigDict(populate_by_name=True)

@router.get("/", response_model=ThreatFeedResponse)
def get_threats(db: Session = Depends(get_db), current_user=Depends(get_current_user), limit: int = Query(500, le=1000)):
    total_count = db.query(ThreatFeedEntry).count()
    
    feed_models = db.query(FeedStatusModel).all()
    feeds = []
    for f in feed_models:
        feeds.append(FeedStatus(
            name=f.name,
            status=f.status,
            last_sync=f.last_sync.isoformat() if f.last_sync else None,
            indicator_count=f.indicator_count,
            error_message=f.error_message
        ))
        
    threats = db.query(ThreatFeedEntry).order_by(ThreatFeedEntry.date_added.desc()).limit(limit).all()
    
    result = []
    for t in threats:
        result.append({
            "id": t.domain,
            "domain": t.domain,
            "source": t.source,
            "category": t.category,
            "dateAdded": t.date_added
        })
        
    return ThreatFeedResponse(
        total_indicators=total_count,
        feeds=feeds,
        threats=result
    )
