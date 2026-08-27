import random
import time
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app.models.threat_feed import ThreatFeedEntry
from app.models.query import Query
from app.services.rule_engine import evaluate_domain

# Legitimate domains for simulation
LEGITIMATE_DOMAINS = [
    "google.com", "github.com", "microsoft.com", "aws.amazon.com", 
    "apple.com", "netflix.com", "wikipedia.org", "stackoverflow.com",
    "nytimes.com", "reddit.com", "linkedin.com", "zoom.us", "slack.com"
]

# Lexically suspicious domains NOT in any feed (to trigger AI-only detection)
# High entropy, lots of subdomains, typosquats, suspicious keywords
AI_TEST_DOMAINS = [
    "login-secure-update-verify-account.tk",
    "www-amazon-support-billing.xyz",
    "g00gle-security-alert-7f8a9b.com",
    "netflix-free-subscription-offer.ml",
    "paypal-resolution-center-auth.ga",
    "xnd--microsoft-update-9b38a.com"
]

def simulate_query():
    db = SessionLocal()
    try:
        # Decide what kind of domain to query
        choice = random.random()
        
        domain_to_query = ""
        source_ip = f"192.168.1.{random.randint(2, 254)}"
        
        if choice < 0.70:
            # 70% legitimate traffic
            domain_to_query = random.choice(LEGITIMATE_DOMAINS)
        elif choice < 0.90:
            # 20% known threats from the DB
            threat = db.query(ThreatFeedEntry).order_by(db.func.random()).first()
            if threat:
                domain_to_query = threat.domain
            else:
                domain_to_query = "bad-malware-domain.com"
        else:
            # 10% unknown AI test domains
            domain_to_query = random.choice(AI_TEST_DOMAINS)
            
        # Run through actual rule engine pipeline
        result = evaluate_domain(db, domain_to_query)
        
        # Insert genuine verdict into queries table
        query_record = Query(
            domain=result.domain,
            source_ip=source_ip,
            verdict=result.verdict,
            detection_source=result.detection_source,
            confidence_score=result.confidence_score,
            category="phishing" if "phish" in domain_to_query or "login" in domain_to_query else ("malware" if "mal" in domain_to_query else None)
        )
        
        db.add(query_record)
        db.commit()
        
    except Exception as e:
        print(f"Simulator error: {e}")
    finally:
        db.close()
