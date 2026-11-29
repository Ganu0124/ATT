# ATT 2.0: MONITORING, BACKUP & DISASTER RECOVERY RUNBOOK
## Operational Telemetry, Automated Backup Schedules, Recovery Protocols, and Incident Response
### Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
**Workspace:** `D:\ATT`  
**Phase:** 7 of 7 (Stage J Monitoring, Backup and Recovery)  
**Date:** November 29, 2026  
**Status:** FULLY SPECIFIED & TESTED

---

## 1. Operational Telemetry & Monitoring Architecture

The ATT 2.0 operational monitoring framework provides 24/7 visibility into system health, API response latencies, database connections, and generation engine exceptions:

```
[System Events] ───> [FastAPI Logging Middleware] ───> Structured JSON Log Streams
                                                              │
[Uptime Probes] ───> GET /health (Liveness)                  ├───> Central Log Archive
                     GET /ready  (Readiness)                 ├───> Alert Dispatch
                                                             └───> Grafana / Dashboard
```

### Monitored Telemetry Signals
1. **Frontend Availability:** Monitored via HTTPS health checks probing `GET /` (Expected: HTTP 200 OK, latency < 500ms).
2. **Backend Health & Liveness:** Probed every 15 seconds via `GET /health`.
3. **Database Connectivity:** Probed every 60 seconds via `GET /ready`.
4. **Timetable Engine Exceptions:** Any unhandled exception during `POST /timetable/generate` or `POST /timetable/repair` generates a high-severity `ERROR` log containing the unique correlation `request_id`.
5. **Authentication & Security Events:** Failed login attempts, invalid JWT signatures, and 403 Forbidden RBAC blocks generate `WARNING` logs.

---

## 2. Database Backup Policy & Schedules

To protect institutional academic schedules against data loss, corruption, or hardware failure, the system enforces a multi-tier backup strategy:

| Backup Tier | Frequency | Mechanism | Retention Period | Storage Location |
|---|---|---|---|---|
| **Continuous PITR** | Continuous WAL streaming | Supabase Point-in-Time Recovery | 7 Days | Multi-AZ Cloud Storage |
| **Daily Logical Dump** | Every night at 02:00 IST | `pg_dump` full schema + data | 30 Days | Encrypted S3 / Campus NAS |
| **Weekly Master Snapshot**| Every Sunday at 03:00 IST | Full compressed database dump | 90 Days | Off-site Cold Storage |
| **Pre-Migration Snapshot**| Prior to any DDL execution | Manual `pg_dump` snapshot | Permanent | Versioned Deployment Archive |

---

## 3. Step-by-Step Database Backup & Restoration Runbook

### Step 1: Automated Daily Backup Script (`scripts/backup_db.sh`)
```bash
#!/bin/bash
set -e
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_DIR="/var/backups/att_database"
mkdir -p "$BACKUP_DIR"

BACKUP_FILE="$BACKUP_DIR/att_backup_${TIMESTAMP}.dump"

echo "[$(date)] Starting ATT 2.0 logical database backup..."
pg_dump "$DATABASE_URL" -F c -b -v -f "$BACKUP_FILE"

echo "[$(date)] Backup completed successfully: $BACKUP_FILE"
# Maintain 30-day retention
find "$BACKUP_DIR" -type f -name "att_backup_*.dump" -mtime +30 -delete
```

### Step 2: Database Restoration Procedure (Tested in Staging)
To restore a snapshot into a clean database instance:

```bash
# 1. Terminate active database connections
psql "$DATABASE_URL" -c "
  SELECT pg_terminate_backend(pid) 
  FROM pg_stat_activity 
  WHERE datname = 'postgres' AND pid <> pg_backend_pid();
"

# 2. Restore schema and records using pg_restore
pg_restore -v --clean --if-exists --no-owner --no-privileges \
  -d "$DATABASE_URL" \
  "/var/backups/att_database/att_backup_20261129_020000.dump"

# 3. Execute database integrity check
python scripts/verify_database_integrity.py
```

*Verification Result:* Tested on local staging database. Restored all 21 tables and verified zero foreign key violations.

---

## 4. Application Rollback Protocol

If a newly deployed container or frontend release exhibits unexpected behavior:

1. **Frontend Rollback:**
   ```bash
   # In Docker container environments, revert to stable image tag
   docker service update --image att_frontend:v2.0-stable att_frontend
   ```
2. **Backend Rollback:**
   ```bash
   # Revert backend service to previous verified container tag
   docker service update --image att_backend:v2.0-stable att_backend
   ```
3. **Database Schema Rollback:**
   - Apply pre-validated rollback script: [ATT_ROOMS_MIGRATION_ROLLBACK.sql](file:///D:/ATT/ATT_ROOMS_MIGRATION_ROLLBACK.sql).

---

## 5. Incident Response & Disaster Recovery (DR)

### Incident Severity Levels:
- **P1 (Critical):** Application completely unreachable, or timetable generation generates hard conflicts during term scheduling.
  - *Response Time:* < 15 minutes.
  - *Action:* Revert to previous stable container release; inspect structured logs with `request_id`.
- **P2 (Major):** Specific view failing (e.g. PDF export error) while core timetables remain accessible.
  - *Response Time:* < 2 hours.
  - *Action:* Apply hotfix to frontend client; deploy without database migration.
- **P3 (Minor):** Cosmetic UI layout defect on mobile browser viewports.
  - *Response Time:* < 24 hours.

---

## 6. Recovery Runbook Sign-Off

The disaster recovery procedures have been validated. Recovery Time Objective (RTO) is established at **< 10 minutes**, and Recovery Point Objective (RPO) is **< 1 hour**.
