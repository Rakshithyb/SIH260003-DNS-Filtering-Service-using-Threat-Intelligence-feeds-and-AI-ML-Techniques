import asyncio
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from dnslib import DNSRecord, QTYPE, RCODE, RR, A, AAAA
from app.config import settings
from app.services.rule_engine import evaluate_domain
from app.db import SessionLocal
from app.models.query import Query as QueryModel
from datetime import datetime, timezone, timedelta
from app.services.cache import verdict_cache
from app.services.behavior_engine import behavior_tracker
from app.models.incident import Incident

logger = logging.getLogger(__name__)

# Executor for synchronous rule engine evaluations
executor = None
incident_lock = threading.Lock()
device_lock = threading.Lock()

class UpstreamProtocol(asyncio.DatagramProtocol):
    def __init__(self, request_data, on_response_future):
        self.request_data = request_data
        self.on_response_future = on_response_future
        self.transport = None

    def connection_made(self, transport):
        self.transport = transport
        self.transport.sendto(self.request_data)

    def datagram_received(self, data, addr):
        if not self.on_response_future.done():
            self.on_response_future.set_result(data)
        self.transport.close()

    def error_received(self, exc):
        if not self.on_response_future.done():
            self.on_response_future.set_exception(exc)

    def connection_lost(self, exc):
        if not self.on_response_future.done() and exc is not None:
            self.on_response_future.set_exception(exc)

class AegisDNSProtocol(asyncio.DatagramProtocol):
    def __init__(self):
        self.transport = None

    def connection_made(self, transport):
        self.transport = transport
        logger.info(f"Aegis DNS Server started on UDP {settings.DNS_HOST}:{settings.DNS_PORT}")

    def datagram_received(self, data, addr):
        asyncio.create_task(self.handle_query(data, addr))

    async def handle_query(self, data, addr):
        if len(data) > settings.DNS_MAX_PACKET_SIZE:
            logger.warning(f"Oversized DNS packet from {addr} ({len(data)} bytes). Dropping.")
            return

        try:
            request = DNSRecord.parse(data)
        except Exception as e:
            logger.warning(f"Failed to parse DNS packet from {addr}: {e}")
            return

        if not request.questions:
            return

        q = request.q
        domain = str(q.qname)
        
        # Safe normalization
        normalized_domain = domain.lower().rstrip('.')
        
        qtype = q.qtype

        # Phase 1 supports only A (1) and AAAA (28)
        if qtype not in (QTYPE.A, QTYPE.AAAA):
            reply = request.reply()
            reply.header.rcode = getattr(RCODE, 'NOTIMP', 4)
            self.transport.sendto(reply.pack(), addr)
            return

        loop = asyncio.get_running_loop()
        verdict = "allowed"
        detection_source = "none"
        confidence_score = 0.0
        risk_score = 0.0
        category = None
        reasons = []

        cached_result = verdict_cache.get(normalized_domain)
        
        if cached_result:
            verdict = cached_result["verdict"]
            detection_source = cached_result["detection_source"]
            confidence_score = cached_result["confidence_score"]
            risk_score = cached_result.get("risk_score", 0.0)
            category = cached_result.get("category", None)
            reasons = cached_result.get("reasons", [])
            action = cached_result.get("action", verdict)
            threat_category = cached_result.get("threat_category", category)
            ml_score = cached_result.get("ml_score", 0.0)
            threat_intel_match = cached_result.get("threat_intel_match", 0)
            threat_intel_sources = cached_result.get("threat_intel_sources", [])
            rule_match = cached_result.get("rule_match", None)
            rule_reason = cached_result.get("rule_reason", None)
            final_reason = cached_result.get("final_reason", None)
        else:
            try:
                # 1. Behavioral Analysis (Sync, in-memory)
                client_ip = addr[0]
                tunneling_score, anomaly_score, behavior_reasons = behavior_tracker.analyze_behavior(
                    client_ip, normalized_domain, qtype
                )
                
                # 2. Rule Engine Evaluation
                def evaluate():
                    db = SessionLocal()
                    try:
                        return evaluate_domain(
                            db, 
                            normalized_domain,
                            tunneling_score=tunneling_score,
                            anomaly_score=anomaly_score,
                            behavior_reasons=behavior_reasons
                        )
                    finally:
                        db.close()

                result = await asyncio.wait_for(
                    loop.run_in_executor(executor, evaluate),
                    timeout=settings.DNS_RULE_ENGINE_TIMEOUT
                )
                verdict = result.verdict
                detection_source = result.detection_source
                confidence_score = result.confidence_score
                risk_score = result.risk_score
                category = result.category
                reasons = result.reasons
                
                # Structured Security Evidence
                action = getattr(result, "action", verdict)
                threat_category = getattr(result, "threat_category", category)
                ml_score = getattr(result, "ml_score", 0.0)
                threat_intel_match = getattr(result, "threat_intel_match", 0)
                threat_intel_sources = getattr(result, "threat_intel_sources", [])
                rule_match = getattr(result, "rule_match", None)
                rule_reason = getattr(result, "rule_reason", None)
                final_reason = getattr(result, "final_reason", None)
                
                # Only cache deterministic success
                verdict_cache.set(normalized_domain, {
                    "verdict": verdict,
                    "detection_source": detection_source,
                    "confidence_score": confidence_score,
                    "risk_score": risk_score,
                    "category": category,
                    "reasons": reasons,
                    "action": action,
                    "threat_category": threat_category,
                    "ml_score": ml_score,
                    "threat_intel_match": threat_intel_match,
                    "threat_intel_sources": threat_intel_sources,
                    "rule_match": rule_match,
                    "rule_reason": rule_reason,
                    "final_reason": final_reason
                })

            except asyncio.TimeoutError:
                logger.error(f"Rule engine timeout for {normalized_domain}")
                verdict = settings.DNS_FAIL_MODE.lower()
                detection_source = "timeout"
                action = verdict
                threat_category = None
                ml_score = 0.0
                threat_intel_match = 0
                threat_intel_sources = []
                rule_match = None
                rule_reason = None
                final_reason = "Timeout during evaluation"
            except Exception as e:
                logger.error(f"Rule engine error for {normalized_domain}: {e}")
                verdict = settings.DNS_FAIL_MODE.lower()
                detection_source = "error"
                action = verdict
                threat_category = None
                ml_score = 0.0
                threat_intel_match = 0
                threat_intel_sources = []
                rule_match = None
                rule_reason = None
                final_reason = f"Error during evaluation: {str(e)}"

        # Determine dns_response
        dns_response = "SUCCESS"
        if verdict in ("blocked", "flagged"):
            dns_response = "NXDOMAIN" if settings.DNS_BLOCK_RESPONSE.upper() == "NXDOMAIN" else "REFUSED"

        # Log query to DB in the background
        asyncio.create_task(self.log_query(
            normalized_domain, addr[0], verdict, detection_source, confidence_score, risk_score, category, reasons,
            action, threat_category, ml_score, threat_intel_match, threat_intel_sources, rule_match, rule_reason, final_reason, dns_response
        ))

        if verdict in ("blocked", "flagged"):
            # Block the domain
            reply = request.reply()
            
            # Note: The instructions say "DNS_BLOCK_RESPONSE=NXDOMAIN", 
            # "Do NOT use 0.0.0.0 sinkholing in Phase 1."
            if settings.DNS_BLOCK_RESPONSE.upper() == "NXDOMAIN":
                reply.header.rcode = getattr(RCODE, 'NXDOMAIN', 3)
            else:
                reply.header.rcode = getattr(RCODE, 'REFUSED', 5)
            
            self.transport.sendto(reply.pack(), addr)
            return

        # Forward allowed query to upstream DNS
        upstream_response_data = await self.forward_to_upstream(data)
        
        if upstream_response_data:
            try:
                # Ensure we preserve the client's original transaction ID
                # Though if we forward exactly the same packet and the upstream
                # responds with the same ID, we just pass it back.
                # But to be perfectly safe against mixups:
                resp = DNSRecord.parse(upstream_response_data)
                if resp.header.id != request.header.id:
                    resp.header.id = request.header.id
                    upstream_response_data = resp.pack()
                
                self.transport.sendto(upstream_response_data, addr)
            except Exception as e:
                logger.error(f"Error packing upstream response: {e}")
                self._send_servfail(request, addr)
        else:
            self._send_servfail(request, addr)

    async def forward_to_upstream(self, request_data):
        loop = asyncio.get_running_loop()
        on_response_future = loop.create_future()
        
        transport = None
        try:
            transport, protocol = await asyncio.wait_for(
                loop.create_datagram_endpoint(
                    lambda: UpstreamProtocol(request_data, on_response_future),
                    remote_addr=(settings.UPSTREAM_DNS, settings.UPSTREAM_DNS_PORT)
                ),
                timeout=settings.DNS_TIMEOUT
            )
            response_data = await asyncio.wait_for(
                on_response_future,
                timeout=settings.DNS_TIMEOUT
            )
            return response_data
        except asyncio.TimeoutError:
            logger.error(f"Upstream DNS timeout ({settings.UPSTREAM_DNS})")
            return None
        except Exception as e:
            logger.error(f"Upstream DNS error: {e}")
            return None
        finally:
            if transport:
                transport.close()

    def _send_servfail(self, request, addr):
        reply = request.reply()
        reply.header.rcode = getattr(RCODE, 'SERVFAIL', 2)
        self.transport.sendto(reply.pack(), addr)
        
    async def log_query(self, domain, source_ip, verdict, detection_source, confidence_score, risk_score, category, reasons, 
                        action, threat_category, ml_score, threat_intel_match, threat_intel_sources, rule_match, rule_reason, final_reason, dns_response):
        loop = asyncio.get_running_loop()

        def _log(main_loop):
            db = SessionLocal()
            try:
                now = datetime.now(timezone.utc)
                incident_id = None
                
                # Incident creation logic - ONLY FOR BLOCKED/FLAGGED queries (per Phase 5 user rule #3)
                if verdict in ("blocked", "flagged"):
                    base_domain = behavior_tracker._get_base_domain(domain)
                    
                    with incident_lock:
                        # Look for active incident within 60 minutes
                        cutoff = now - timedelta(minutes=60)
                        incident = db.query(Incident).filter(
                            Incident.source_ip == source_ip,
                            Incident.base_domain == base_domain,
                            Incident.status == "active",
                            Incident.last_seen >= cutoff
                        ).first()
                        
                        if incident:
                            incident.last_seen = now
                            incident.query_count += 1
                            # Append new reasons if not already present
                            existing_signals = list(incident.detection_signals)
                            for r in reasons:
                                if r not in existing_signals:
                                    existing_signals.append(r)
                            
                            # Reassign to trigger SQLAlchemy JSON mutation detection
                            incident.detection_signals = existing_signals
                                    
                            if verdict == "blocked" and incident.severity != "high":
                                incident.severity = "high"
                            elif verdict == "flagged" and incident.severity == "low":
                                incident.severity = "medium"
                                
                            incident_id = incident.id
                            db.commit()
                        else:
                            # Create new incident
                            severity = "high" if verdict == "blocked" else "medium"
                            new_incident = Incident(
                                severity=severity,
                                source_ip=source_ip,
                                base_domain=base_domain,
                                domain=domain,
                                action=action,
                                threat_category=threat_category,
                                ml_score=ml_score,
                                threat_intel_match=threat_intel_match,
                                threat_intel_sources=threat_intel_sources,
                                rule_match=rule_match,
                                rule_reason=rule_reason,
                                final_reason=final_reason,
                                dns_response=dns_response,
                                start_time=now,
                                last_seen=now,
                                query_count=1,
                                detection_signals=reasons
                            )
                            db.add(new_incident)
                            db.commit()
                            db.refresh(new_incident)
                            incident_id = new_incident.id
                            
                            # For the query reference, we don't have the query_id yet because we haven't saved it.
                            # We will update it below.
                
                # Device tracking logic
                from app.models.device import Device
                
                device_id = None
                with device_lock:
                    if source_ip != settings.UPSTREAM_DNS:
                        device = db.query(Device).filter(Device.current_ip == source_ip).first()
                        if device:
                            device.last_seen = now
                            device.query_count += 1
                            db.commit()
                        else:
                            device = Device(
                                current_ip=source_ip,
                                first_seen=now,
                                last_seen=now,
                                query_count=1,
                                status="active"
                            )
                            db.add(device)
                            db.commit()
                            db.refresh(device)
                    
                        device_id = device.id

                # Trigger background identity enrichment without blocking DB logging
                if device_id:
                    from app.services.device_identity import enrich_device_identity
                    executor.submit(enrich_device_identity, source_ip, device_id)
                
                # Capture the current hostname/display name for the websocket
                device_display_name = device.display_name if (device_id and device) else None
                device_hostname = device.hostname if (device_id and device) else None

                q = QueryModel(
                    timestamp=now,
                    domain=domain,
                    source_ip=source_ip,
                    verdict=verdict,
                    detection_source=detection_source,
                    confidence_score=confidence_score,
                    risk_score=risk_score,
                    category=category,
                    reasons=reasons,
                    action=action,
                    threat_category=threat_category,
                    ml_score=ml_score,
                    threat_intel_match=threat_intel_match,
                    threat_intel_sources=threat_intel_sources,
                    rule_match=rule_match,
                    rule_reason=rule_reason,
                    final_reason=final_reason,
                    dns_response=dns_response,
                    incident_id=incident_id,
                    device_id=device_id
                )
                db.add(q)
                db.commit()
                db.refresh(q)
                
                # Link incident back to query if new incident
                if incident_id:
                    with incident_lock:
                        inc = db.query(Incident).filter(Incident.id == incident_id).first()
                        if inc and not inc.query_id:
                            inc.query_id = q.id
                            db.commit()
                
                # Publish to WebSocket
                from app.services.event_manager import event_manager
                import asyncio
                event_data = {
                    "id": q.id,
                    "timestamp": q.timestamp.isoformat() + "Z",
                    "domain": q.domain,
                    "sourceIp": q.source_ip,
                    "deviceDisplayName": device_display_name,
                    "deviceHostname": device_hostname,
                    "deviceId": device_id,
                    "verdict": q.verdict,
                    "detectionSource": q.detection_source,
                    "confidenceScore": q.confidence_score,
                    "riskScore": q.risk_score,
                    "category": q.category,
                    "reasons": q.reasons,
                    "action": q.action,
                    "threatCategory": q.threat_category,
                    "mlScore": q.ml_score,
                    "threatIntelMatch": q.threat_intel_match,
                    "threatIntelSources": q.threat_intel_sources,
                    "ruleMatch": q.rule_match,
                    "ruleReason": q.rule_reason,
                    "finalReason": q.final_reason,
                    "dnsResponse": q.dns_response,
                    "deviceId": q.device_id
                }
                asyncio.run_coroutine_threadsafe(event_manager.publish(event_data), main_loop)
                
            except Exception as e:
                logger.error(f"Failed to log DNS query or incident: {e}")
            finally:
                db.close()
        
        await loop.run_in_executor(executor, _log, loop)


dns_transport = None

async def start_dns_server():
    global executor, dns_transport
    
    if not settings.DNS_ENABLED:
        logger.info("DNS server is disabled in config.")
        return

    logger.info("Starting DNS server...")
    executor = ThreadPoolExecutor(max_workers=settings.DNS_MAX_CONCURRENCY)
    
    loop = asyncio.get_running_loop()
    dns_transport, protocol = await loop.create_datagram_endpoint(
        lambda: AegisDNSProtocol(),
        local_addr=(settings.DNS_HOST, settings.DNS_PORT)
    )

async def stop_dns_server():
    global executor, dns_transport
    logger.info("Stopping DNS server...")
    
    if dns_transport:
        dns_transport.close()
        dns_transport = None
        
    if executor:
        executor.shutdown(wait=False)
        executor = None
