import unittest
from datetime import datetime, timezone

import jwt
from pydantic import ValidationError

from app.core.config import Settings, settings
from app.core.security import ALGORITHM, create_access_token


class SecurityTest(unittest.TestCase):
    def test_jwt_claims(self) -> None:
        token = create_access_token({"sub": "25ef90c1-b58a-415a-97be-7e314dabe659"})
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM],
                             options={"require": ["exp", "sub"]})
        self.assertGreater(payload["exp"], datetime.now(timezone.utc).timestamp())

    def test_short_secret_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            Settings(SECRET_KEY="short")
