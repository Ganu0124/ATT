"""
Audit Test Database Connection
Executes check_db_connection() with backend/.env properly loaded.
"""
import asyncio
import os
import sys
from pathlib import Path

# Change cwd to backend directory so pydantic loads backend/.env
os.chdir("D:/ATT/backend")
sys.path.insert(0, "D:/ATT/backend")

from app.core.config import settings
from app.core.database import check_db_connection, engine
from app.core.supabase_client import get_rest_client

async def main():
    print("=== AUDIT DATABASE CONNECTION TEST (WITH BACKEND/.ENV) ===")
    print(f"SUPABASE_URL: {settings.SUPABASE_URL}")
    print(f"SUPABASE_SERVICE_ROLE_KEY format: {settings.SUPABASE_SERVICE_ROLE_KEY[:12]}...")
    print(f"DATABASE_URL host: {settings.DATABASE_URL.split('@')[-1] if '@' in settings.DATABASE_URL else 'EMPTY'}")
    
    # 1. Test check_db_connection
    print("\n--- Testing check_db_connection() ---")
    try:
        res = await asyncio.wait_for(check_db_connection(), timeout=10.0)
        print(f"Result: {res}")
    except asyncio.TimeoutError:
        print("check_db_connection() TIMED OUT (likely firewall blocking or SSL timeout on port 5432)")
    except Exception as e:
        print(f"Exception in check_db_connection(): {e}")

    # 2. Test REST client directly
    print("\n--- Testing Supabase REST Client ---")
    try:
        rest = get_rest_client()
        health = await asyncio.wait_for(rest.health(), timeout=10.0)
        print(f"REST Health: {health}")
    except asyncio.TimeoutError:
        print("REST client TIMED OUT")
    except Exception as e:
        print(f"Exception in REST client health: {e}")

    # 3. Test direct asyncpg connection
    print("\n--- Testing Direct SQLAlchemy Engine Connection ---")
    try:
        from sqlalchemy import text
        async with asyncio.timeout(10.0):
            async with engine.connect() as conn:
                val = (await conn.execute(text("SELECT 1"))).scalar()
                print(f"Direct connection SELECT 1: {val}")
    except asyncio.TimeoutError:
        print("Direct connection TIMED OUT (port 5432 likely blocked by network/firewall)")
    except Exception as e:
        print(f"Direct connection error: {e}")

if __name__ == "__main__":
    asyncio.run(main())
