import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import Response

from app.modules.users import users_router, users_service
from app.modules.users.users_model import User


class RefreshFlowTests(unittest.TestCase):
    def test_refresh_returns_access_token_without_rotating_refresh_cookie(self) -> None:
        user = User(
            uid="user-1",
            email="user@example.com",
            role="tenant",
            status=True,
            password_hash="unused",
            token_version=0,
        )
        request = SimpleNamespace(cookies={"refresh_token": "current"})
        response = Response()

        with (
            patch.object(
                users_router,
                "decode_refresh_token",
                return_value={"sub": user.uid, "ver": user.token_version},
            ),
            patch.object(
                users_service,
                "get_user_by_uid",
                return_value=user,
            ),
            patch.object(
                users_service,
                "issue_access_token",
                return_value="new-access-token",
            ),
            patch.object(users_service, "issue_token_pair") as issue_token_pair,
        ):
            result = users_router.refresh(request, response, db=object())

        self.assertEqual(result.access_token, "new-access-token")
        self.assertEqual(result.user.uid, user.uid)
        self.assertFalse(response.headers.getlist("set-cookie"))
        issue_token_pair.assert_not_called()


if __name__ == "__main__":
    unittest.main()
