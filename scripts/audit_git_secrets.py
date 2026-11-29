"""
Safe Git Secrets Scanner:
Inspects repository commit history and working tree for credential patterns.
Does NOT print secret values. Outputs only file/commit location, secret type, and remediation action.
"""
import subprocess
import re

def run_cmd(cmd):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return res.stdout.strip()

print("=== SAFE GIT SECRETS AUDIT ===")

# 1. Check current tracked files
tracked_env = run_cmd('git ls-files | Select-String "\\.env"')
print(f"Tracked .env files in Git index:\n{tracked_env}")

# 2. Check commit log for commits touching .env
log_env = run_cmd('git log --all --full-history -- "**.env*" --oneline')
print(f"\nCommits touching .env files:\n{log_env}")

# 3. Check for specific credential keywords in commit history
keywords = [
    "SUPABASE_SERVICE_ROLE_KEY",
    "sb_secret_",
    "sb_publishable_",
    "SECRET_KEY",
    "DATABASE_URL",
    "postgres:"
]

findings = []
for kw in keywords:
    commits = run_cmd(f'git log -S "{kw}" --oneline')
    if commits:
        for line in commits.splitlines():
            findings.append((kw, line))

print(f"\nFound {len(findings)} commits containing credential keywords:")
for kw, commit in findings:
    print(f"  [KEYWORD: {kw}] Commit: {commit}")

# 4. Check .gitignore coverage
gitignore_content = ""
with open(".gitignore", "r") as f:
    gitignore_content = f.read()

env_ignored = ".env" in gitignore_content and ".env.local" in gitignore_content
print(f"\nIs .env and .env.local in .gitignore? {env_ignored}")
