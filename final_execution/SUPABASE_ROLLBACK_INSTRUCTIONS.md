# ATT 2.0: SUPABASE RLS ROLLBACK INSTRUCTIONS
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `SUPABASE_ROLLBACK_INSTRUCTIONS.md`  
**Target Host:** `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq`  
**Designated Operator:** Institutional Database Administrator (DBA)  
**Date:** November 2026  

---

## 1. PURPOSE & ROLLBACK SCOPE

If an operational anomaly or unexpected access failure occurs following the execution of `ATT_SUPABASE_MIGRATION.sql`, this rollback procedure restores the database to its previous restrictive baseline state.

### Non-Destructive Guarantee:
- Drops the created permissive policies and selective grants.
- **Never drops tables, triggers, indexes, or primary/foreign key constraints.**
- Preserves all existing academic and user data intact.

---

## 2. ROLLBACK EXECUTION PROCEDURE (FOR DBA)

### Step 1: Open Supabase Cloud SQL Editor
1. Log in to `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/sql`.
2. Click **+ New query**.

### Step 2: Load Rollback SQL Script
1. Open `D:\ATT\ATT_SUPABASE_ROLLBACK.sql` (or `D:\ATT\final_completion\21_DEPLOYMENT_AND_HANDOVER\ATT_SUPABASE_ROLLBACK.sql`).
2. Copy and paste the complete script into the editor.

### Step 3: Execute Transaction
1. Click **Run**.
2. Confirm the execution output: `Success. No rows returned`.

---

## 3. POST-ROLLBACK VERIFICATION

Execute the verification probe from the workspace terminal:
```powershell
python scripts/test_live_supabase_rest.py
```
- **Expected Result:** `GET /departments` returns `HTTP 403 Forbidden` (`code 42501`), confirming that public access is revoked and the baseline restrictive security state is restored.
