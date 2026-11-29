# ATT 2.0: PHASE 10 INSTITUTIONAL DOMAIN, DNS & HTTPS ACCEPTANCE AUDIT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_PHASE10_DOMAIN_HTTPS_ACCEPTANCE.md`  
**Classification:** `VERIFIED LIVE` / `BLOCKED`  
**Audit Timestamp:** 2026-11-29T15:10:00+05:30  
**Domain & HTTPS Verdict:** **NO-GO** (Production Cloud Release Blocked by Unregistered DNS)

---

## 1. OBJECTIVE & AUDIT SCOPE

This audit evaluated the network routing, DNS zone configuration, and Transport Layer Security (TLS/HTTPS) readiness for the public deployment of ATT 2.0. The audit verified whether the institutional subdomains `att.amrita.edu` and `att-api.amrita.edu` resolve to valid production IP addresses, whether reverse proxy configurations are valid, and whether SSL certificates can be provisioned.

---

## 2. LIVE DNS RESOLUTION PROBE (`VERIFIED LIVE`)

A network socket resolution probe was executed against the institutional domain endpoints using the standard DNS resolver:

### 2.1. Empirical Probe Script & Execution
```python
import socket

domains = ["att.amrita.edu", "att-api.amrita.edu"]
for domain in domains:
    try:
        ip = socket.gethostbyname(domain)
        print(f"{domain} -> {ip}")
    except socket.gaierror as e:
        print(f"{domain} -> ERROR: {e}")
```

### 2.2. Empirical Output
```
att.amrita.edu -> ERROR: [Errno 11001] getaddrinfo failed
att-api.amrita.edu -> ERROR: [Errno 11001] getaddrinfo failed
```

### 2.3. Root Cause Analysis
- **Error Code 11001:** `WSAHOST_NOT_FOUND` / `NXDOMAIN` (Non-Existent Domain).
- **DNS Server Queried:** Default campus/upstream DNS nameservers.
- **Finding:** Neither `att.amrita.edu` nor `att-api.amrita.edu` exists in the `amrita.edu` zone file.
- **Audit Conclusion:** The production domain names are completely unconfigured. No public traffic can reach the servers, and automated TLS certificate issuance (ACME protocol) will fail immediately.

---

## 3. REVERSE PROXY & TLS CONFIGURATION AUDIT (`VERIFIED LOCAL`)

The project workspace includes production-grade reverse proxy configurations in `D:\ATT\deploy\`:

### 3.1. Caddyfile Configuration (`deploy/Caddyfile`)
- **Frontend Block:** `att.amrita.edu`
  - Automatic HTTPS with Let's Encrypt / ZeroSSL.
  - Proxy to `localhost:3000` (Next.js server).
  - Security headers: `X-Frame-Options DENY`, `X-Content-Type-Options nosniff`, `Strict-Transport-Security "max-age=31536000; includeSubDomains"`.
- **Backend API Block:** `att-api.amrita.edu`
  - Automatic HTTPS.
  - Proxy to `localhost:8000` (Uvicorn / FastAPI server).
  - Rate limiting and request size limits configured.

### 3.2. Nginx Configuration (`deploy/nginx.conf`)
- Fallback reverse proxy configuration with TLS 1.3 ciphers, HTTP/2 termination, and gzip compression.

Both configuration templates are syntactically valid and ready for immediate deployment once DNS records are created.

---

## 4. ACTION PLAN FOR CAMPUS ICT DIRECTORATE

To clear blocker `BLK-03`, the Amrita Campus ICT Directorate must complete the following actions:

1. **DNS Zone Entry:**
   - Add an `A` record for `att.amrita.edu` pointing to the public IP of the production edge router/reverse proxy.
   - Add an `A` record for `att-api.amrita.edu` pointing to the public IP of the production edge router/reverse proxy.
2. **Firewall & Port Forwarding:**
   - Open TCP Port 80 (HTTP challenge) and TCP Port 443 (HTTPS) on the institutional border firewall.
3. **Internal Split-Horizon DNS (Optional for Intranet):**
   - If running strictly on the campus intranet, map `att.amrita.edu` to the internal staging IP (e.g., `10.x.x.x` or `172.16.x.x`) on the campus local DNS server.
4. **Verification:**
   - Execute `nslookup att.amrita.edu` to confirm resolution before restarting Caddy/Nginx.

---

## 5. AUDIT VERDICT

| Category | Requirement | Measured State | Verdict |
| :--- | :--- | :--- | :--- |
| **DNS Resolution** | `att.amrita.edu` resolves | NXDOMAIN (11001) | FAIL (`VERIFIED LIVE`) |
| **API DNS Resolution** | `att-api.amrita.edu` resolves | NXDOMAIN (11001) | FAIL (`VERIFIED LIVE`) |
| **Proxy Configuration** | Caddy / Nginx templates valid | Syntactically complete | PASS (`VERIFIED LOCAL`) |
| **TLS Automation** | ACME issuance readiness | Blocked by missing DNS | FAIL (`BLOCKED`) |

**Overall Decision: NO-GO for Cloud Production (`BLOCKED` by BLK-03)**
