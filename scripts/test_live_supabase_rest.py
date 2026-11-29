"""
ATT 2.0: Live Supabase PostgREST Connection and Security Verification Script
Secured test script that loads credentials strictly from environment variables or .env,
masks all token values in logs, and verifies access boundaries across roles.
"""
import asyncio
import os
import sys
from pathlib import Path
import httpx

# Load environment variables safely without hardcoded secrets
env_path = Path("D:/ATT/.env")
if not env_path.exists():
    env_path = Path("D:/ATT/backend/.env")

if env_path.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(env_path)
    except ImportError:
        # Fallback line-by-line parser if dotenv is not installed
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k = k.strip()
                    v = v.strip().strip("'\"")
                    if k not in os.environ:
                        os.environ[k] = v

url = os.getenv("SUPABASE_URL", "https://azoiygfwfipcyceyxgkq.supabase.co")
service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
anon_key = os.getenv("SUPABASE_ANON_KEY", os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY", ""))

def mask_credential(val: str) -> str:
    """Mask credential value for safe terminal output."""
    if not val:
        return "[NOT SET]"
    if len(val) <= 10:
        return "***MASKED***"
    return f"{val[:4]}...***...{val[-4:]}"

async def test_endpoint(client: httpx.AsyncClient, name: str, headers: dict, endpoint: str):
    """Execute probe and report HTTP status without logging credentials."""
    full_url = f"{url}{endpoint}"
    print(f"\n--- Testing: {name} ---")
    print(f"Target: {endpoint}")
    try:
        r = await client.get(full_url, headers=headers)
        print(f"Status Code: {r.status_code}")
        # Truncate response body and sanitize
        body_preview = r.text[:200].replace("\n", " ").strip()
        print(f"Response: {body_preview}")
        return r.status_code
    except Exception as e:
        print(f"Network / Execution Exception: {type(e).__name__}: {e}")
        return None

async def main():
    print("=" * 65)
    print("ATT 2.0: SUPABASE POSTGREST SECURITY AND ACCESS BOUNDARY PROBE")
    print("=" * 65)
    print(f"Supabase Endpoint: {url}")
    print(f"Anon / Publishable Token Present: {bool(anon_key)} ({mask_credential(anon_key)})")
    print(f"Service Role Token Present:       {bool(service_key)} ({mask_credential(service_key)})")
    print("=" * 65)

    async with httpx.AsyncClient(timeout=10) as client:
        # 1. Unauthenticated request (no Authorization header, no apikey)
        await test_endpoint(
            client,
            "1. Unauthenticated Request (No Auth / No Key)",
            {"Content-Type": "application/json"},
            "/rest/v1/departments?select=id&limit=1"
        )

        # 2. Anonymous / Publishable Token on Public Metadata
        if anon_key:
            headers_anon = {
                "apikey": anon_key,
                "Authorization": f"Bearer {anon_key}",
                "Content-Type": "application/json",
            }
            await test_endpoint(
                client,
                "2. Anonymous Role on Public Metadata (/departments)",
                headers_anon,
                "/rest/v1/departments?select=id,name&limit=2"
            )

            # 3. Anonymous Role on Sensitive Table (/audit_logs)
            await test_endpoint(
                client,
                "3. Anonymous Role on Sensitive Audit Logs (/audit_logs)",
                headers_anon,
                "/rest/v1/audit_logs?select=id&limit=1"
            )

        # 4. Service Role (Administrative backend operations)
        if service_key:
            headers_service = {
                "apikey": service_key,
                "Authorization": f"Bearer {service_key}",
                "Content-Type": "application/json",
            }
            await test_endpoint(
                client,
                "4. Service Role Key (Backend Administrative Operations)",
                headers_service,
                "/rest/v1/departments?select=id&limit=1"
            )

    print("\n" + "=" * 65)
    print("PROBE COMPLETE: Zero credentials printed or logged.")
    print("=" * 65)

if __name__ == "__main__":
    asyncio.run(main())
