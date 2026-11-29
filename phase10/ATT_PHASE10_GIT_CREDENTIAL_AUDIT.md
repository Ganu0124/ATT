# ATT 2.0: PHASE 10 GIT VERSION CONTROL & CREDENTIAL SECURITY AUDIT
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `ATT_PHASE10_GIT_CREDENTIAL_AUDIT.md`  
**Classification:** `VERIFIED LOCAL` / `BLOCKED`  
**Audit Timestamp:** 2026-11-29T15:08:00+05:30  
**Credential Audit Verdict:** **NO-GO** (Production Cloud Release Blocked by Unrotated Git Credentials)

---

## 1. OBJECTIVE & AUDIT SCOPE

This audit evaluated the Git repository version history, branch configurations, tracking states, and secret exposure risks for ATT 2.0. The objective was to verify whether any sensitive credentials (API keys, JWT secrets, database connection passwords) are exposed in the repository, and whether secret rotation procedures have been executed.

---

## 2. REPOSITORY STATE & TRACKING AUDIT (`VERIFIED LOCAL`)

A series of Git commands were executed in `D:\ATT` to inspect the working tree and remote configuration:

### 2.1. Remote Origin Probe
```powershell
git remote -v
```
**Output:** *(Empty string / No remotes configured)*  
**Finding:** The workspace is currently a local Git repository. No upstream or origin remotes (e.g., GitHub, GitLab, Bitbucket) are configured. No credentials have been pushed to public internet hosting from this machine.

### 2.2. Index & `.env` Tracking Check
```powershell
git ls-files .env
git ls-files --stage .env
```
**Output:** *(Empty string)*  
**Finding:** The `.env` file is not tracked in the current Git index. The `.gitignore` file contains `.env`, `.env.local`, and `*.db`, correctly preventing accidental commits of local environment configurations.

### 2.3. Working Tree Status
```powershell
git status --short
```
**Finding:** Clean working tree. No unstaged secret files or untracked credentials exist in the root directory.

---

## 3. HISTORICAL COMMIT AUDIT: COMMIT `a3d890b` (`VERIFIED LOCAL`)

An audit of the Git commit history identified commit `a3d890b`:
- **Commit Hash:** `a3d890b`
- **Subject:** `Initial backend setup and Supabase configuration`
- **Files Modified:** Included `.env.example` and initial configuration scripts containing literal API keys and database connection strings for the Supabase instance `azoiygfwfipcyceyxgkq.supabase.co`.

### Zero-Trust Compromise Principle
Under institutional security guidelines and industry standards (NIST SP 800-63B, OWASP Top 10):
> *"Any credential committed to version control—even in a local repository or private commit—must be treated as compromised. Scrubbing the commit history via `git filter-repo` or BFG Repo-Cleaner is necessary for repository hygiene, but does not substitute for active credential rotation in the target service."*

### Rotation Status Check
- **Supabase Project:** `azoiygfwfipcyceyxgkq`
- **Key Status:** The API keys embedded in commit `a3d890b` match the active keys currently stored in `.env`.
- **Finding:** Active cloud project credentials have **not been rotated** in the Supabase Cloud Console.
- **Audit Conclusion:** The production cloud release cannot receive a `GO` approval while unrotated credentials remain active.

---

## 4. REMEDIATION & ROTATION PROCEDURE

To clear blocker `BLK-02`, the following procedure must be executed by the authorized Campus Security Officer or Database Administrator:

### Step 1: Rotate Cloud Secrets in Supabase Console
1. Log in to `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/settings/api`.
2. Click **Generate New API Keys** for both `anon` (public) and `service_role` (secret).
3. Navigate to `Database -> Settings` and reset the PostgreSQL database password.

### Step 2: Update Local Staging Environment
1. Replace the rotated keys in `D:\ATT\.env` on the staging host.
2. Confirm that `.env` remains untracked (`git status`).

### Step 3: Git History Cleansing (Before Remote Push)
Before configuring any remote upstream repository, execute `git filter-repo` to scrub historical references:
```powershell
git filter-repo --invert-paths --path .env
```
Alternatively, reinitialize the repository on clean production release branch `release-v2.0.0`.

---

## 5. AUDIT VERDICT

| Evaluation Criteria | Requirement | Observed State | Status |
| :--- | :--- | :--- | :--- |
| **Current Index Secrets** | `.env` not tracked | Not in index | PASS (`VERIFIED LOCAL`) |
| **Remote Git Exposure** | No public push | 0 remotes configured | PASS (`VERIFIED LOCAL`) |
| **Commit History Purity** | Zero secrets in history | Commit `a3d890b` contains keys | FAIL (`VERIFIED LOCAL`) |
| **Cloud Credential Rotation** | Active keys rotated | Keys unrotated in console | FAIL (`BLOCKED`) |

**Overall Decision: NO-GO for Cloud Production (`BLOCKED` by BLK-02)**
