from sqlalchemy.orm import Session
from app.models.list_entry import ListEntry
from app.models.threat_feed import ThreatFeedEntry
from app.models.settings import Settings
from app.services.ml_engine import predict_domain, calculate_dga_probability
from app.schemas import DomainCheckResult, DomainFeatures
from typing import List

def evaluate_domain(
    db: Session, 
    domain: str, 
    tunneling_score: float = 0.0, 
    anomaly_score: float = 0.0, 
    behavior_reasons: List[str] = None
) -> DomainCheckResult:
    if behavior_reasons is None:
        behavior_reasons = []
    
    domain = domain.lower().strip()
    
    # 1. Check manual lists (Highest Priority)
    list_entry = db.query(ListEntry).filter(ListEntry.domain == domain).first()
    if list_entry:
        verdict = "blocked" if list_entry.list_type == "blocklist" else "allowed"
        # We still extract features for the UI display, but they didn't drive the decision
        _, features_dict = predict_domain(domain)
        reasons = [f"Matched administrative {list_entry.list_type}"]
        if list_entry.reason:
            reasons.append(f"Admin Note: {list_entry.reason}")
        return DomainCheckResult(
            domain=domain,
            verdict=verdict,
            confidence_score=100.0,
            detection_source="manual_rule",
            category="policy" if verdict == "blocked" else None,
            ai_only_detection=False,
            features=DomainFeatures(**features_dict),
            risk_score=100.0 if verdict == "blocked" else 0.0,
            reasons=reasons,
            action=verdict,
            threat_category="policy" if verdict == "blocked" else None,
            ml_score=features_dict.get("domain_length_score", 0.0), # Example fallback
            threat_intel_match=0,
            threat_intel_sources=[],
            rule_match=list_entry.list_type,
            rule_reason=list_entry.reason,
            final_reason=f"Matched administrative {list_entry.list_type}"
        )
        
    settings = db.query(Settings).first()
    
    # 1.5 Check Admin TLD/Pattern policies
    if settings:
        domain_parts = domain.split('.')
        if len(domain_parts) > 1:
            tld = domain_parts[-1]
            if settings.blocked_tlds and tld in settings.blocked_tlds:
                _, features_dict = predict_domain(domain)
                return DomainCheckResult(
                    domain=domain,
                    verdict="blocked",
                    confidence_score=100.0,
                    detection_source="manual_rule",
                    ai_only_detection=False,
                    features=DomainFeatures(**features_dict),
                    risk_score=100.0,
                    reasons=[f"Administrative Policy", f"Blocked TLD: .{tld}"],
                    action="blocked",
                    threat_category="policy",
                    ml_score=features_dict.get("domain_length_score", 0.0),
                    threat_intel_match=0,
                    threat_intel_sources=[],
                    rule_match="blocked_tld",
                    rule_reason=f"Blocked TLD: .{tld}",
                    final_reason="Administrative Policy Block"
                )
                
        if settings.blocked_patterns:
            for pattern in settings.blocked_patterns:
                if pattern in domain:
                    _, features_dict = predict_domain(domain)
                    return DomainCheckResult(
                        domain=domain,
                        verdict="blocked",
                        confidence_score=100.0,
                        detection_source="manual_rule",
                        ai_only_detection=False,
                        features=DomainFeatures(**features_dict),
                        risk_score=100.0,
                        reasons=[f"Administrative Policy", f"Blocked Pattern: {pattern}"],
                        action="blocked",
                        threat_category="policy",
                        ml_score=features_dict.get("domain_length_score", 0.0),
                        threat_intel_match=0,
                        threat_intel_sources=[],
                        rule_match="blocked_pattern",
                        rule_reason=f"Blocked Pattern: {pattern}",
                        final_reason="Administrative Policy Block"
                    )

    # 2. Check Threat Intel Feeds
    threat_entry = db.query(ThreatFeedEntry).filter(ThreatFeedEntry.domain == domain).first()
    if threat_entry:
        _, features_dict = predict_domain(domain)
        return DomainCheckResult(
            domain=domain,
            verdict="blocked",
            confidence_score=99.0,
            detection_source="threat_intel",
            ai_only_detection=False,
            features=DomainFeatures(**features_dict),
            risk_score=99.0,
            reasons=[f"Matched threat feed: {threat_entry.source}", f"Category: {threat_entry.category}"],
            action="blocked",
            threat_category=threat_entry.category,
            ml_score=features_dict.get("domain_length_score", 0.0),
            threat_intel_match=1,
            threat_intel_sources=[threat_entry.source],
            rule_match=None,
            rule_reason=None,
            final_reason=f"Known malicious domain ({threat_entry.source})"
        )
        
    # 3. AI ML Engine (Fallback / Core Differentiator)
    # The domain is ABSENT from list_entries and threat_feed_entries.
    # Therefore, any detection here is purely AI-driven.
    
    threshold = settings.ml_threshold if settings else 85.0
    
    prob, features_dict = predict_domain(domain)
    confidence_score = prob * 100
    
    # Explainable AI Reasons
    reasons = []
    
    # Calculate DGA Probability
    dga_prob, dga_reasons = calculate_dga_probability(features_dict)
    
    if features_dict.get("suspicious_keywords_found"):
        kws = ", ".join(features_dict["suspicious_keywords_found"])
        reasons.append(f"Suspicious keywords: {kws}")
    if features_dict.get("tld_risk_level") in ["medium", "high"]:
        reasons.append(f"High risk TLD: .{domain.split('.')[-1]}")
    if features_dict.get("typosquat_similarity", 0) > 0.7:
        reasons.append(f"Typosquatting similarity ({features_dict['typosquat_similarity']:.2f})")
        
    # Toggle DGA / Tunneling if disabled in settings
    if settings and not settings.dga_detection_enabled:
        dga_prob = 0.0
        dga_reasons = []
        
    if settings and not settings.tunneling_detection_enabled:
        tunneling_score = 0.0
        anomaly_score = 0.0
        behavior_reasons = []
        
    reasons.extend(dga_reasons)
    reasons.extend(behavior_reasons)
    
    # Unified Threat Correlation
    # We take the maximum of the different detection scores to drive the primary decision
    highest_score = max(confidence_score, dga_prob, tunneling_score, anomaly_score)
    category = None
    if highest_score == tunneling_score and tunneling_score > 0:
        detection_source = "behavioral_model"
        category = "tunneling"
    elif highest_score == anomaly_score and anomaly_score > 0:
        detection_source = "behavioral_model"
        category = "tunneling"
    elif highest_score == dga_prob and dga_prob > 0:
        detection_source = "dga_model" if highest_score >= threshold else "ai_model"
        category = "dga"
    else:
        detection_source = "ai_model"
        
        # Determine category based on ML features
        if features_dict.get("suspicious_keywords_found"):
            category = "phishing"
        elif features_dict.get("typosquat_similarity", 0) > 0.7:
            category = "typosquat"
        elif features_dict.get("tld_risk_level") in ["medium", "high"]:
            category = "malware"
            
    confidence_score = highest_score
        
    auto_block = settings.auto_block_threshold if settings else 80.0
    auto_flag = settings.auto_flag_threshold if settings else 60.0
    
    if confidence_score >= auto_block:
        verdict = "blocked"
    elif confidence_score >= auto_flag:
        verdict = "flagged"
    else:
        verdict = "allowed"
    
    if verdict == "allowed" and not reasons:
        reasons.append("No suspicious indicators found.")
        
    final_reason_str = "No suspicious indicators found"
    if verdict == "blocked":
        final_reason_str = f"Blocked by {detection_source} ({confidence_score:.1f}% risk)"
    elif verdict == "flagged":
        final_reason_str = f"Flagged by {detection_source} ({confidence_score:.1f}% risk)"
        
    return DomainCheckResult(
        domain=domain,
        verdict=verdict,
        confidence_score=round(confidence_score, 2),
        detection_source=detection_source,
        category=category,
        ai_only_detection=True, # STRICT LOGIC: Reached here -> absent from feeds/lists -> true
        features=DomainFeatures(**features_dict),
        risk_score=round(confidence_score, 2),
        reasons=reasons,
        action=verdict,
        threat_category=category,
        ml_score=round(prob * 100, 2),
        threat_intel_match=0,
        threat_intel_sources=[],
        rule_match=None,
        rule_reason=None,
        final_reason=final_reason_str
    )
