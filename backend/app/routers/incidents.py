from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.models.incident import Incident
from app.schemas.incident import IncidentSchema, IncidentUpdate
from app.security import get_current_user

router = APIRouter(prefix="/incidents", tags=["incidents"])

@router.get("/", response_model=List[IncidentSchema])
def get_incidents(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    incidents = db.query(Incident).order_by(Incident.last_seen.desc()).all()
    # Manual conversion of datetime to ISO strings to match schema if needed
    for inc in incidents:
        inc.start_time = inc.start_time.isoformat()
        inc.last_seen = inc.last_seen.isoformat()
    return incidents

@router.patch("/{incident_id}", response_model=IncidentSchema)
def update_incident(incident_id: str, update: IncidentUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    incident.status = update.status
    db.commit()
    db.refresh(incident)
    
    incident.start_time = incident.start_time.isoformat()
    incident.last_seen = incident.last_seen.isoformat()
    return incident

from pydantic import BaseModel
from app.models.list_entry import ListEntry

class IncidentAction(BaseModel):
    action: str # "block_domain", "allow_domain"
    
@router.post("/{incident_id}/action")
def perform_incident_action(incident_id: str, payload: IncidentAction, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    if payload.action == "block_domain":
        # Check if already exists
        existing = db.query(ListEntry).filter(ListEntry.domain == incident.base_domain).first()
        if not existing:
            new_entry = ListEntry(
                domain=incident.base_domain,
                list_type="blocklist",
                added_by="admin",
                reason=f"Automated action from incident {incident.id}"
            )
            db.add(new_entry)
            db.commit()
    elif payload.action == "allow_domain":
        # Remove from blocklist if exists
        existing_block = db.query(ListEntry).filter(ListEntry.domain == incident.base_domain, ListEntry.list_type == "blocklist").first()
        if existing_block:
            db.delete(existing_block)
            
        existing_allow = db.query(ListEntry).filter(ListEntry.domain == incident.base_domain, ListEntry.list_type == "allowlist").first()
        if not existing_allow:
            new_entry = ListEntry(
                domain=incident.base_domain,
                list_type="allowlist",
                added_by="admin",
                reason=f"Automated action from incident {incident.id}"
            )
            db.add(new_entry)
            db.commit()
    else:
        raise HTTPException(status_code=400, detail="Invalid action")
        
    return {"status": "success", "action": payload.action}
