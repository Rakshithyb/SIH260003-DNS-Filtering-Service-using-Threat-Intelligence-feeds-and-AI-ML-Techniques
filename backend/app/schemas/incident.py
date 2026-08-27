from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from typing import List, Optional, Literal

class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )

class IncidentSchema(CamelModel):
    id: str
    severity: Literal["high", "medium", "low"]
    status: Literal["active", "resolved"]
    source_ip: str
    base_domain: str
    start_time: str
    last_seen: str
    query_count: int
    detection_signals: List[str]
    
    # Structured Security Evidence
    query_id: Optional[str] = None
    device_id: Optional[str] = None
    domain: Optional[str] = None
    action: Optional[str] = None
    threat_category: Optional[str] = None
    threat_score: Optional[float] = None
    ml_score: Optional[float] = None
    threat_intel_match: Optional[int] = None
    threat_intel_sources: Optional[List[str]] = None
    rule_match: Optional[str] = None
    rule_reason: Optional[str] = None
    final_reason: Optional[str] = None
    dns_response: Optional[str] = None

class IncidentUpdate(CamelModel):
    status: Literal["active", "resolved"]
