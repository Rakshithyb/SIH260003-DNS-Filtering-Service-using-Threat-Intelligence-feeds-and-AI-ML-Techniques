# SIH Demonstration Guide

This guide provides a deterministic, repeatable workflow for demonstrating SentraDNS to the SIH judges. It utilizes **real DNS traffic** to prove the system works exactly as designed without relying on simulators.

## Prerequisites & Startup

1. **Start Backend**:
   ```bash
   cd backend
   venv\Scripts\activate
   uvicorn app.main:app --port 8000
   ```
   *Verify logs show: `Aegis DNS Server started on UDP 127.0.0.1:5354`*

2. **Start Frontend**:
   ```bash
   cd frontend
   npm run dev
   ```
   *Navigate to `http://localhost:5173` and login as `admin@sentradns.com` (password: `admin`).*

## Demo Sequence

Open two windows side-by-side: your Terminal (for DNS queries) and your Browser (showing SentraDNS dashboard).

### Step 1: Benign Traffic (Upstream Forwarding)
Demonstrate that normal internet traffic is allowed and forwarded successfully.
**Command**: 
```bash
nslookup -port=5354 example.com 127.0.0.1
```
**Expected Result**:
- Terminal: Resolves successfully to an IP address (e.g. `93.184.215.14`).
- Dashboard (Live Feed): Query appears as `ALLOWED` with source `none`.

### Step 2: Manual Policy Enforcement
Demonstrate immediate blocking of a specific domain by policy override.
**Action**:
1. In Dashboard, go to **Allow/Block Lists**.
2. Add `bad-test-domain.com` to the Blocklist.
**Command**:
```bash
nslookup -port=5354 bad-test-domain.com 127.0.0.1
```
**Expected Result**:
- Terminal: `NXDOMAIN` (or connection refused).
- Dashboard: Query appears as `BLOCKED` with source `manual_rule`.

### Step 3: DGA Detection (Explainable AI)
Demonstrate the AI Engine catching a dynamically generated malicious domain.
**Command**:
```bash
nslookup -port=5354 xqzk19vml200p.com 127.0.0.1
```
**Expected Result**:
- Terminal: `NXDOMAIN`.
- Dashboard: Query appears as `BLOCKED` with source `dga_model`.
- **Explainable AI**: Click the query to show XAI reasoning (e.g., "High entropy: 3.8", "Consonant sequence length: 5").

### Step 4: DNS Tunneling / Behavioral Anomaly
Demonstrate the stateful memory engine catching rapid unique subdomain tunneling.
**Command**:
Run this python snippet in a separate terminal to blast unique subdomains:
```python
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for i in range(30):
    query = f"\xab\xcd\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" \
            f"{chr(len(str(i)))}{i}\x06tunnel\x03com\x00\x00\x01\x00\x01".encode('latin-1')
    s.sendto(query, ("127.0.0.1", 5354))
```
**Expected Result**:
- Dashboard: Queries initially show `ALLOWED`, but suddenly flip to `BLOCKED` with source `behavioral_model`. 
- **Explainable AI**: Reason shows "High subdomain diversity: >20 subdomains for tunnel.com".

### Step 5: SOC Incident Response Workflow
Show how the previous behavioral anomaly generated a consolidated SOC incident.
**Action**:
1. In Dashboard, go to **Incidents**.
2. Show the active `High` severity incident for `tunnel.com`.
3. Open the Incident Details to show the aggregated query count and detection signals.
4. Click **Resolve** to close the incident, demonstrating workflow completion.

### Step 6: System Analytics & False Positive Handling
**Action**:
1. Go to **Analytics**. Point out the *Incidents by Severity* chart and *Detection Source Breakdown*.
2. Note that the dashboard handles real-time caching and policy changes seamlessly.

---
**End of Demo.** This flow rigorously proves real DNS interception, manual policies, AI detection, behavioral correlation, and SOC workflows.
