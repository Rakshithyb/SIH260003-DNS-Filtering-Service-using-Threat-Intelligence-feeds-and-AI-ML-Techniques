import socket
import subprocess
import re
import platform
import logging
from typing import Dict, Any, Tuple, Optional
from app.db import SessionLocal
from app.models.device import Device
from datetime import datetime, timezone, timedelta

logger = logging.getLogger(__name__)

# Cache structure: { "ip_address": {"last_resolved": datetime, "data": {...}} }
_identity_cache: Dict[str, Dict[str, Any]] = {}
REFRESH_SECONDS = 900

def _get_hostname(ip: str) -> Optional[str]:
    try:
        # Very short timeout for DNS resolution
        socket.setdefaulttimeout(1.0)
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname
    except (socket.herror, socket.gaierror, socket.timeout, Exception):
        return None
    finally:
        socket.setdefaulttimeout(None)

def _get_mac_address(ip: str) -> Optional[str]:
    # Only supports Windows arp -a for now, future proofed by checking platform
    if platform.system() != "Windows":
        return None
    
    try:
        # Run arp -a and look for the specific IP
        output = subprocess.check_output(["arp", "-a", ip], stderr=subprocess.STDOUT, timeout=2.0, text=True)
        # Parse output: 192.168.1.1       00-11-22-33-44-55     dynamic
        for line in output.splitlines():
            if ip in line:
                match = re.search(r"([0-9a-fA-F]{2}[:-]){5}([0-9a-fA-F]{2})", line)
                if match:
                    # Normalize MAC format to colon-separated
                    return match.group(0).replace('-', ':').upper()
        return None
    except Exception:
        return None

def _apply_heuristics(hostname: str) -> Tuple[Optional[str], Optional[str], float]:
    """
    Returns (device_type, operating_system, heuristic_confidence)
    """
    if not hostname:
        return None, None, 0.0
        
    lower_host = hostname.lower()
    
    # OS indicators (conservative)
    os_name = None
    if any(x in lower_host for x in ["android", "galaxy", "pixel"]):
        os_name = "Android"
    elif "iphone" in lower_host or "ipad" in lower_host:
        os_name = "iOS"
    elif "macbook" in lower_host or "macmini" in lower_host or "imac" in lower_host:
        os_name = "macOS"
    # Note: DESKTOP-* or LAPTOP-* do not automatically imply Windows unless we see "windows" or "-pc" 
    elif "windows" in lower_host or "-pc" in lower_host:
        os_name = "Windows"
        
    # Device Type indicators (separate from OS)
    device_type = None
    if any(x in lower_host for x in ["android", "galaxy", "pixel", "iphone"]):
        device_type = "mobile"
    elif "ipad" in lower_host or "tablet" in lower_host:
        device_type = "tablet"
    elif any(x in lower_host for x in ["laptop", "notebook", "macbook"]) or lower_host.startswith("laptop-"):
        device_type = "laptop"
    elif any(x in lower_host for x in ["desktop", "pc", "imac"]) or lower_host.startswith("desktop-"):
        device_type = "desktop"
        
    confidence = 0.6 if (device_type or os_name) else 0.0
    return device_type, os_name, confidence

def enrich_device_identity(ip: str, device_id: str):
    """
    Called from a background thread to safely enrich a device's identity.
    Does not block the main event loop or the DNS server processing.
    """
    now = datetime.now(timezone.utc)
    
    # Check cache to avoid frequent lookups
    cached = _identity_cache.get(ip)
    if cached and (now - cached["last_resolved"]).total_seconds() < REFRESH_SECONDS:
        return
        
    db = SessionLocal()
    try:
        device = db.query(Device).filter(Device.id == device_id).first()
        if not device:
            return
            
        # 4. Localhost handling
        if ip == "127.0.0.1":
            if device.identity_source != "manual":
                device.display_name = "AEGIS Host"
                device.device_type = "local_host"
                device.identity_source = "system"
                device.identity_confidence = 1.0
                db.commit()
            return
            
        # 1. Resolve Hostname
        hostname = _get_hostname(ip)
        
        # 2. Resolve MAC (local subnet only)
        mac_address = _get_mac_address(ip)
        
        # 3. Apply Heuristics
        device_type = None
        os_name = None
        identity_source = None
        confidence = 0.0
        
        if hostname:
            device_type, os_name, heur_conf = _apply_heuristics(hostname)
            identity_source = "reverse_dns"
            confidence = 0.95
            if device.identity_source != "manual":
                device.hostname = hostname
                
        if mac_address:
            # If no hostname but we got MAC, source is ARP
            if not identity_source:
                identity_source = "arp"
                confidence = 0.9
            else:
                # Both hostname and MAC -> very high confidence
                confidence = 0.99
                
            device.mac_address = mac_address
            
        # Use heuristics alone if no network identity found (e.g. somehow we passed a hostname earlier)
        if not identity_source and (device_type or os_name):
            identity_source = "heuristics"
            confidence = 0.6
            
        # Update DB if not manually overridden
        if device.identity_source != "manual":
            # Overwrite with None if we couldn't confidently determine it
            device.device_type = device_type
            device.operating_system = os_name
            
            if identity_source:
                device.identity_source = identity_source
                device.identity_confidence = confidence

        db.commit()
        
        # Update cache
        _identity_cache[ip] = {
            "last_resolved": now,
            "data": {
                "hostname": hostname,
                "mac": mac_address
            }
        }
        
    except Exception as e:
        logger.error(f"Error enriching identity for {ip}: {e}")
    finally:
        db.close()
