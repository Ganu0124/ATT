"""
Final Security Verification Test Suite:
Exhaustively tests all 12 mandatory security & RBAC scenarios from Section 2:
1. Request without an Authorization header (401).
2. Empty bearer token (401).
3. Invalid JWT (401).
4. Expired JWT (401).
5. Valid authenticated student (200).
6. Valid authenticated faculty (200).
7. Valid authenticated HOD (200).
8. Valid authenticated admin (200).
9. Student attempting admin operations (403).
10. Faculty attempting unauthorized timetable modifications (403).
11. Admin attempting super-admin-only operations (403).
12. Unauthenticated access to protected endpoints (401).
"""
import sys
import os
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

backend_path = Path("D:/ATT/backend")
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from fastapi.testclient import TestClient
from jose import jwt
from app.main import app
from app.core.config import settings
from app.core.security import create_access_token

class TestFinalSecurityVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig_fallback = getattr(settings, "ALLOW_OFFLINE_FALLBACK", False)
        cls.orig_env = getattr(settings, "ENVIRONMENT", "production")
        settings.ALLOW_OFFLINE_FALLBACK = True
        settings.ENVIRONMENT = "test"
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        settings.ALLOW_OFFLINE_FALLBACK = cls.orig_fallback
        settings.ENVIRONMENT = cls.orig_env

    # 1. Request without an Authorization header
    def test_01_request_without_auth_header_returns_401(self):
        """Request without Authorization header to protected endpoint returns HTTP 401."""
        res = self.client.get("/api/v1/auth/me")
        self.assertEqual(res.status_code, 401)
        self.assertIn("Authentication credentials were not provided", res.json()["detail"])

    # 2. Empty bearer token
    def test_02_empty_bearer_token_returns_401(self):
        """Empty bearer token returns HTTP 401."""
        headers = {"Authorization": "Bearer "}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 401)

    # 3. Invalid JWT
    def test_03_invalid_jwt_returns_401(self):
        """Malformed or signature-mismatched JWT returns HTTP 401."""
        invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.tampered_signature"
        headers = {"Authorization": f"Bearer {invalid_token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 401)
        self.assertIn("Invalid or expired authentication credentials", res.json()["detail"])

    # 4. Expired JWT
    def test_04_expired_jwt_returns_401(self):
        """Expired cryptographic JWT explicitly returns HTTP 401 Token has expired."""
        expired_payload = {
            "sub": "usr-test-expired",
            "role": "admin",
            "exp": int((datetime.now(timezone.utc) - timedelta(hours=1)).timestamp())
        }
        expired_token = jwt.encode(expired_payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        headers = {"Authorization": f"Bearer {expired_token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 401)
        self.assertIn("Token has expired", res.json()["detail"])

    # 5. Valid authenticated student
    def test_05_valid_authenticated_student_succeeds(self):
        """Valid authenticated student JWT successfully authenticates and returns student role."""
        token = create_access_token({"sub": "usr-student-001", "role": "student", "email": "student@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "student")

    # 6. Valid authenticated faculty
    def test_06_valid_authenticated_faculty_succeeds(self):
        """Valid authenticated faculty JWT successfully authenticates and returns faculty role."""
        token = create_access_token({"sub": "usr-faculty-001", "role": "faculty", "email": "faculty@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "faculty")

    # 7. Valid authenticated HOD
    def test_07_valid_authenticated_hod_succeeds(self):
        """Valid authenticated HOD JWT successfully authenticates and returns HOD role."""
        token = create_access_token({"sub": "usr-hod-001", "role": "hod", "email": "hod@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "hod")

    # 8. Valid authenticated admin
    def test_08_valid_authenticated_admin_succeeds(self):
        """Valid authenticated admin JWT successfully authenticates and returns admin role."""
        token = create_access_token({"sub": "usr-admin-001", "role": "admin", "email": "admin@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.get("/api/v1/auth/me", headers=headers)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["role"], "admin")

    # 9. Student attempting admin operations
    def test_09_student_attempting_admin_operations_forbidden(self):
        """Student attempting to trigger timetable generation receives HTTP 403 Forbidden."""
        token = create_access_token({"sub": "usr-student-001", "role": "student", "email": "student@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.post("/api/v1/timetable/generate", json={"academic_year": "2026-27", "semester": 1}, headers=headers)
        self.assertEqual(res.status_code, 403)
        self.assertIn("Insufficient permissions", res.json()["detail"])

    # 10. Faculty attempting unauthorized timetable modifications
    def test_10_faculty_attempting_timetable_modifications_forbidden(self):
        """Faculty attempting to move timetable entries or trigger repair receives HTTP 403 Forbidden."""
        token = create_access_token({"sub": "usr-faculty-001", "role": "faculty", "email": "faculty@amrita.edu"})
        headers = {"Authorization": f"Bearer {token}"}
        res = self.client.patch("/api/v1/timetable/entries/ent-test-01/move", json={"new_day": "tuesday", "new_time_slot_id": "slot-1"}, headers=headers)
        self.assertEqual(res.status_code, 403)
        self.assertIn("Insufficient permissions", res.json()["detail"])

    # 11. Admin attempting super-admin-only operations
    def test_11_admin_attempting_super_admin_operations(self):
        """Admin attempting super_admin-only operations receives HTTP 403 when gated by require_super_admin."""
        from app.core.security import require_super_admin
        from fastapi import APIRouter, Depends
        
        test_router = APIRouter()
        @test_router.get("/api/v1/test/super-admin-only")
        async def super_admin_endpoint(user: dict = Depends(require_super_admin)):
            return {"status": "ok"}
        
        # Mount test router temporarily
        app.include_router(test_router)
        
        # Test as admin -> 403
        admin_token = create_access_token({"sub": "usr-admin-001", "role": "admin", "email": "admin@amrita.edu"})
        res_admin = self.client.get("/api/v1/test/super-admin-only", headers={"Authorization": f"Bearer {admin_token}"})
        self.assertEqual(res_admin.status_code, 403)
        self.assertIn("Insufficient permissions", res_admin.json()["detail"])
        
        # Test as super_admin -> 200
        super_token = create_access_token({"sub": "usr-super-001", "role": "super_admin", "email": "super@amrita.edu"})
        res_super = self.client.get("/api/v1/test/super-admin-only", headers={"Authorization": f"Bearer {super_token}"})
        self.assertEqual(res_super.status_code, 200)

    # 12. Unauthenticated access to protected endpoints
    def test_12_unauthenticated_access_to_protected_endpoints_returns_401(self):
        """Protected operational endpoints (rooms, faculty, generate, repair) return 401 when accessed without auth."""
        protected_urls = [
            ("GET", "/api/v1/rooms"),
            ("GET", "/api/v1/faculty"),
            ("POST", "/api/v1/timetable/generate"),
            ("POST", "/api/v1/timetable/repair"),
            ("GET", "/api/v1/audit/logs"),
        ]
        for method, url in protected_urls:
            if method == "GET":
                res = self.client.get(url)
            else:
                res = self.client.post(url, json={})
            self.assertEqual(res.status_code, 401, f"URL {url} failed: expected 401, got {res.status_code}")

if __name__ == "__main__":
    unittest.main()

