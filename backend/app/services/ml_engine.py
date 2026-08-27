import math
import re
import os
import joblib
from difflib import SequenceMatcher
from typing import List, Tuple, Dict, Any

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "ml", "model.joblib")
TOP_GLOBAL_DOMAINS = ["google.com", "youtube.com", "facebook.com", "twitter.com", "instagram.com", "baidu.com", "wikipedia.org", "yahoo.com", "yandex.ru", "whatsapp.com", "amazon.com", "netflix.com", "tiktok.com", "reddit.com", "linkedin.com"]
SUSPICIOUS_KEYWORDS = ["login", "verify", "update", "secure", "account", "banking", "support", "billing", "auth", "confirm", "free", "admin", "service", "payment", "recover"]
HIGH_RISK_TLDS = ["tk", "ml", "ga", "cf", "gq", "pw", "top", "xyz", "club", "online", "site", "live"]
MEDIUM_RISK_TLDS = ["info", "biz", "pro", "cc", "ws", "me", "su", "ru", "cn"]

# Note: In a real app we'd do a WHOIS lookup, but WHOIS is slow. We mock it for the simulator unless integrated with an API.
# For extraction, we assume age is None if we can't get it fast.

def calculate_entropy(s: str) -> float:
    p, lns = {}, float(len(s))
    for c in s: p[c] = p.get(c, 0) + 1
    return -sum(count/lns * math.log2(count/lns) for count in p.values())

def extract_features(domain: str) -> Dict[str, Any]:
    domain = domain.lower().strip()
    
    # Strip port if present
    if ":" in domain:
        domain = domain.split(":")[0]
        
    parts = domain.split(".")
    tld = parts[-1] if len(parts) > 1 else ""
    main_domain = parts[-2] if len(parts) > 1 else domain
    
    length = len(domain)
    entropy = calculate_entropy(domain)
    digit_ratio = sum(c.isdigit() for c in domain) / max(1, length)
    hyphen_count = domain.count("-")
    subdomain_count = max(0, len(parts) - 2)
    
    keywords_found = [kw for kw in SUSPICIOUS_KEYWORDS if kw in domain]
    
    if tld in HIGH_RISK_TLDS:
        tld_risk_level = "high"
        tld_risk_score = 2
    elif tld in MEDIUM_RISK_TLDS:
        tld_risk_level = "medium"
        tld_risk_score = 1
    else:
        tld_risk_level = "low"
        tld_risk_score = 0
        
    # Typosquat similarity to top domains
    max_sim = 0.0
    for td in TOP_GLOBAL_DOMAINS:
        if domain == td: continue # exact match is not typosquat
        sim = SequenceMatcher(None, domain, td).ratio()
        if sim > max_sim:
            max_sim = sim
            
    # DGA Specific Features
    vowels = set('aeiou')
    consonants = set('bcdfghjklmnpqrstvwxyz')
    v_count = sum(1 for c in main_domain if c in vowels)
    c_count = sum(1 for c in main_domain if c in consonants)
    consonant_vowel_ratio = c_count / max(1, v_count)
    
    # Longest consonant sequence
    longest_c_seq = 0
    current_c_seq = 0
    for c in main_domain:
        if c in consonants:
            current_c_seq += 1
            longest_c_seq = max(longest_c_seq, current_c_seq)
        else:
            current_c_seq = 0
            
    # Alphanumeric distribution (variance from typical words)
    letters = sum(1 for c in main_domain if c.isalpha())
    digits = sum(1 for c in main_domain if c.isdigit())
    alphanumeric_ratio = letters / max(1, digits)
    
    # Mocking age for demonstration since real WHOIS is blocking.
    # We will pass None in most real-time lookups.
    
    return {
        "entropy": entropy,
        "suspicious_keywords_found": keywords_found,
        "domain_length_score": length,
        "tld_risk_level": tld_risk_level,
        "typosquat_similarity": max_sim,
        "consonant_vowel_ratio": consonant_vowel_ratio,
        "longest_consonant_sequence": longest_c_seq,
        "alphanumeric_ratio": alphanumeric_ratio,
        "domain_age_days": None, # Kept null for fast extraction
        
        # Raw features for the ML model (must match training order)
        "ml_features": [
            length,
            entropy,
            digit_ratio,
            hyphen_count,
            subdomain_count,
            len(keywords_found),
            tld_risk_score,
            max_sim
        ]
    }

_model = None

def load_model():
    global _model
    if _model is None:
        try:
            if os.path.exists(MODEL_PATH):
                _model = joblib.load(MODEL_PATH)
            else:
                print(f"Warning: Model not found at {MODEL_PATH}. ML predictions will fallback to rules.")
        except Exception as e:
            print(f"Failed to load ML model: {e}")

def predict_domain(domain: str) -> Tuple[float, Dict[str, Any]]:
    """Returns (malicious_probability, features_dict)"""
    features = extract_features(domain)
    
    global _model
    if _model is None:
        load_model()
        
    if _model is not None:
        # scikit-learn expects 2D array
        prob = _model.predict_proba([features["ml_features"]])[0][1] # Probability of class 1 (malicious)
        return float(prob), features
    
    # Fallback heuristic if model isn't trained yet
    heuristic_score = 0.0
    if len(features["suspicious_keywords_found"]) > 0: heuristic_score += 0.3
    if features["tld_risk_level"] == "high": heuristic_score += 0.4
    if features["typosquat_similarity"] > 0.8: heuristic_score += 0.3
    if features["entropy"] > 4.0: heuristic_score += 0.2
    
    return min(1.0, heuristic_score), features

def calculate_dga_probability(features: Dict[str, Any]) -> Tuple[float, List[str]]:
    """
    Returns (dga_probability_0_to_100, list_of_reasons)
    """
    dga_score = 0.0
    reasons = []
    
    entropy = features.get("entropy", 0.0)
    if entropy > 4.2:
        dga_score += 35.0
        reasons.append(f"High entropy ({entropy:.2f})")
        
    length = features.get("domain_length_score", 0)
    if length > 20:
        dga_score += 15.0
        reasons.append(f"Unusually long domain ({length} chars)")
        
    longest_c_seq = features.get("longest_consonant_sequence", 0)
    if longest_c_seq > 5:
        dga_score += 30.0
        reasons.append(f"Long consonant sequence ({longest_c_seq} chars)")
        
    cv_ratio = features.get("consonant_vowel_ratio", 0.0)
    if cv_ratio > 3.0:
        dga_score += 20.0
        reasons.append(f"Abnormal consonant-to-vowel ratio ({cv_ratio:.1f})")
        
    # Cap at 100
    prob = min(100.0, dga_score)
    return prob, reasons
