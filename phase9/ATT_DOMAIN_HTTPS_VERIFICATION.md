# ATT 2.0: DOMAIN, HTTPS & REVERSE PROXY VERIFICATION REPORT
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Execution Phase:** Phase 9 (Networking & Domain Gate)  
**Date:** November 2026  
**Auditor:** Network & Infrastructure Security Specialist  

---

## 1. Domain Architecture & Empirical DNS Probes

ATT 2.0 requires two institutional subdomains configured on the campus network:
1. `att.amrita.edu`: Routes to Next.js frontend (Port 3000).
2. `att-api.amrita.edu`: Routes to FastAPI backend (Port 8000).

### Empirical DNS Lookup Results
Executed via `socket.gethostbyname()`:
```
--- CHECKING DNS RESOLUTION ---
att.amrita.edu: resolution failed ([Errno 11001] getaddrinfo failed)
att-api.amrita.edu: resolution failed ([Errno 11001] getaddrinfo failed)
staging-att.amrita.edu: resolution failed ([Errno 11001] getaddrinfo failed)
```

**Technical Finding:**
- The target institutional domains are **not yet registered** in campus or public DNS.
- **Rule Compliance:** The agent cannot and will not modify institutional DNS without authorization.
- **Status:** **BLOCKED BY EXTERNAL AUTHORIZATION**. Campus IT Network Administration must create the designated DNS records.

---

## 2. Action Required from Campus IT Network Administration

The Campus IT network administrator must add the following A-records to the institutional DNS server (or internal campus BIND/Active Directory DNS):

```dns
; ATT 2.0 Institutional DNS Configuration
att.amrita.edu.       IN  A   [CAMPUS_SERVER_PUBLIC_OR_INTERNAL_IP]
att-api.amrita.edu.   IN  A   [CAMPUS_SERVER_PUBLIC_OR_INTERNAL_IP]
```

---

## 3. Reverse Proxy & TLS Configuration

### 3.1 Recommended Caddy Server Configuration (`Caddyfile`)
Caddy provides automated Let's Encrypt TLS issuance, automatic HTTPS redirection, and optimized reverse proxying:

```caddy
# ================================================================
# Caddyfile: Production Domain Configuration for ATT 2.0
# ================================================================

# 1. Frontend Portal
att.amrita.edu {
    # Automatic HTTPS or specify custom campus certificate:
    # tls /etc/ssl/amrita/att.amrita.edu.crt /etc/ssl/amrita/att.amrita.edu.key

    # Proxy to Next.js Node Service
    reverse_proxy 127.0.0.1:3000

    # Compression
    encode gzip zstd

    # Security Headers
    header {
        Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "strict-origin-when-cross-origin"
        Permissions-Policy "camera=(), microphone=(), geolocation=()"
    }
}

# 2. Backend API
att-api.amrita.edu {
    # Proxy to FastAPI Service
    reverse_proxy 127.0.0.1:8000 {
        header_up Host {host}
        header_up X-Real-IP {remote}
        header_up X-Forwarded-For {remote}
        header_up X-Forwarded-Proto {scheme}
    }

    encode gzip zstd

    header {
        Strict-Transport-Security "max-age=31536000; includeSubDomains"
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
    }
}
```

### 3.2 Alternate Nginx Configuration (`nginx.conf`)
If the campus server utilizes Nginx:
```nginx
server {
    listen 80;
    server_name att.amrita.edu att-api.amrita.edu;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name att.amrita.edu;
    ssl_certificate /etc/ssl/certs/att.amrita.edu.crt;
    ssl_certificate_key /etc/ssl/private/att.amrita.edu.key;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

server {
    listen 443 ssl http2;
    server_name att-api.amrita.edu;
    ssl_certificate /etc/ssl/certs/att-api.amrita.edu.crt;
    ssl_certificate_key /etc/ssl/private/att-api.amrita.edu.key;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 4. Post-DNS Activation Verification Protocol

Once Campus IT creates the DNS records:
1. Verify DNS resolution: `nslookup att.amrita.edu` (must return the campus server IP).
2. Start Caddy reverse proxy: `caddy run --config Caddyfile`.
3. Verify HTTPS certificate handshake: `curl.exe -Iv https://att.amrita.edu`.
4. Verify backend health endpoint over HTTPS: `curl.exe -i https://att-api.amrita.edu/health`.
