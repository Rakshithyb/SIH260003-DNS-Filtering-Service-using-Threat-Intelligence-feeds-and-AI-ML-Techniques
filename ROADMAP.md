# Roadmap

## Phase 1 (Completed)
- [x] Basic UDP DNS Server (`asyncio`, `dnslib`)
- [x] Integration with existing `rule_engine`
- [x] Upstream forwarding for allowed domains
- [x] NXDOMAIN blocking for flagged domains
- [x] Database logging of queries

## Phase 2 (Completed)
- [x] In-memory caching (LRU Cache) for DNS resolution
- [x] Enhanced ML features

## Phase 3 (Completed & Verified)
- [x] DGA Detection enhancements (Integrated & Verified)
- [x] Behavioral Engine (DNS Tunneling detection - Thread Safe)
- [x] Unified Threat Correlation
- [x] SOC Incident tracking and frontend dashboard
- [x] Real DNS Traffic Validation
- [x] Performance Benchmarking
- [x] Phase 3 Audit & Hardening (WebSockets, Concurrency, API Limits)

## Phase 4 (Upcoming)
- [ ] PCAP file parsing and analysis
- [ ] IP reputation checking
- [ ] Automated deployments (Docker / Kubernetes)
