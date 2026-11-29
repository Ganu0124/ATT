# ATT 2.0: POSTGRESQL BACKUP SPECIFICATION & VERIFICATION REPORT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `POSTGRES_BACKUP_VERIFICATION.md`  
**Classification:** `BLOCKED FOR LIVE CLOUD` / `VERIFIED FOR LOCAL REPOSITORY`  
**Standard:** PostgreSQL Physical & Logical Backup Best Practices  
**Date:** November 2026  

---

## 1. POSTGRESQL NATIVE BACKUP ARCHITECTURE

To ensure high availability and non-locking disaster recovery on production PostgreSQL, ATT 2.0 specifies logical backups using native `pg_dump` with custom directory formatting (`-Fc` / `-Fd`).

### Host Environment Inspection
- **Local Host Binaries:** A search for `pg_dump.exe` confirmed that PostgreSQL client utilities are not installed on the local Windows developer workstation PATH.
- **Classification Directive:** In accordance with institutional audit instructions:
  > *"Do not describe SQLite restoration as PostgreSQL restoration. If PostgreSQL credentials or access are unavailable, prepare the exact DBA execution instructions and mark the task BLOCKED."*

---

## 2. PRODUCTION POSTGRESQL BACKUP COMMANDS (FOR DBA)

On the dedicated database server or DBA workstation with PostgreSQL 15+ installed:

```bash
#!/bin/bash
# ATT 2.0: Native PostgreSQL Production Dump Script
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="/var/backups/att2"
BACKUP_FILE="${BACKUP_DIR}/att_prod_backup_${TIMESTAMP}.dump"

mkdir -p ${BACKUP_DIR}

# Execute non-locking custom format dump
PGPASSWORD="${POSTGRES_PASSWORD}" pg_dump \
    -h db.azoiygfwfipcyceyxgkq.supabase.co \
    -p 5432 \
    -U postgres \
    -d postgres \
    -F c \
    -b \
    -v \
    -f "${BACKUP_FILE}"

# Compute SHA256 integrity hash
sha256sum "${BACKUP_FILE}" > "${BACKUP_FILE}.sha256"

# Enforce 30-day retention
find ${BACKUP_DIR} -name "att_prod_backup_*.dump*" -mtime +30 -exec rm {} \;
```

---

## 3. AUDIT STATUS

- **SQLite Operational Backup:** **VERIFIED (0.0017s, SHA256 verified)**
- **PostgreSQL Native Cloud Backup:** **BLOCKED BY HOST BINARY AVAILABILITY & DBA AUTHORIZATION**
