# Amrita Vishwa Vidyapeetham, Mysuru Campus
## ATT 2.0: ICT DNS & HTTPS Production Configuration Guide
**Document Identifier:** `ATT-DOC-ICT-DNS-001`  
**Target Audience:** Campus ICT Department / Network & Systems Administrators  
**Project:** Automatic Timetable Generator (ATT 2.0)  
**Classification:** Restricted / Institutional Infrastructure Guide  
**Status:** ACTION REQUIRED BY CAMPUS ICT

---

## 1. Executive Summary
The Automatic Timetable Generator (ATT 2.0) has completed core development, automated regression testing, and security hardening on release branch `release/att-2.0`. To transition the system from local/intranet hosting to full campus production, the Campus Information and Communications Technology (ICT) Department must provision DNS records, assign static IP bindings, and configure SSL/TLS certificates.

As confirmed during Phase 10 network discovery, `att.amrita.edu` and `att-api.amrita.edu` currently return `NXDOMAIN` (`[Errno 11001]`). The application engineering team does not possess external DNS registrar or campus network gateway credentials. This guide provides the exact specifications needed for ICT execution.

---

## 2. Required DNS Records

| Fully Qualified Domain Name (FQDN) | Record Type | Target Destination | TTL | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `att.amrita.edu` | `A` (or `CNAME`) | `10.x.x.50` (Campus Intranet) / Public IP | 300s (Initial) / 86400s (Prod) | ATT 2.0 Web Frontend (Next.js UI) |
| `att-api.amrita.edu` | `A` (or `CNAME`) | `10.x.x.51` (Campus Intranet) / Public IP | 300s (Initial) / 86400s (Prod) | ATT 2.0 FastAPI Backend Services |

*Note: For the supervised CSE pilot, records can be restricted to the campus internal DNS resolver (`10.0.0.x`) if public routing is deferred.*

---

## 3. Port & Firewall Specifications

### 3.1 Network Ingress Rules
- **Port 80/TCP (HTTP):** Ingress permitted. Redirect 301 permanently to Port 443 (HTTPS).
- **Port 443/TCP (HTTPS):** Ingress permitted from Campus Subnets (`10.0.0.0/8`, `172.16.0.0/12`) and authorized remote faculty VPN.
- **Port 3000/TCP (Next.js Node Server):** Loopback only (`127.0.0.1:3000`). Direct external exposure BLOCKED.
- **Port 8000/TCP (FastAPI Uvicorn):** Loopback only (`127.0.0.1:8000`). Direct external exposure BLOCKED.
- **Port 5432/TCP (PostgreSQL):** Restricted to Application Server IP. No direct student/public access.

---

## 4. Nginx Reverse Proxy & SSL Termination Configuration

Place the following configuration in `/etc/nginx/sites-available/att.amrita.edu.conf`:

```nginx
# HTTP to HTTPS Global Redirect
server {
    listen 80;
    listen [::]:80;
    server_name att.amrita.edu att-api.amrita.edu;
    return 301 https://$host$request_uri;
}

# 1. ATT 2.0 Frontend (att.amrita.edu)
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name att.amrita.edu;

    # SSL Certificate Paths (Institutional Wildcard or Let's Encrypt)
    ssl_certificate /etc/ssl/certs/amrita_edu_chain.crt;
    ssl_certificate_key /etc/ssl/private/amrita_edu.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;

    # Security Headers
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-eval' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self' https://att-api.amrita.edu;" always;

    # Proxy to Next.js Frontend
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# 2. ATT 2.0 Backend API (att-api.amrita.edu)
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name att-api.amrita.edu;

    ssl_certificate /etc/ssl/certs/amrita_edu_chain.crt;
    ssl_certificate_key /etc/ssl/private/amrita_edu.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers on;

    client_max_body_size 16M;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 180s;
        proxy_connect_timeout 60s;
    }
}
```

---

## 5. SSL/TLS Certificate Provisioning Options

### Option A: Amrita Institutional Wildcard Certificate (`*.amrita.edu`)
If the campus has an existing wildcard commercial certificate:
1. Copy certificate bundle to `/etc/ssl/certs/amrita_edu_chain.crt`.
2. Secure private key in `/etc/ssl/private/amrita_edu.key` with permissions `chmod 600`.
3. Reload Nginx: `sudo nginx -t && sudo systemctl reload nginx`.

### Option B: Automated Let's Encrypt (Certbot)
If using automated Let's Encrypt certificates on public-facing interfaces:
```bash
sudo apt update && sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d att.amrita.edu -d att-api.amrita.edu
```

---

## 6. Verification and Acceptance Procedures

Execute the following commands from an external workstation on the campus network:

```bash
# 1. Verify DNS Resolution
nslookup att.amrita.edu
nslookup att-api.amrita.edu

# 2. Verify HTTPS Handshake and Security Headers
curl -I https://att.amrita.edu
curl -I https://att-api.amrita.edu/health

# 3. Verify API Health Endpoint JSON Output
curl -s https://att-api.amrita.edu/health | jq .
```

**Expected JSON Response:**
```json
{
  "status": "healthy",
  "version": "2.0.0",
  "environment": "production"
}
```

---

## 7. Sign-off and Handover Form

| Role | Name | Signature | Date | Status |
| :--- | :--- | :--- | :--- | :--- |
| Campus ICT Administrator | ____________________ | ____________________ | ____________ | PENDING |
| Systems Engineer | ____________________ | ____________________ | ____________ | PENDING |
| Security Lead | ____________________ | ____________________ | ____________ | PENDING |
