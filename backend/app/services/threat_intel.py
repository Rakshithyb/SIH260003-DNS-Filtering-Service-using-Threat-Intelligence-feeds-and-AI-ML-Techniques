import requests
from sqlalchemy.orm import Session
from app.models.threat_feed import ThreatFeedEntry, FeedStatus
import logging
import csv
from io import StringIO
from app.config import settings
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

def update_feed_status(db: Session, name: str, status: str, count: int = 0, error: str = None):
    try:
        feed = db.query(FeedStatus).filter(FeedStatus.name == name).first()
        if not feed:
            feed = FeedStatus(name=name)
            db.add(feed)
        feed.status = status
        feed.last_sync = datetime.now(timezone.utc)
        if status == "ACTIVE":
            feed.indicator_count = count
        feed.error_message = error
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update feed status for {name}: {e}")

def sync_urlhaus(db: Session):
    feed_name = "URLhaus"
    update_feed_status(db, feed_name, "SYNCING")
    try:
        url = "https://urlhaus.abuse.ch/downloads/csv/"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        # URLhaus CSV sometimes contains NUL bytes, which breaks csv.reader
        content = response.text.replace('\x00', '')
        # Lines starting with # are comments
        csv_data = [line for line in content.splitlines() if not line.startswith('#')]
        
        reader = csv.reader(csv_data)
        domains_to_add = set()
        for row in reader:
            if len(row) > 2:
                # row[2] is the URL
                url_str = row[2]
                if url_str.lower() == "url":
                    continue
                try:
                    # extract domain
                    domain = url_str.split("//")[-1].split("/")[0].split(":")[0]
                    domain = domain.lower().strip()
                    if domain:
                        domains_to_add.add(domain)
                except Exception:
                    pass
                    
        add_to_db(db, domains_to_add, feed_name, "malware")
        update_feed_status(db, feed_name, "ACTIVE", len(domains_to_add))
        logger.info(f"{feed_name} sync complete. Extracted {len(domains_to_add)} domains.")
    except Exception as e:
        logger.error(f"Failed to sync {feed_name}: {e}")
        update_feed_status(db, feed_name, "ERROR", 0, str(e))

def sync_openphish(db: Session):
    feed_name = "OpenPhish"
    update_feed_status(db, feed_name, "SYNCING")
    try:
        url = "https://openphish.com/feed.txt"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        domains_to_add = set()
        for line in response.text.splitlines():
            line = line.strip()
            if line:
                try:
                    domain = line.split("//")[-1].split("/")[0].split(":")[0]
                    domain = domain.lower().strip()
                    if domain:
                        domains_to_add.add(domain)
                except Exception:
                    pass
                    
        add_to_db(db, domains_to_add, feed_name, "phishing")
        update_feed_status(db, feed_name, "ACTIVE", len(domains_to_add))
        logger.info(f"{feed_name} sync complete. Extracted {len(domains_to_add)} domains.")
    except Exception as e:
        logger.error(f"Failed to sync {feed_name}: {e}")
        update_feed_status(db, feed_name, "ERROR", 0, str(e))

def sync_phishtank(db: Session):
    feed_name = "PhishTank"
    update_feed_status(db, feed_name, "SYNCING")
    try:
        # We will attempt without API key first
        url = "http://data.phishtank.com/data/online-valid.csv"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        
        reader = csv.DictReader(StringIO(response.text.replace('\x00', '')))
        domains_to_add = set()
        for row in reader:
            url_str = row.get("url", "")
            if url_str:
                try:
                    domain = url_str.split("//")[-1].split("/")[0].split(":")[0]
                    domain = domain.lower().strip()
                    if domain:
                        domains_to_add.add(domain)
                except Exception:
                    pass
        add_to_db(db, domains_to_add, feed_name, "phishing")
        update_feed_status(db, feed_name, "ACTIVE", len(domains_to_add))
        logger.info(f"{feed_name} sync complete. Extracted {len(domains_to_add)} domains.")
    except Exception as e:
        logger.error(f"Failed to sync {feed_name}: {e}")
        update_feed_status(db, feed_name, "DOWN", 0, "Connection/Rate Limit Error")

def add_to_db(db: Session, domains: set, source: str, category: str):
    # This is a naive upsert.
    existing = db.query(ThreatFeedEntry.domain).filter(ThreatFeedEntry.source == source).all()
    existing_set = {e[0] for e in existing}
    
    new_domains = domains - existing_set
    
    objects = []
    for d in new_domains:
        objects.append(ThreatFeedEntry(domain=d, source=source, category=category))
            
    if objects:
        for i in range(0, len(objects), 1000):
            db.bulk_save_objects(objects[i:i+1000])
        db.commit()

def sync_all_feeds(db: Session):
    """Refreshes all threat feeds independently (one failing doesn't break others)"""
    sync_urlhaus(db)
    sync_openphish(db)
    sync_phishtank(db)
