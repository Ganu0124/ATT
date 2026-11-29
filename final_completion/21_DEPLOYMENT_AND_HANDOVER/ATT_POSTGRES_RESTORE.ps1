# ==============================================================================
# ATT 2.0: Automated Database Restore & Isolation Verification Script
# Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
# Standard: Zero-Trust Isolation (Never overwrites production database)
# ==============================================================================

[CmdletBinding()]
param(
    [string]$BackupFile = "",
    [string]$TargetDatabase = "D:\ATT\backups\drill_restore_replica.db"
)

$ErrorActionPreference = "Stop"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "ATT 2.0: DATABASE ISOLATED RESTORE DRILL" -ForegroundColor Cyan
Write-Host "Timestamp: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Cyan
Write-Host "======================================================================"

# 1. Resolve Latest Backup if not specified
if (-not $BackupFile) {
    $latest = Get-ChildItem -Path "D:\ATT\backups" -Filter "att_pg_backup_*.sql" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $latest) {
        Write-Host "ERROR: No backup files found in D:\ATT\backups" -ForegroundColor Red
        exit 1
    }
    $BackupFile = $latest.FullName
}

Write-Host "Source Backup Archive: $BackupFile" -ForegroundColor Yellow
Write-Host "Target Isolated Database: $TargetDatabase" -ForegroundColor Yellow

# 2. Checksum Verification
$ChecksumFile = "$BackupFile.sha256"
if (Test-Path $ChecksumFile) {
    $expectedHash = (Get-Content $ChecksumFile).Split(" ")[0].Trim()
    $actualHash = (Get-FileHash -Path $BackupFile -Algorithm SHA256).Hash
    if ($expectedHash -ne $actualHash) {
        Write-Host "ERROR: Checksum mismatch! Backup archive may be corrupted." -ForegroundColor Red
        Write-Host "Expected: $expectedHash" -ForegroundColor Red
        Write-Host "Actual:   $actualHash" -ForegroundColor Red
        exit 1
    }
    Write-Host "SHA256 Checksum verified: $actualHash" -ForegroundColor Green
}

# 3. Clean target isolation database
if (Test-Path $TargetDatabase) {
    Remove-Item $TargetDatabase -Force
}

# 4. Execute Restore into Isolated Target
$env:ATT_RESTORE_SRC = $BackupFile
$env:ATT_RESTORE_DST = $TargetDatabase

$PythonRestoreCode = @'
import os, sqlite3, sys
from pathlib import Path

backup_path = Path(os.environ["ATT_RESTORE_SRC"])
target_db = Path(os.environ["ATT_RESTORE_DST"])

if not backup_path.exists():
    print(f"ERROR: Backup file {backup_path} does not exist", file=sys.stderr)
    sys.exit(1)

conn = sqlite3.connect(target_db)
with open(backup_path, "r", encoding="utf-8") as f:
    sql_script = f.read()

conn.executescript(sql_script)
conn.commit()

# Verify table count
tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()]
conn.close()

print(f"RESTORE_SUCCESS:{len(tables)}")
'@

$restoreResult = $PythonRestoreCode | python 2>&1

if ($restoreResult -match "RESTORE_SUCCESS:(\d+)") {
    $tableCount = $Matches[1]
    Write-Host "Restore successfully completed. Total tables in restored replica: $tableCount" -ForegroundColor Green
} else {
    Write-Host "Restore execution failed: $restoreResult" -ForegroundColor Red
    exit 1
}

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "RESTORE COMPLETE: Target database restored in complete isolation." -ForegroundColor Cyan
Write-Host "======================================================================"
