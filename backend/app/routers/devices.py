from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.db import get_db
from app.models.device import Device
from app.models.incident import Incident
from app.schemas.incident import IncidentSchema
from app.security import get_current_user
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from datetime import datetime

router = APIRouter(prefix="/devices", tags=["devices"])

class DeviceSchema(BaseModel):
    id: str
    macAddress: str | None = None
    currentIp: str
    hostname: str | None = None
    displayName: str | None = None
    deviceType: str | None = None
    operatingSystem: str | None = None
    identitySource: str | None = None
    identityConfidence: float | None = None
    firstSeen: datetime
    lastSeen: datetime
    queryCount: int
    blockedQueries: int
    status: str
    recentSecurityEvents: List[IncidentSchema] | None = None

    model_config = ConfigDict(from_attributes=True, alias_generator=to_camel, populate_by_name=True)

class DeviceUpdate(BaseModel):
    displayName: str

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

def map_device(d: Device):
    return {
        "id": d.id,
        "macAddress": d.mac_address,
        "currentIp": d.current_ip,
        "hostname": d.hostname,
        "displayName": d.display_name,
        "deviceType": d.device_type,
        "operatingSystem": d.operating_system,
        "identitySource": d.identity_source,
        "identityConfidence": d.identity_confidence,
        "firstSeen": d.first_seen,
        "lastSeen": d.last_seen,
        "queryCount": d.query_count,
        "blockedQueries": d.blocked_queries,
        "status": d.status
    }

@router.get("/", response_model=List[DeviceSchema])
def get_devices(db: Session = Depends(get_db), current_user=Depends(get_current_user), limit: int = Query(500, le=1000)):
    devices = db.query(Device).order_by(Device.last_seen.desc()).limit(limit).all()
    return [map_device(d) for d in devices]

@router.get("/{device_id}", response_model=DeviceSchema)
def get_device(device_id: str, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
        
    res = map_device(device)
    
    # Fetch recent security events
    recent_incidents = db.query(Incident).filter(Incident.device_id == device_id).order_by(Incident.last_seen.desc()).limit(5).all()
    # Format dates
    for inc in recent_incidents:
        inc.start_time = inc.start_time.isoformat() if isinstance(inc.start_time, datetime) else inc.start_time
        inc.last_seen = inc.last_seen.isoformat() if isinstance(inc.last_seen, datetime) else inc.last_seen
        
    res["recentSecurityEvents"] = recent_incidents
    return res

@router.patch("/{device_id}", response_model=DeviceSchema)
def update_device(device_id: str, payload: DeviceUpdate, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    device.display_name = payload.displayName
    device.identity_source = "manual"
    db.commit()
    db.refresh(device)
    
    return map_device(device)
