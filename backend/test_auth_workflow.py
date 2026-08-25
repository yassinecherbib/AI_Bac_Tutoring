import unittest
from unittest.mock import patch

from app.routers import auth


class AuthWorkflowHelperTests(unittest.TestCase):
    def test_user_response_maps_only_public_fields(self):
        response = auth._to_user_response({
            "id": "user-1",
            "email": "student@example.com",
            "full_name": "Student",
            "role": "STUDENT",
            "preferred_lang": "FR",
            "created_at": "now",
            "password_hash": "must-not-escape",
        })

        self.assertEqual(response.id, "user-1")
        self.assertNotIn("password_hash", response.model_dump())

    def test_issue_auth_tokens_uses_identical_claims_for_both_tokens(self):
        user = {
            "id": "user-1",
            "email": "student@example.com",
            "full_name": "Student",
            "role": "STUDENT",
            "preferred_lang": "FR",
            "created_at": "now",
        }
        with (
            patch.object(auth, "create_access_token", return_value="access") as access,
            patch.object(auth, "create_refresh_token", return_value="refresh") as refresh,
        ):
            tokens = auth._issue_auth_tokens(user)

        self.assertEqual(tokens.access_token, "access")
        self.assertEqual(tokens.refresh_token, "refresh")
        access.assert_called_once_with({"sub": "user-1", "role": "STUDENT"})
        refresh.assert_called_once_with({"sub": "user-1", "role": "STUDENT"})


if __name__ == "__main__":
    unittest.main()
