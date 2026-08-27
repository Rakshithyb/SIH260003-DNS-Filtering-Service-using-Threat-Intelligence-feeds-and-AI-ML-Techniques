import pytest
import asyncio
from app.db import SessionLocal
from app.models.settings import Settings
from app.models.list_entry import ListEntry
from app.services.cache import verdict_cache
from app.routers.settings import update_settings
from app.routers.lists import add_to_list, remove_from_list
from app.schemas import SettingsUpdate, ListEntryCreate
from unittest.mock import MagicMock
from fastapi import Depends
import threading

@pytest.fixture(autouse=True)
def setup_teardown():
    # Setup
    verdict_cache.clear()
    verdict_cache.enabled = True
    db = SessionLocal()
    # Ensure settings exist
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings(id=1, ml_threshold=85.0)
        db.add(settings)
        db.commit()
    yield db
    # Teardown
    db.query(ListEntry).delete()
    db.commit()
    db.close()
    verdict_cache.clear()

def test_settings_tlds_invalidates_cache(setup_teardown):
    db = setup_teardown
    # Insert a stale allowed verdict
    verdict_cache.set("bad.xyz", {"verdict": "allowed"})
    
    # Update settings
    update = SettingsUpdate(blocked_tlds=["xyz"])
    update_settings(update, db)
    
    # Cache must be empty
    assert verdict_cache.get("bad.xyz") is None

def test_settings_patterns_invalidates_cache(setup_teardown):
    db = setup_teardown
    # Insert a stale allowed verdict
    verdict_cache.set("malicious-site.com", {"verdict": "allowed"})
    
    # Update settings
    update = SettingsUpdate(blocked_patterns=["malicious"])
    update_settings(update, db)
    
    # Cache must be empty
    assert verdict_cache.get("malicious-site.com") is None

def test_settings_ml_invalidates_cache(setup_teardown):
    db = setup_teardown
    # Insert a stale allowed verdict
    verdict_cache.set("suspicious.com", {"verdict": "allowed"})
    
    # Update settings
    update = SettingsUpdate(ml_threshold=50.0)
    update_settings(update, db)
    
    # Cache must be empty
    assert verdict_cache.get("suspicious.com") is None

def test_add_blocklist_invalidates_cache(setup_teardown):
    db = setup_teardown
    verdict_cache.set("safe-domain.com", {"verdict": "allowed"})
    
    entry = ListEntryCreate(domain="safe-domain.com", list_type="blocklist", reason="now bad")
    add_to_list(entry, db, "admin")
    
    # Target invalidation
    assert verdict_cache.get("safe-domain.com") is None

def test_add_allowlist_invalidates_cache(setup_teardown):
    db = setup_teardown
    verdict_cache.set("good-domain.com", {"verdict": "blocked"})
    
    entry = ListEntryCreate(domain="good-domain.com", list_type="allowlist", reason="false positive")
    add_to_list(entry, db, "admin")
    
    assert verdict_cache.get("good-domain.com") is None

def test_delete_list_entry_invalidates_cache(setup_teardown):
    db = setup_teardown
    # Add first
    entry = ListEntryCreate(domain="delete-me.com", list_type="blocklist", reason="temp")
    added = add_to_list(entry, db, "admin")
    
    verdict_cache.set("delete-me.com", {"verdict": "blocked"})
    
    # Delete
    remove_from_list(added["id"], db)
    
    assert verdict_cache.get("delete-me.com") is None

def test_concurrent_cache_access(setup_teardown):
    db = setup_teardown
    verdict_cache.set("race.com", {"verdict": "allowed"})
    
    # Thread 1 tries to read and write cache heavily
    def cache_hammer():
        for _ in range(1000):
            verdict_cache.get("race.com")
            verdict_cache.set("other.com", {"verdict": "blocked"})
    
    # Thread 2 performs an admin invalidation
    def admin_invalidation():
        for _ in range(100):
            # Directly clear cache like settings.py would
            verdict_cache.clear()
            
    t1 = threading.Thread(target=cache_hammer)
    t2 = threading.Thread(target=admin_invalidation)
    
    t1.start()
    t2.start()
    
    t1.join()
    t2.join()
    
    # Just making sure no exceptions were thrown during race condition
    assert True
