# ATT 2.0: SUPABASE CLOUD CREDENTIAL ROTATION & GIT HISTORY CLEANUP
**Institution:** Amrita Vishwa Vidyapeetham, Mysuru Campus  
**Project:** Automatic Timetable Generator 2.0 (ATT 2.0)  
**Workspace:** `D:\ATT`  
**Document ID:** `CREDENTIAL_ROTATION_CHECKLIST.md`  
**Designated Authority:** Information Security Officer (CISO) & Database Administrator (DBA)  
**Date:** November 2026  

---

## 1. COMPROMISE ASSESSMENT (COMMIT `a3d890b`)

In commit `a3d890b`, literal keys and database connection strings for the Supabase instance `azoiygfwfipcyceyxgkq.supabase.co` were committed.

### Zero-Trust Compromise Principle
Under NIST SP 800-63B and OWASP standards, any credential committed to version control must be treated as permanently compromised until rotated in the upstream service.

---

## 2. CREDENTIAL ROTATION CHECKLIST (FOR AUTHORIZED CISO / DBA)

- [ ] **Step 1: Rotate API Keys in Supabase Console**
  - Navigate to `https://supabase.com/dashboard/project/azoiygfwfipcyceyxgkq/settings/api`.
  - Under **Project API keys**, click **Generate New Key** for `anon` (public).
  - Under **Project API keys**, click **Generate New Key** for `service_role` (secret).
- [ ] **Step 2: Reset PostgreSQL Master Password**
  - Navigate to **Project Settings -> Database**.
  - Under **Database password**, click **Reset Database Password** and generate a secure 32+ character passphrase.
- [ ] **Step 3: Update Local Environment File**
  - Open `D:\ATT\.env` and `D:\ATT\backend\.env`.
  - Replace the placeholder / old keys with the newly rotated values.
  - Verify that `git status` reports no untracked `.env` files.
- [ ] **Step 4: Execute Live Test**
  - Run `python scripts/test_live_supabase_rest.py` to confirm the application connects with the new credentials.

---

## 3. GIT HISTORY CLEANUP INSTRUCTIONS (PRIOR TO REMOTE PUSH)

Before configuring any remote origin (e.g., GitHub, GitLab), execute `git-filter-repo` to scrub historical references:

```powershell
# 1. Ensure git-filter-repo is installed
pip install git-filter-repo

# 2. Scrub .env references across all historical commits
git filter-repo --invert-paths --path .env --force
```

### Impact on Existing Clones:
- Rewriting Git history modifies all subsequent commit hashes.
- Collaborators must fetch a fresh clone of `release/att-2.0` rather than pulling into stale branches.
- Do not rewrite history without explicit approval from the Lead Architect and Security Officer.
