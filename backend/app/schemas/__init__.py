from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel
from typing import Optional, List, Literal

class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True
    )

class DNSQuery(CamelModel):
    id: str
    timestamp: str
    domain: str
    source_ip: str
    verdict: Literal["blocked", "allowed", "flagged"]
    detection_source: Literal["threat_intel", "ai_model", "manual_rule", "behavioral_model", "dga_model", "timeout", "error", "none"]
    confidence_score: float
    category: Optional[Literal["phishing", "malware", "dga", "spam", "typosquat", "tunneling", "policy"]] = None
    risk_score: Optional[float] = None
    reasons: Optional[List[str]] = []
    
    # Structured Security Evidence
    action: Optional[str] = None
    threat_category: Optional[str] = None
    ml_score: Optional[float] = None
    threat_intel_match: Optional[int] = None
    threat_intel_sources: Optional[List[str]] = None
    rule_match: Optional[str] = None
    rule_reason: Optional[str] = None
    final_reason: Optional[str] = None
    dns_response: Optional[str] = None
    
    # Device context
    device_id: Optional[str] = None
    device_display_name: Optional[str] = None
    device_hostname: Optional[str] = None

class DomainFeatures(CamelModel):
    entropy: float
    suspicious_keywords_found: List[str]
    domain_length_score: float
    tld_risk_level: Literal["low", "medium", "high"]
    typosquat_similarity: float
    consonant_vowel_ratio: float = 0.0
    longest_consonant_sequence: int = 0
    alphanumeric_ratio: float = 0.0
    domain_age_days: Optional[int] = None

class DomainCheckResult(CamelModel):
    domain: str
    verdict: Literal["blocked", "allowed", "flagged"]
    confidence_score: float
    detection_source: Literal["threat_intel", "ai_model", "manual_rule", "behavioral_model", "dga_model", "timeout", "error", "none"]
    category: Optional[Literal["phishing", "malware", "dga", "spam", "typosquat", "tunneling", "policy"]] = None
    ai_only_detection: bool
    features: DomainFeatures
    risk_score: float = 0.0
    reasons: List[str] = []
    
    # Structured Security Evidence (from Phase 5 spec)
    action: Optional[str] = None
    threat_category: Optional[str] = None
    ml_score: Optional[float] = None
    threat_intel_match: Optional[int] = None
    threat_intel_sources: Optional[List[str]] = None
    rule_match: Optional[str] = None
    rule_reason: Optional[str] = None
    final_reason: Optional[str] = None

class TimeSeriesPoint(CamelModel):
    timestamp: str
    count: int

class BreakdownPoint(CamelModel):
    source: Optional[str] = None
    category: Optional[str] = None
    count: int

class TopDomainPoint(CamelModel):
    domain: str
    count: int

class AnalyticsSummary(CamelModel):
    blocks_over_time: List[TimeSeriesPoint]
    detection_source_breakdown: List[BreakdownPoint]
    top_blocked_domains: List[TopDomainPoint]
    threat_category_breakdown: List[BreakdownPoint]
    false_positive_rate: float
    avg_detection_latency_ms: float
    model_precision: float
    model_recall: float
    total_queries: int = 0
    allowed_queries: int = 0
    blocked_queries: int = 0
    risk_distribution: List[BreakdownPoint] = []
    active_incidents: int = 0
    resolved_incidents: int = 0
    incidents_by_severity: List[BreakdownPoint] = []
    total_devices: int = 0

class ListEntry(CamelModel):
    id: str
    domain: str
    list_type: Literal["blocklist", "allowlist"]
    added_by: Optional[Literal["system", "admin"]] = None
    reason: Optional[str] = None
    date_added: str

class FeedStatus(CamelModel):
    name: str
    status: str
    last_sync: Optional[str] = None
    indicator_count: int = 0
    error_message: Optional[str] = None

class Settings(CamelModel):
    ml_threshold: float
    feeds: List[FeedStatus]
    notify_email: bool
    notify_slack: bool
    blocked_tlds: List[str] = []
    blocked_patterns: List[str] = []
    auto_block_threshold: float = 80.0
    auto_flag_threshold: float = 60.0
    dga_detection_enabled: bool = True
    tunneling_detection_enabled: bool = True
    
class SettingsUpdate(CamelModel):
    ml_threshold: Optional[float] = Field(None, ge=0.0, le=100.0)
    notify_email: Optional[bool] = None
    notify_slack: Optional[bool] = None
    blocked_tlds: Optional[List[str]] = None
    blocked_patterns: Optional[List[str]] = None
    auto_block_threshold: Optional[float] = Field(None, ge=0.0, le=100.0)
    auto_flag_threshold: Optional[float] = Field(None, ge=0.0, le=100.0)
    dga_detection_enabled: Optional[bool] = None
    tunneling_detection_enabled: Optional[bool] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class LoginRequest(BaseModel):
    email: str
    password: str

class GoogleLoginRequest(BaseModel):
    token: str

class DomainLookupRequest(BaseModel):
    domain: str

class ListEntryCreate(CamelModel):
    domain: str
    list_type: Literal["blocklist", "allowlist"]
    reason: Optional[str] = None
