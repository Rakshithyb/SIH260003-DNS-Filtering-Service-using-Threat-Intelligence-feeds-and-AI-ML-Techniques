from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.schemas import DomainCheckResult, DomainLookupRequest
from app.services.rule_engine import evaluate_domain
from app.security import get_current_user

router = APIRouter(prefix="/lookup", tags=["lookup"], dependencies=[Depends(get_current_user)])

@router.post("", response_model=DomainCheckResult)
def lookup_domain(request: DomainLookupRequest, db: Session = Depends(get_db)):
    result = evaluate_domain(db, request.domain)
    return result
