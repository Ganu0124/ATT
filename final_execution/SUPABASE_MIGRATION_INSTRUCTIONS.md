# ATT 2.0: SUPABASE POSTGRESQL RLS MIGRATION INSTRUCTIONS
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `SUPABASE_MIGRATION_INSTRUCTIONS.md`  
**Target Host:** `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq`  
**Target Database:** PostgreSQL 15 (Supabase Managed Cloud)  
**Designated Operator:** Institutional Database Administrator (DBA)  
**Date:** November 2026  

---

## 1. PURPOSE & OPERATIONAL SAFETY

This instruction guide details the exact procedure for the campus Database Administrator to apply the reviewed least-privilege Row Level Security (RLS) policies to the remote Supabase database.

### Operational Safety Features of the Migration:
- **Idempotency:** Uses `DROP POLICY IF EXISTS` before `CREATE POLICY`, allowing safe re-execution.
- **Zero Schema Destruction:** Does not drop or recreate tables, preserving existing records.
- **Zero Downtime:** Executes in a single transactional block (`BEGIN ... COMMIT`).

---

## 2. STEP-BY-STEP EXECUTION PROCEDURE (FOR DBA)

### Step 1: Open Supabase Cloud Management Console
1. Navigate to: `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq`.
2. Authenticate using authorized university DBA credentials.

### Step 2: Access the SQL Editor
1. In the left navigation menu, click **SQL Editor**.
2. Click **+ New query**.

### Step 3: Load Migration SQL Script
1. Open the file `D:\ATT\ATT_SUPABASE_MIGRATION.sql` (or `D:\ATT\final_completion\21_DEPLOYMENT_AND_HANDOVER\ATT_SUPABASE_MIGRATION.sql`).
2. Copy the entire script and paste it into the Supabase SQL Editor.

### Step 4: Execute Transaction
1. Click **Run** (or press `Ctrl+Enter`).
2. Confirm the execution output: `Success. No rows returned`.

---

## 3. POST-MIGRATION VERIFICATION PROCEDURE

Immediately following script execution, run the following command from the workspace terminal:

```powershell
python scripts/test_live_supabase_rest.py
```

### Expected Successful Output:
```
--- Testing: 2. Anonymous Role on Public Metadata (/departments) ---
Target: /rest/v1/departments?select=id,name&limit=2
Status Code: 200
Response: [{"id": "...", "name": "..."}, ...]

--- Testing: 3. Anonymous Role on Sensitive Audit Logs (/audit_logs) ---
Target: /rest/v1/audit_logs?select=id&limit=1
Status Code: 403 (or 200 with empty array [])
```

Upon confirming `HTTP 200 OK` on `/departments`, notify the release coordinator that blocker `BLK-01` is resolved.
