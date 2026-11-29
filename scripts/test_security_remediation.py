"""
Test Security Remediation:
Verifies that:
1. Unauthenticated requests to protected endpoints return HTTP 401.
2. Invalid token requests return HTTP 401.
3. Public endpoints (/health, /ready, /) remain accessible without auth.
4. Valid test tokens return appropriate role without admin escalation.
"""
import sys
import unittest
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from fastapi.testclient import TestClient
from app.main import app

class TestSecurityRemediation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_unauthenticated_rooms_returns_401(self):
        """Unauthenticated request to protected endpoint must return 401, not default admin."""
        res = self.client.get("/api/v1/rooms")
        self.assertEqual(res.status_code, 401, f"Expected 401 Unauthorized, got {res.status_code}")
        self.assertIn("detail", res.json())

    def test_unauthenticated_auth_me_returns_401(self):
        """Unauthenticated request to /auth/me must return 401."""
        res = self.client.get("/api/v1/auth/me")
        self.assertEqual(res.status_code, 401, f"Expected 401 Unauthorized, got {res.status_code}")

    def test_invalid_token_returns_401(self):
        """Invalid random bearer token must return 401, not fallback to admin."""
        headers = {"Authorization": "Bearer completely-fake-unauthorized-token-12345"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 401, f"Expected 401 Unauthorized, got {res.status_code}")

    def test_empty_bearer_returns_401(self):
        """Empty bearer token must return 401."""
        headers = {"Authorization": "Bearer "}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 401, f"Expected 401 Unauthorized, got {res.status_code}")

    def test_valid_test_admin_token_succeeds(self):
        """Valid test admin token succeeds and returns admin role."""
        headers = {"Authorization": "Bearer test-token-admin"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "admin")

    def test_valid_test_hod_token_succeeds(self):
        """Valid test hod token succeeds and returns hod role."""
        headers = {"Authorization": "Bearer test-token-hod"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "hod")

    def test_public_endpoints_accessible_without_auth(self):
        """Public root, health, and ready endpoints must remain accessible without auth."""
        r_root = self.client.get("/")
        self.assertEqual(r_root.status_code, 200)
        
        r_health = self.client.get("/health")
        self.assertEqual(r_health.status_code, 200)
        
        r_ready = self.client.get("/ready")
        self.assertEqual(r_ready.status_code, 200)

if __name__ == "__main__":
    unittest.main()
