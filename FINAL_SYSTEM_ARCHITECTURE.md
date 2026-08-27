# SentraDNS Final System Architecture

SentraDNS is designed to process extremely high-volume UDP DNS queries with sub-millisecond overhead, utilizing a combination of in-memory caching, synchronous thread-pool offloading, and background async DB writes.

## 1. High-Level Flow

1. **DNS Client** sends UDP Port 53/5354 query to SentraDNS `AegisDNSProtocol`.
2. **LRU Cache Check**: System checks if verdict exists in `verdict_cache`. If hit -> immediately return ALLOW/BLOCK.
3. **Behavioral Engine**: System registers the client IP, query rate, subdomain diversity, and TXT request frequency in `BehaviorTracker`.
4. **Threat Correlation Rule Engine**: Evaluates in this strict order:
   - *Manual Allowlist/Blocklist* (Admin overrides)
   - *Threat Intelligence Feeds* (PhishTank, URLhaus, OpenPhish DB syncs)
   - *AI/ML Lexical DGA Model* (RandomForest predictions & heuristic scoring)
5. **Incident Aggregation**: If blocked or highly suspicious, correlates with active incidents within the last 60 minutes.
6. **Background DB Log**: Dispatches query logging to SQLite/Postgres asynchronously.
7. **Resolution**:
   - If ALLOWED: Forwards the exact UDP byte packet to Upstream DNS (e.g. `8.8.8.8:53`).
   - If BLOCKED: Forges a deterministic `NXDOMAIN` (or `REFUSED`) packet and returns to client.

## 2. Component Hierarchy

### The DNS Transport Layer (`dns_server.py`)
Utilizes `asyncio.DatagramProtocol` combined with `dnslib` for zero-copy packet parsing. 
- Avoids blocking the main FastAPI event loop by dispatching database reads/writes to a bounded `ThreadPoolExecutor`.

### The Behavior Engine (`behavior_engine.py`)
A thread-safe, purely in-memory sliding window tracking system.
- Limits memory via `max_clients=10000`.
- Implements `threading.Lock` to guarantee safety across highly concurrent UDP packets.
- Identifies DNS Tunneling via unique subdomain velocity.

### The Unified Rule Engine (`rule_engine.py`)
Synthesizes signals from all models and feeds.
- Calculates a unified `Risk Score` (0-100).
- Applies `auto_block_threshold` and `auto_flag_threshold`.
- Compiles `Explainable AI (XAI)` reasoning text lists.

### The Database & API (`FastAPI` + `SQLAlchemy`)
- The React Frontend communicates with the API over REST to fetch Live Feeds, Analytics, and Incidents.
- The `Incident` architecture leverages JSON columns to store aggregated detection signals.

## 3. Data Flow Diagram

```mermaid
graph TD
    Client[DNS Client] -->|UDP:5354| Listener[Aegis DNS Protocol]
    Listener --> Cache{LRU Cache}
    Cache -->|Hit| Responder[DNS Responder]
    
    Cache -->|Miss| BE[Behavior Tracker]
    BE --> RE[Rule Engine]
    
    RE -->|1| Manual(Manual Lists)
    RE -->|2| Feeds(Threat Feeds)
    RE -->|3| ML(ML/DGA Model)
    
    Manual --> Aggregator[Verdict Aggregator]
    Feeds --> Aggregator
    ML --> Aggregator
    
    Aggregator --> Log[Async DB Logger & Incident Manager]
    Aggregator --> Responder
    
    Responder -->|Block| Client
    Responder -->|Allow| Upstream[8.8.8.8]
    Upstream --> Client
```
