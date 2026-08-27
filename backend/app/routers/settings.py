from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.settings import Settings as SettingsModel
from app.schemas import Settings, SettingsUpdate, FeedStatus
from app.security import get_current_user
from app.services.cache import verdict_cache
from datetime import datetime, timezone

router = APIRouter(prefix="/settings", tags=["settings"], dependencies=[Depends(get_current_user)])

@router.get("", response_model=Settings)
def get_settings(db: Session = Depends(get_db)):
    settings_obj = db.query(SettingsModel).first()
    if not settings_obj:
        raise HTTPException(status_code=404, detail="Settings not found")
        
    # Fetch real feed status
    from app.models.threat_feed import FeedStatus as FeedStatusModel
    feed_models = db.query(FeedStatusModel).all()
    feeds = []
    for f in feed_models:
        feeds.append({
            "name": f.name,
            "status": f.status,
            "last_sync": f.last_sync.isoformat() if f.last_sync else None,
            "indicator_count": f.indicator_count,
            "error_message": f.error_message
        })
    return {
        "ml_threshold": settings_obj.ml_threshold,
        "feeds": feeds,
        "notify_email": settings_obj.notify_email,
        "notify_slack": settings_obj.notify_slack,
        "blocked_tlds": settings_obj.blocked_tlds or [],
        "blocked_patterns": settings_obj.blocked_patterns or []
    }

@router.patch("", response_model=Settings)
def update_settings(update: SettingsUpdate, db: Session = Depends(get_db)):
    settings_obj = db.query(SettingsModel).first()
    if not settings_obj:
        raise HTTPException(status_code=404, detail="Settings not found")
        
    if update.ml_threshold is not None:
        settings_obj.ml_threshold = update.ml_threshold
    if update.notify_email is not None:
        settings_obj.notify_email = update.notify_email
    if update.notify_slack is not None:
        settings_obj.notify_slack = update.notify_slack
    if update.blocked_tlds is not None:
        import re
        # Validate TLDs (basic alphanumeric/hyphens)
        clean_tlds = []
        for t in update.blocked_tlds:
            t = t.strip().lower()
            if t.startswith('.'):
                t = t[1:]
            if re.match(r'^[a-z0-9-]+$', t):
                clean_tlds.append(t)
        settings_obj.blocked_tlds = clean_tlds
    if update.blocked_patterns is not None:
        # Validate patterns to avoid unsafe regex.
        # We will treat patterns as literal string matching (domain.contains(pattern))
        # to satisfy "avoid unsafe regex evaluation" and "clearly define whether patterns are literal, wildcard, or regex"
        # We define it as literal substring matching.
        clean_patterns = [p.strip().lower() for p in update.blocked_patterns if p.strip()]
        settings_obj.blocked_patterns = clean_patterns
        
    db.commit()
    
    # Invalidate DNS cache since security policies changed
    verdict_cache.clear()
    
    return get_settings(db) # re-fetch to get complete model with mock feeds
