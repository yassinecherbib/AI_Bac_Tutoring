"""
Security regression tests: log redaction, safe projections, fail-closed
startup validation, and ownership helpers.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from app import database
from app.config import settings
from app.database import (
    USER_SAFE_SELECT,
    SupabaseClient,
    SupabaseTable,
    validate_supabase_config,
)
from app.utils.auth import get_current_user
from app.utils.exceptions import NotFoundError
from app.utils.ownership import require_owner, resolve_submission_owner


class FakeChain:
    """Chainable fake for db.table(...).select(...).eq(...).execute()."""

    def __init__(self, data=None):
        self.data = data or []
        self.columns = None
        self.filters = []

    def select(self, columns, count=None):
        self.columns = columns
        return self

    def eq(self, _column, _value):
        return self

    def execute(self):
        if self.columns and isinstance(self.columns, str) and self.data:
            allowed = {
                col.strip() for col in self.columns.split(",") if col.strip()
            }
            rows = [
                {k: v for k, v in row.items() if k in allowed} for row in self.data
            ]
        else:
            rows = self.data
        return SimpleNamespace(data=rows, count=len(rows))


class FakeDb:
    def __init__(self, table_data):
        self._data = table_data
        self.last = None

    def table(self, _name):
        self.last = FakeChain(self._data)
        return self.last


class LogRedactionTests(unittest.TestCase):
    def test_error_logging_never_emits_headers_or_key(self):
        key = "FAKE_SERVICE_KEY_VALUE"
        table = SupabaseTable(
            "users",
            "https://example.supabase.co",
            {"apikey": key, "Authorization": f"Bearer {key}"},
        )
        resp = httpx.Response(
            500,
            request=httpx.Request("GET", "https://example.supabase.co/rest/v1/users"),
            json={"code": "42501", "message": "permission denied"},
        )
        with self.assertLogs("app.database", level="ERROR") as captured:
            with self.assertRaises(httpx.HTTPStatusError):
                table._build_response(resp, start_db=0.0)

        output = "\n".join(captured.output)
        self.assertNotIn(key, output)
        self.assertNotIn("apikey", output)
        self.assertNotIn("Authorization", output)
        self.assertIn("42501", output)


class SafeProjectionTests(unittest.IsolatedAsyncioTestCase):
    async def test_get_current_user_excludes_password_hash(self):
        stored_user = {
            "id": "u1",
            "email": "a@example.com",
            "password_hash": "should-never-be-selected",
            "full_name": "Student A",
            "role": "STUDENT",
            "preferred_lang": "FR",
            "created_at": "2026-01-01T00:00:00Z",
            "updated_at": "2026-01-01T00:00:00Z",
        }
        db = FakeDb([stored_user])

        from fastapi.security import HTTPAuthorizationCredentials

        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="tok")
        with patch(
            "app.utils.auth.decode_token",
            return_value={"type": "access", "sub": "u1"},
        ):
            current = await get_current_user(credentials=credentials, db=db)

        self.assertEqual(db.last.columns, USER_SAFE_SELECT)
        self.assertNotIn("password_hash", db.last.columns)
        self.assertNotIn("password_hash", current)

    def test_login_only_path_keeping_star_select(self):
        with open("app/routers/auth.py", encoding="utf-8") as fh:
            source = fh.read()
        select_star_calls = source.count('select("*")')
        self.assertEqual(select_star_calls, 1, "only login may select password_hash")


class FailClosedTests(unittest.TestCase):
    def test_missing_key_fails_closed(self):
        original = settings.SUPABASE_SERVICE_KEY
        settings.SUPABASE_SERVICE_KEY = ""
        try:
            with self.assertRaises(RuntimeError):
                validate_supabase_config()
        finally:
            settings.SUPABASE_SERVICE_KEY = original

    def test_supabase_anon_key_not_required(self):
        self.assertIsInstance(settings.SUPABASE_ANON_KEY, str)

    def test_singleton_uses_server_key_only(self):
        self.assertIsInstance(database.supabase, SupabaseClient)
        self.assertIn("apikey", database.supabase._headers)
        self.assertIn("Authorization", database.supabase._headers)


class OwnershipHelperTests(unittest.TestCase):
    def test_require_owner_denies_other_students(self):
        with self.assertRaises(NotFoundError):
            require_owner("student-a", {"id": "student-b"})

    def test_require_owner_allows_owner(self):
        require_owner("student-a", {"id": "student-a"})

    def test_resolve_submission_owner_returns_user_id(self):
        db = FakeDb([{"id": "s1", "user_id": "student-a"}])
        self.assertEqual(resolve_submission_owner(db, "s1"), "student-a")

    def test_resolve_submission_owner_missing_raises_404(self):
        db = FakeDb([])
        with self.assertRaises(NotFoundError):
            resolve_submission_owner(db, "missing")


if __name__ == "__main__":
    unittest.main()
