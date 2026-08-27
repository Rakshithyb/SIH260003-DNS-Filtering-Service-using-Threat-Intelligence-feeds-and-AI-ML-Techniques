import pytest
from unittest.mock import patch, MagicMock
from app.db import SessionLocal, engine, Base
from app.models.threat_feed import ThreatFeedEntry, FeedStatus
from app.services.threat_intel import sync_urlhaus, sync_openphish, update_feed_status, add_to_db

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture
def clean_threat_db():
    db = SessionLocal()
    db.query(ThreatFeedEntry).delete()
    db.query(FeedStatus).delete()
    db.commit()
    yield db
    db.close()

@patch("app.services.threat_intel.requests.get")
def test_sync_urlhaus_success(mock_get, clean_threat_db):
    csv_content = """# comment
id,dateadded,url,url_status,last_online,threat,tags,urlhaus_link,reporter
1,2023-10-01,http://malware.test/evil.exe,online,2023-10-01,malware,exe,link,user
2,2023-10-02,https://bad-domain.example:8080/path,online,2023-10-02,malware,elf,link,user
"""
    mock_resp = MagicMock()
    mock_resp.text = csv_content
    mock_resp.raise_for_status.return_value = None
    mock_get.return_value = mock_resp

    sync_urlhaus(clean_threat_db)
    
    count = clean_threat_db.query(ThreatFeedEntry).filter(ThreatFeedEntry.source == "URLhaus").count()
    assert count == 2
    
    feed = clean_threat_db.query(FeedStatus).filter(FeedStatus.name == "URLhaus").first()
    assert feed is not None
    assert feed.status == "ACTIVE"
    assert feed.indicator_count == 2
    
@patch("app.services.threat_intel.requests.get")
def test_sync_urlhaus_nul_bytes(mock_get, clean_threat_db):
    csv_content = b"""# comment\x00
id,dateadded,url,url_status,last_online,threat,tags,urlhaus_link,reporter
1,2023-10-01,http://nul-malware.test/evil.exe,online,2023-10-01,malware,exe,link,user\x00
"""
    mock_resp = MagicMock()
    mock_resp.text = csv_content.decode('utf-8', errors='ignore')
    mock_resp.raise_for_status.return_value = None
    mock_get.return_value = mock_resp

    sync_urlhaus(clean_threat_db)
    
    count = clean_threat_db.query(ThreatFeedEntry).filter(ThreatFeedEntry.source == "URLhaus").count()
    assert count == 1
    
@patch("app.services.threat_intel.requests.get")
def test_sync_urlhaus_failure(mock_get, clean_threat_db):
    mock_get.side_effect = Exception("500 Server Error")

    sync_urlhaus(clean_threat_db)
    
    feed = clean_threat_db.query(FeedStatus).filter(FeedStatus.name == "URLhaus").first()
    assert feed is not None
    assert feed.status == "ERROR"
    assert "500 Server Error" in feed.error_message
    
def test_duplicate_deduplication(clean_threat_db):
    domains = {"dedup.test", "dedup2.test"}
    add_to_db(clean_threat_db, domains, "TestFeed", "malware")
    
    count = clean_threat_db.query(ThreatFeedEntry).filter(ThreatFeedEntry.source == "TestFeed").count()
    assert count == 2
    
    # Try adding again with one new
    domains2 = {"dedup2.test", "dedup3.test"}
    add_to_db(clean_threat_db, domains2, "TestFeed", "malware")
    
    count2 = clean_threat_db.query(ThreatFeedEntry).filter(ThreatFeedEntry.source == "TestFeed").count()
    assert count2 == 3
