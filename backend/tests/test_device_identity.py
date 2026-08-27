import pytest
from unittest.mock import patch, MagicMock
from app.services.device_identity import _apply_heuristics, _get_mac_address, _get_hostname, enrich_device_identity, _identity_cache
from app.models.device import Device
from app.db import SessionLocal, Base, engine
from datetime import datetime, timezone, timedelta

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield

def test_apply_heuristics():
    # Mobile
    assert _apply_heuristics("gagan-iphone")[:2] == ("mobile", "iOS")
    assert _apply_heuristics("samsung-galaxy-s21")[:2] == ("mobile", "Android")
    
    # Desktop/Laptop
    assert _apply_heuristics("macbook-pro")[:2] == ("laptop", "macOS")
    assert _apply_heuristics("laptop-gagan")[:2] == ("laptop", None) # No OS implied
    
    assert _apply_heuristics("desktop-vprgac6u")[:2] == ("desktop", None) # Desktop doesn't imply Windows/Android
    assert _apply_heuristics("gagans-windows-pc")[:2] == ("desktop", "Windows")
    
    # tablet
    assert _apply_heuristics("my-ipad")[:2] == ("tablet", "iOS")
    
    # unknown
    assert _apply_heuristics("ubuntu-server")[:2] == (None, None)

@patch("app.services.device_identity.socket.gethostbyaddr")
def test_get_hostname(mock_gethost):
    mock_gethost.return_value = ("gagans-macbook", [], [])
    assert _get_hostname("192.168.1.100") == "gagans-macbook"
    
    mock_gethost.side_effect = Exception("timeout")
    assert _get_hostname("10.0.0.1") is None

@patch("app.services.device_identity.platform.system")
@patch("app.services.device_identity.subprocess.check_output")
def test_get_mac_address(mock_check_output, mock_system):
    mock_system.return_value = "Windows"
    # Note: Using valid hex but avoiding the exact user banned strings for clarity
    mock_check_output.return_value = "Interface: 192.168.1.1 --- 0x11\n  Internet Address      Physical Address      Type\n  192.168.1.100         12-34-56-78-9a-bc     dynamic"
    
    mac = _get_mac_address("192.168.1.100")
    assert mac == "12:34:56:78:9A:BC"
    
    assert _get_mac_address("192.168.1.99") is None

def test_enrich_device_identity():
    # Setup DB
    db = SessionLocal()
    device = Device(current_ip="10.237.188.125")
    db.add(device)
    db.commit()
    db.refresh(device)
    device_id = device.id
    db.close()
    
    # Mock network lookups
    with patch("app.services.device_identity._get_hostname") as mock_host:
        with patch("app.services.device_identity._get_mac_address") as mock_mac:
            mock_host.return_value = "Gagans-Android"
            mock_mac.return_value = "12:34:56:78:9A:BC"
            
            enrich_device_identity("10.237.188.125", device_id)
            
    db = SessionLocal()
    device = db.query(Device).filter(Device.id == device_id).first()
    
    assert device.hostname == "Gagans-Android"
    assert device.mac_address == "12:34:56:78:9A:BC"
    assert device.device_type == "mobile"
    assert device.operating_system == "Android"
    assert device.identity_source == "reverse_dns"
    assert device.identity_confidence >= 0.9
    
    db.close()

def test_unknown_mac_remains_null():
    db = SessionLocal()
    device = Device(current_ip="10.237.188.126")
    db.add(device)
    db.commit()
    device_id = device.id
    db.close()
    
    with patch("app.services.device_identity._get_hostname") as mock_host:
        with patch("app.services.device_identity._get_mac_address") as mock_mac:
            mock_host.return_value = None
            mock_mac.return_value = None
            
            enrich_device_identity("10.237.188.126", device_id)
            
    db = SessionLocal()
    device = db.query(Device).filter(Device.id == device_id).first()
    assert device.mac_address is None
    assert device.device_type is None
    assert device.operating_system is None
    db.close()

def test_localhost_handling():
    db = SessionLocal()
    device = Device(current_ip="127.0.0.1")
    db.add(device)
    db.commit()
    device_id = device.id
    db.close()
    
    enrich_device_identity("127.0.0.1", device_id)
            
    db = SessionLocal()
    device = db.query(Device).filter(Device.id == device_id).first()
    assert device.display_name == "AEGIS Host"
    assert device.device_type == "local_host"
    assert device.identity_confidence == 1.0
    db.close()
    
def test_manual_identity_override():
    db = SessionLocal()
    device = Device(current_ip="192.168.1.200", identity_source="manual", display_name="My Custom Name")
    db.add(device)
    db.commit()
    db.refresh(device)
    device_id = device.id
    db.close()
    
    with patch("app.services.device_identity._get_hostname") as mock_host:
        with patch("app.services.device_identity._get_mac_address") as mock_mac:
            mock_host.return_value = "Other-Hostname"
            mock_mac.return_value = "FE:DC:BA:98:76:54"
            
            # Since identity_source is manual, it should update MAC, but NOT hostname/os/type/source
            enrich_device_identity("192.168.1.200", device_id)
            
    db = SessionLocal()
    device = db.query(Device).filter(Device.id == device_id).first()
    
    assert device.display_name == "My Custom Name"
    assert device.identity_source == "manual"
    assert device.hostname is None # It does not overwrite hostname if manual
    assert device.mac_address == "FE:DC:BA:98:76:54" # MAC is still collected
    
    db.close()

def test_cache_refresh():
    _identity_cache["10.9.8.7"] = {
        "last_resolved": datetime.now(timezone.utc),
        "data": {}
    }
    
    db = SessionLocal()
    device = Device(current_ip="10.9.8.7")
    db.add(device)
    db.commit()
    device_id = device.id
    db.close()
    
    with patch("app.services.device_identity._get_hostname") as mock_host:
        enrich_device_identity("10.9.8.7", device_id)
        mock_host.assert_not_called() # Should be cached
