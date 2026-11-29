# ATT 2.0: GIT REPOSITORY SECRET AUDIT & CREDENTIAL ROTATION PROTOCOL
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Workspace:** `D:\ATT`  
**Audit Date:** November 29, 2026  
**Auditor:** Information Security & DevSecOps Specialist  
**Standard:** NIST SP 800-57 (Cryptographic Key Management), OWASP Secrets Management  

---

## 1. Executive Summary

This report presents the findings of an independent static and historical audit of the Git version control repository located at `D:\ATT`. The audit evaluated current index tracking, `.gitignore` protections, commit tree history, and leaked credentials across all historical commits.

### Key Audit Findings:
1. **Current Index (Working Tree):** **CLEAN**. No `.env`, `.env.local`, or credential configuration files are tracked in the current Git HEAD.
2. **Git Ignore Configuration:** **VERIFIED**. Both `.env` and `.env.local` are explicitly ignored in [.gitignore](file:///D:/ATT/.gitignore).
3. **Historical Commit Exposure:** **CRITICAL FINDING**. Commit `a3d890b464e7650d2357cd9e091d0a36ef32f056` (committed on August 5, 2026) added `.env` containing live secrets into repository history:
   - `SUPABASE_SERVICE_ROLE_KEY`
   - `DATABASE_URL` (direct PostgreSQL connection string with password)
   - `SECRET_KEY` (FastAPI cryptographic JWT signing secret)
4. **Remote Replication Status:** **LOCAL ONLY**. `git remote -v` confirmed no remote origin is currently configured. The secrets have **not** been pushed to GitHub, GitLab, or any public hosting provider.
5. **Remediation Requirement:** Credentials must be rotated in the Supabase Cloud Console, and Git history must be cleansed using `git-filter-repo` before adding a remote repository.

---

## 2. Technical Audit Details

### 2.1 Git Working Tree & Index Audit
The audit inspected the Git index using `git ls-files`:
```powershell
git ls-files | Select-String "\.env"
```
**Result:** 0 matches found. No sensitive environment files exist in the current staging tree.

### 2.2 Ignore Pattern Audit (`.gitignore`)
The root [.gitignore](file:///D:/ATT/.gitignore) file was inspected:
- `.env` — PRESENT (Line 18)
- `.env.local` — PRESENT (Line 19)
- `*.env` — PRESENT (Line 20)
- `backups/` — PRESENT (Line 24)

### 2.3 Historical Log Audit
Execution of `audit_git_secrets.py` identified the following commit:

```
commit a3d890b464e7650d2357cd9e091d0a36ef32f056
Author: ATT System <att-system@college.edu>
Date:   Wed Aug 5 21:25:56 2026 +0530

    feat: complete AI-powered college timetable management system (FastAPI, Next.js 15, Supabase, Genetic Algorithm, CSP solver)
```

Diff analysis of commit `a3d890b` revealed that a 38-line `.env` file was committed directly into the repository root before `.gitignore` was enacted. The committed `.env` contained:
- `SUPABASE_SERVICE_ROLE_KEY` (Full administrative privilege token)
- `DATABASE_URL` (Direct database URI containing PostgreSQL superuser credentials)
- `SECRET_KEY` (HS256 JWT encryption secret)

---

## 3. Mandatory Credential Rotation Protocol

Because Git commits are immutable, deleting `.env` in a subsequent commit does **not** remove the secret from Git packfiles. Anyone cloning the repository can retrieve previous credentials via `git checkout a3d890b`.

The institutional administrator must execute the following rotation protocol before this repository is shared or pushed to an institutional remote:

### Step 1: Rotate Supabase Database Password
1. Navigate to: `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/settings/database`
2. Under **Database Password**, click **Reset Database Password**.
3. Generate a new high-entropy password (minimum 32 characters).
4. Update the local `.env` with the new `DATABASE_URL`.

### Step 2: Rotate Supabase Service Role and JWT Secret
1. Navigate to: `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/settings/api`
2. Under **Project API keys**, regenerate the `service_role` key.
3. Under **JWT Settings**, click **Generate new secret**.
4. Update `.env` and restart the backend service.

### Step 3: Generate New FastAPI Application Secret Key
1. Generate a new 64-character cryptographic key using Python:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
2. Update `SECRET_KEY` in `D:\ATT\.env`.

---

## 4. Git History Cleansing Protocol (Authorized Personnel Only)

To permanently purge commit `a3d890b`'s sensitive content from the repository packfiles prior to setting an upstream remote:

### Recommended Tool: `git-filter-repo` (Python)
1. Ensure `git-filter-repo` is installed:
   ```powershell
   pip install git-filter-repo
   ```
2. Create a clean backup of the entire directory before rewriting history:
   ```powershell
   Copy-Item -Path "D:\ATT" -Destination "D:\ATT_PRE_FILTER_BACKUP" -Recurse
   ```
3. Purge the `.env` file across all commits in history:
   ```powershell
   git filter-repo --path .env --invert-paths --force
   ```
4. Verify historical purge:
   ```powershell
   git log --all --full-history -- "**.env*"
   ```
   *(Expected output: No commits found).*

### Safety Boundary & Authorization Rule:
- **Blocker Status:** **BLOCKED BY EXTERNAL AUTHORIZATION**
- **Justification:** Git history rewrite modifies all downstream commit hashes and cannot be automated without explicit sign-off from the project repository administrator.
