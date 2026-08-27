from fastapi import APIRouter, Depends, Query as FastApiQuery, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.models.query import Query
from app.models.device import Device
from app.models.list_entry import ListEntry as ListEntryModel
from app.schemas import DNSQuery
from app.security import get_current_user

router = APIRouter(prefix="/queries", tags=["queries"], dependencies=[Depends(get_current_user)])

@router.get("/recent", response_model=List[DNSQuery])
def get_recent_queries(limit: int = FastApiQuery(50, ge=1, le=1000), db: Session = Depends(get_db)):
    # Using alias generator in schemas, the python field `source_ip` converts to `sourceIp` in JSON
    queries_with_devices = db.query(Query, Device).outerjoin(Device, Query.device_id == Device.id).order_by(Query.timestamp.desc()).limit(limit).all()
    # Format the timestamp for consistency
    results = []
    for q, d in queries_with_devices:
        q_dict = {
            "id": q.id,
            "timestamp": q.timestamp.isoformat() + "Z",
            "domain": q.domain,
            "source_ip": q.source_ip,
            "verdict": "allowed" if q.verdict == "allow" else q.verdict,
            "detection_source": q.detection_source,
            "confidence_score": q.confidence_score,
            "category": q.category,
            "risk_score": q.risk_score,
            "reasons": q.reasons,
            "action": q.action,
            "threat_category": q.threat_category,
            "ml_score": q.ml_score,
            "threat_intel_match": q.threat_intel_match,
            "threat_intel_sources": q.threat_intel_sources,
            "rule_match": q.rule_match,
            "rule_reason": q.rule_reason,
            "final_reason": q.final_reason,
            "dns_response": q.dns_response,
            "device_id": q.device_id,
            "device_display_name": d.display_name if d else None,
            "device_hostname": getattr(d, 'hostname', None) if d else None
        }
        results.append(q_dict)
    return results

@router.post("/{query_id}/false-positive")
def mark_false_positive(query_id: str, db: Session = Depends(get_db)):
    q = db.query(Query).filter(Query.id == query_id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Query not found")
        
    if q.verdict != "blocked":
        raise HTTPException(status_code=400, detail="Only blocked queries can be marked as false positive")
        
    existing = db.query(ListEntryModel).filter(ListEntryModel.domain == q.domain, ListEntryModel.list_type == "allowlist").first()
    if existing:
        return {"message": "Domain is already in allowlist", "domain": q.domain}
        
    # Add to allowlist
    entry = ListEntryModel(
        domain=q.domain,
        list_type="allowlist",
        added_by="admin",
        reason=f"False positive reported from query {query_id}"
    )
    db.add(entry)
    db.commit()
    
    # Also update the DNS cache so it takes immediate effect
    from app.services.cache import verdict_cache
    verdict_cache.set(q.domain, {
        "verdict": "allowed",
        "detection_source": "manual_rule",
        "confidence_score": 100.0,
        "risk_score": 0.0,
        "reasons": ["Matched administrative allowlist", f"Admin Note: False positive reported from query {query_id}"]
    })
    
    return {"message": "Domain added to allowlist", "domain": q.domain}
