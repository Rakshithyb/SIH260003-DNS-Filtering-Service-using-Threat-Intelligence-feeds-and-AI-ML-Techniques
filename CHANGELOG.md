# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased] - 2026-08-25

### Added & Verified (Final SIH Demo Prep)
- **Phase 3 Audit & Hardening**: Fixed WebSocket unbound queues (added maxsize), race conditions in device creation via locking, and API limit boundaries.
- **Real-Traffic Validation**: System fully verified to intercept and process standard UDP DNS queries via `dnslib` without simulator dependencies.
- **Performance Benchmarking**: Added `measure_perf.py` demonstrating ~70ms warm cache latency.
- **Security Hardening**: Fixed a race condition in `dns_server.py` where rapid tunneling query bursts could spawn duplicate incidents by implementing `threading.Lock()`.
- **SIH Demo Readiness**: Generated `SIH_DEMO_GUIDE.md`, `FINAL_SYSTEM_ARCHITECTURE.md`, `TEST_AND_VALIDATION_REPORT.md`, and `FINAL_PROJECT_AUDIT.md`.
- **Phase 3 Behavior & Tunneling Detection**: Added `BehaviorTracker` for dynamic unique subdomain/TXT query tracking and integration into a unified Threat Correlation rule engine.
- **Phase 3 Incident Response**: Added robust `Incident` SOC dashboard, database models, API routers, and analytics charts.
- **Phase 2 In-Memory LRU Cache**: Implemented caching for DNS lookups to improve latency performance.
- **Phase 1 DNS Server**: Implemented a functional UDP DNS server using `dnslib` and `asyncio.DatagramProtocol`.
- **FastAPI Lifecycle Integration**: DNS server automatically starts and stops with the FastAPI backend.
- **Rule Engine Integration**: DNS server synchronously queries the rule engine (Manual Lists -> Threat Feeds -> ML) within a bounded thread pool.
- **Upstream Forwarding**: Allowed domains are forwarded to a configured upstream DNS server (e.g., 8.8.8.8) with strict transaction ID isolation.
- **NXDOMAIN Blocking**: Malicious domains are sinkholed with an `NXDOMAIN` response.
- **Configuration**: Added DNS specific configurations in `.env.example` and `config.py` (e.g., `DNS_PORT`, `DNS_MAX_CONCURRENCY`, `DNS_MAX_PACKET_SIZE`).
- **Automated Tests**: Added `pytest` coverage for the new DNS component in `backend/tests/test_dns.py`.
- **Documentation**: Added DNS architecture documentation at `docs/04_system_architecture/dns-engine.md`.
