# DNS Engine Architecture (Phase 1)

The SentraDNS core engine acts as a UDP DNS proxy that evaluates incoming requests against our threat intelligence pipeline before allowing them to be forwarded to a real upstream resolver.

## Architecture

The DNS server runs inside the FastAPI application using Python's `asyncio.DatagramProtocol`. It uses `dnslib` to parse and build DNS packets.

```mermaid
graph TD
    Client[DNS Client] -->|UDP:5353| AegisDNS[Aegis DNS Server]
    AegisDNS -->|Parse| dnslib[dnslib]
    dnslib --> Engine[Rule Engine]
    
    Engine -->|1. List| List[Manual Lists]
    Engine -->|2. Feeds| Feeds[Threat Intel]
    Engine -->|3. AI| ML[ML Model]
    
    Engine -->|Verdict| AegisDNS
    AegisDNS -->|Log| DB[(SQLite: Queries)]
    
    AegisDNS -->|Allowed| Upstream[Upstream DNS: 8.8.8.8]
    Upstream -->|Response| AegisDNS
    AegisDNS -->|Response| Client
    
    AegisDNS -->|Blocked| Block[NXDOMAIN]
    Block --> Client
```

## Request Flow

1. **Incoming Request**: Client sends a UDP packet to the DNS server port (e.g., 5353).
2. **Parsing**: The packet is parsed using `dnslib`. If malformed, the packet is ignored safely. Only `A` and `AAAA` requests are currently supported. Unsupported requests are returned with `NOTIMP` or `REFUSED`.
3. **Normalization**: The domain name is lowercased and trailing dots are stripped.
4. **Rule Engine**: A background worker thread (managed by a bounded `ThreadPoolExecutor`) synchronously checks the domain against the manual lists, threat feeds, and ML model. This runs with a timeout `DNS_RULE_ENGINE_TIMEOUT`.
5. **Decision**:
   - **Allowed**: The server creates an isolated short-lived UDP connection to the configured upstream DNS server (e.g., 8.8.8.8), forwards the request, awaits a response (with `DNS_TIMEOUT`), and sends the response back to the client.
   - **Blocked**: The server replies directly to the client with `NXDOMAIN` (or as configured in `DNS_BLOCK_RESPONSE`).
6. **Logging**: All queries and their verdicts are logged to the `queries` table.

## Security and Robustness

- **Concurrency**: Evaluators run in a `ThreadPoolExecutor` capped by `DNS_MAX_CONCURRENCY` to prevent thread exhaustion during a spike or DoS attempt.
- **Upstream Failures**: If the upstream resolver times out or fails, a `SERVFAIL` response is returned to the client.
- **Engine Timeouts**: If the rule engine is overloaded and times out, `DNS_FAIL_MODE` determines the verdict (default is `ALLOW`).
- **Packet Limits**: Strict limits (e.g., 512 bytes) are enforced on incoming packets via `DNS_MAX_PACKET_SIZE` to prevent amplification or buffer issues.
