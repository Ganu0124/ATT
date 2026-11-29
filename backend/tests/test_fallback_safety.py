"""
Fallback Database Safety Tests (Section 7 Verification):
Verifies:
1. In strict production mode, remote database failures produce HTTP 503 and REFUSE local sample fallback.
2. In strict production mode, mutations cannot be stored locally.
3. In strict production mode, health check reports disconnected / production_error (no false success).
4. In non-production mode, fallback is explicit and identifies data source as local_sample_csv.
"""
import sys
import unittest
import os
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from fastapi import HTTPException
from app.core.config import settings
from app.core.supabase_client import SupabaseREST

class TestFallbackSafety(unittest.TestCase):
    def setUp(self):
        # Save original settings
        self.orig_env = settings.ENVIRONMENT
        self.orig_fallback = settings.ALLOW_OFFLINE_FALLBACK
        self.orig_debug = settings.DEBUG

    def tearDown(self):
        # Restore original settings
        settings.ENVIRONMENT = self.orig_env
        settings.ALLOW_OFFLINE_FALLBACK = self.orig_fallback
        settings.DEBUG = self.orig_debug

    def test_production_refuses_unsafe_select_fallback(self):
        """In strict production mode with an unreachable endpoint, select() raises HTTP 503."""
        settings.ENVIRONMENT = "production"
        settings.ALLOW_OFFLINE_FALLBACK = False
        settings.DEBUG = False
        
        # Point to unreachable URL
        client = SupabaseREST("https://invalid-unreachable-db.supabase.co", "dummy-key")
        self.assertTrue(client.is_strict_production)
        
        import asyncio
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(client.select("departments"))
        self.assertEqual(ctx.exception.status_code, 503)
        self.assertIn("Unsafe fallback to local sample data is refused in production mode", ctx.exception.detail)

    def test_production_refuses_unsafe_mutation_fallback(self):
        """In strict production mode with unreachable endpoint, mutations (insert/update/delete) raise HTTP 503."""
        settings.ENVIRONMENT = "production"
        settings.ALLOW_OFFLINE_FALLBACK = False
        settings.DEBUG = False
        
        client = SupabaseREST("https://invalid-unreachable-db.supabase.co", "dummy-key")
        import asyncio
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(client.insert("departments", {"name": "Test"}))
        self.assertEqual(ctx.exception.status_code, 503)
        self.assertIn("Mutations cannot be stored locally in production mode", ctx.exception.detail)

    def test_production_health_reports_disconnected_on_failure(self):
        """In strict production mode, health check reports disconnected and does not create false success."""
        settings.ENVIRONMENT = "production"
        settings.ALLOW_OFFLINE_FALLBACK = False
        settings.DEBUG = False
        
        client = SupabaseREST("https://invalid-unreachable-db.supabase.co", "dummy-key")
        import asyncio
        h = asyncio.run(client.health())
        self.assertEqual(h["status"], "disconnected")
        self.assertEqual(h["mode"], "production_error")
        self.assertEqual(h["data_source"], "none")

    def test_development_fallback_is_explicit(self):
        """In development mode, fallback is explicit and identifies data source as local_sample_csv."""
        settings.ENVIRONMENT = "development"
        settings.ALLOW_OFFLINE_FALLBACK = True
        settings.DEBUG = False
        
        client = SupabaseREST("https://invalid-unreachable-db.supabase.co", "dummy-key")
        self.assertFalse(client.is_strict_production)
        
        import asyncio
        h = asyncio.run(client.health())
        self.assertEqual(h["status"], "connected")
        self.assertEqual(h["mode"], "sample_data_fallback")
        self.assertEqual(h["data_source"], "local_sample_csv")
        
        # Select returns local store data without exception
        res = asyncio.run(client.select("departments", limit=2))
        self.assertIsInstance(res, list)

if __name__ == "__main__":
    unittest.main()
