# SentraDNS - AI-Powered DNS Filtering Service

SentraDNS is a web-based dashboard, API, and active UDP DNS filtering service for classifying domains using Threat Intelligence, Behavioral Analysis, and AI/ML techniques. Built for SIH260003, it features a modern React/Vite frontend and a Python/FastAPI backend containing a fully functional, high-performance UDP DNS resolver.

## Features (Phase 1, 2, and 3 Complete)
- **Real DNS Interception:** Live UDP port 53/5354 interceptor parsing raw DNS packets.
- **Unified Threat Correlation:** 4-tier filtering hierarchy (Manual -> Threat Intel -> AI/ML -> Behavioral).
- **In-Memory Caching:** LRU cache for lightning-fast repeated queries (~70ms).
- **DGA Detection:** Machine learning applied to lexical features (entropy, alphanumeric ratios) to block algorithmically generated domains.
- **DNS Tunneling & Behavioral Detection:** Thread-safe state tracking to flag high-frequency unique subdomain lookups and rapid query bursts.
- **SOC Incident Response:** Groups related threats into actionable incidents.
- **Explainable AI (XAI):** Clear rationale provided for every block/flag.

## Prerequisites
- Node.js 18+
- Python 3.10+

## Installation

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

#### Environment Configuration (`.env`)
Create a `.env` file in the `backend/` directory:
```
JWT_SECRET_KEY=dev_secret_key
ADMIN_EMAIL=admin@sentradns.com
ADMIN_PASSWORD=admin
DNS_PORT=5354
DNS_HOST=127.0.0.1
```

### 2. Frontend Setup
```bash
cd frontend
npm install
```

## Running the Application

**Backend (API + DNS Server + Background Jobs)**
```bash
cd backend
venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
*Note: The FastAPI lifespan hooks automatically bind the UDP DNS server to `127.0.0.1:5354`.*

**Frontend (React Dashboard)**
```bash
cd frontend
npm run dev
```
Navigate to `http://localhost:5173` and login with `admin@sentradns.com` / `admin`.

## Testing Real DNS Traffic
You can point your machine's DNS or use `dig`/`nslookup` to test real resolution through the AI engine:
```bash
nslookup -port=5354 google.com 127.0.0.1
```
*Traffic Simulator (`traffic_simulator.py`) is included for development load-testing, but is NOT required for the DNS pipeline to function. Real queries will natively populate the Live Feed and Analytics.*

## Automated Testing & Validation
All Phase 1, Phase 2, and Phase 3 requirements are validated against a 30-test regression suite.
```bash
cd backend
venv\Scripts\python.exe -m pytest
```

See `SIH_DEMO_GUIDE.md` for live presentation instructions, and `FINAL_SYSTEM_ARCHITECTURE.md` for architectural details.
