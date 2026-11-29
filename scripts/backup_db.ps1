# ==============================================================================
# ATT 2.0: Automated Database Backup Script (PowerShell / Windows)
# Institution: Amrita Vishwa Vidyapeetham, Mysuru Campus
# Location: D:\ATT\scripts\backup_db.ps1
# ==============================================================================

param(
    [string]$BackupDir = "D:\ATT\backups",
    [int]$RetentionDays = 30
)

$ErrorActionPreference = "Stop"
$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"

Write-Host "=========================================================="
Write-Host "ATT 2.0 DATABASE BACKUP UTILITY"
Write-Host "Timestamp: $Timestamp"
Write-Host "Target Directory: $BackupDir"
Write-Host "=========================================================="

# 1. Ensure backup directory exists
if (-not (Test-Path -Path $BackupDir)) {
    New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
    Write-Host "[+] Created backup directory: $BackupDir"
}

$BackupCount = 0

# 2. Backup Local SQLite Database (att.db) if present
$SqliteFile = "D:\ATT\att.db"
if (Test-Path -Path $SqliteFile) {
    $SqliteBackupTarget = Join-Path $BackupDir "att_sqlite_$Timestamp.db"
    Copy-Item -Path $SqliteFile -Destination $SqliteBackupTarget -Force
    (Get-Item $SqliteBackupTarget).LastWriteTime = Get-Date
    $BackupCount++
    Write-Host "[+] Backed up SQLite database to: $SqliteBackupTarget"
}

# 3. Backup Master Seed SQL and CSV Dataset State
$SeedFile = "D:\ATT\scripts\supabase_import_all_data.sql"
if (Test-Path -Path $SeedFile) {
    $SeedBackupTarget = Join-Path $BackupDir "att_seed_$Timestamp.sql"
    Copy-Item -Path $SeedFile -Destination $SeedBackupTarget -Force
    (Get-Item $SeedBackupTarget).LastWriteTime = Get-Date
    $BackupCount++
    Write-Host "[+] Backed up Master SQL dataset to: $SeedBackupTarget"
}

# 4. If pg_dump is available and DATABASE_URL is set, run pg_dump
if ($env:DATABASE_URL -and (Get-Command pg_dump -ErrorAction SilentlyContinue)) {
    $PgBackupTarget = Join-Path $BackupDir "att_postgres_$Timestamp.dump"
    Write-Host "[*] Executing pg_dump for PostgreSQL database..."
    & pg_dump "$env:DATABASE_URL" -F c -b -f "$PgBackupTarget"
    if ($LASTEXITCODE -eq 0) {
        $BackupCount++
        Write-Host "[+] PostgreSQL dump saved to: $PgBackupTarget"
    } else {
        Write-Warning "[-] pg_dump failed with exit code $LASTEXITCODE"
    }
} else {
    Write-Host "[i] Remote PostgreSQL pg_dump skipped (either pg_dump CLI or DATABASE_URL not active in current session)"
}

# 5. Enforce Retention Policy (Prune backups older than $RetentionDays)
Write-Host "[*] Applying $RetentionDays-day retention policy..."
$CutoffDate = (Get-Date).AddDays(-$RetentionDays)
$PrunedFiles = Get-ChildItem -Path $BackupDir -File | Where-Object { $_.LastWriteTime -lt $CutoffDate }

foreach ($file in $PrunedFiles) {
    Remove-Item -Path $file.FullName -Force
    Write-Host "[-] Pruned expired backup: $($file.Name)"
}

Write-Host "=========================================================="
Write-Host "BACKUP COMPLETED SUCCESSFULLY ($BackupCount snapshot(s) created)"
Write-Host "=========================================================="
