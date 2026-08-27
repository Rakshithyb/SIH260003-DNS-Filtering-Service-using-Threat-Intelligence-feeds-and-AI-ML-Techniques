# SIH Presentation Content

This narrative structure is designed directly around the actual implemented and verified features of SentraDNS.

## 1. The Problem
Conventional DNS filters rely on static blocklists (Threat Intel). They suffer from a critical flaw: they cannot detect zero-day threats, Algorithmically Generated Domains (DGAs), or behavioral attacks like DNS Tunneling until the domain is manually analyzed and added to a list. This creates a "patient zero" vulnerability window.

## 2. Our Solution: SentraDNS
SentraDNS is a hybrid DNS security engine that bridges this gap. It natively intercepts UDP DNS traffic, passing it through an ultra-fast in-memory cache, Threat Intel feeds, an AI/ML Lexical model, and a stateful Behavioral Anomaly Tracker.

## 3. Real DNS Interception (Phase 1)
*Demonstrate live UDP resolution*
Unlike simple API wrappers, SentraDNS includes a native, lightweight UDP socket listener parsing binary DNS packets. It evaluates requests synchronously, safely isolated via thread-pools, and forwards benign traffic cleanly to upstream servers (e.g., 8.8.8.8).

## 4. Explainable AI & DGA Detection (Phase 2 & 3)
*Demonstrate synthetic DGA block*
When a domain bypassing all threat feeds arrives, our AI model extracts lexical features:
- Entropy
- Consonant/Vowel ratio
- Longest consonant sequence
- Typosquatting distance

When blocked, the AI provides **Explainable AI (XAI) reasons** in the dashboard, translating mathematical confidence into human-readable rationale (e.g., "High entropy: 3.82").

## 5. DNS Tunneling & Behavioral Engine (Phase 3)
*Demonstrate rapid unique-subdomain script*
Attackers use DNS Tunneling to exfiltrate data via encoded subdomains. 
SentraDNS tracks traffic states over sliding 60-second windows using an LRU-bound `BehaviorTracker`. If it detects high velocity of unique subdomains, it identifies the tunneling attack, calculates a tunneling score, and immediately overrides to a BLOCK.

## 6. SOC Incident Response (Phase 3)
Instead of overwhelming analysts with 10,000 separate blocked queries, our Threat Correlation engine automatically groups related rapid behavioral signals by source IP and Base Domain into a singular **SOC Incident**. This reduces alert fatigue and provides an actionable UI for analysts.

## 7. Performance & Security
By utilizing an in-memory `verdict_cache`, warm lookup latency drops to an average of **~70ms** locally. The thread-safe architecture handles rapid bursts seamlessly, preventing deadlocks or duplicate DB mutations.

## 8. Innovation & Advantages
- **AI-Only Detection**: Catching threats before they hit OSINT feeds.
- **Context-Aware Analytics**: Real-time integration bridging low-level UDP packets and high-level React UX.
- **Explainability**: Security tools must be trusted; our XAI ensures analysts know *why* a block occurred.

## 9. Future Scope
- Integration with live PCAP stream parsing.
- Horizontal scaling with Redis for multi-node behavior tracking.
- DoH (DNS-over-HTTPS) intercept handling.
