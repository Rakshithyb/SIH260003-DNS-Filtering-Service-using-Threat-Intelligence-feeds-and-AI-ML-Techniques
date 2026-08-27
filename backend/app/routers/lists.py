from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Literal
from app.db import get_db
from app.models.list_entry import ListEntry as ListEntryModel
from app.schemas import ListEntry, ListEntryCreate
from app.security import get_current_user
from app.services.cache import verdict_cache

router = APIRouter(prefix="/lists", tags=["lists"], dependencies=[Depends(get_current_user)])

@router.get("/{list_type}", response_model=List[ListEntry])
def get_list(list_type: str, db: Session = Depends(get_db)):
    if list_type not in ["blocklist", "allowlist"]:
        raise HTTPException(status_code=400, detail="Invalid list type")
    
    entries = db.query(ListEntryModel).filter(ListEntryModel.list_type == list_type).order_by(ListEntryModel.date_added.desc()).all()
    results = []
    for e in entries:
        results.append({
            "id": e.id,
            "domain": e.domain,
            "list_type": e.list_type,
            "added_by": e.added_by,
            "reason": e.reason,
            "date_added": e.date_added.isoformat()
        })
    return results

@router.post("", response_model=ListEntry)
def add_to_list(entry: ListEntryCreate, db: Session = Depends(get_db), current_user: str = Depends(get_current_user)):
    existing = db.query(ListEntryModel).filter(ListEntryModel.domain == entry.domain, ListEntryModel.list_type == entry.list_type).first()
    if existing:
        raise HTTPException(status_code=409, detail="Domain already in this list")
        
    db_entry = ListEntryModel(
        domain=entry.domain,
        list_type=entry.list_type,
        added_by="admin",
        reason=entry.reason
    )
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    
    # Invalidate cache
    verdict_cache.delete(db_entry.domain)
    
    return {
        "id": db_entry.id,
        "domain": db_entry.domain,
        "list_type": db_entry.list_type,
        "added_by": db_entry.added_by,
        "reason": db_entry.reason,
        "date_added": db_entry.date_added.isoformat()
    }

@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_from_list(entry_id: str, db: Session = Depends(get_db)):
    db_entry = db.query(ListEntryModel).filter(ListEntryModel.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="Entry not found")
        
    db.delete(db_entry)
    db.commit()
    
    # Invalidate cache
    verdict_cache.delete(db_entry.domain)
    
    return None
