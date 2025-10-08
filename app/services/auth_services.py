import time
import jwt
from typing import Dict
from app.settings import settings


class AuthServices:
    @staticmethod
    def issue_token(email: str, user_id: str, org_id: str, branch_id: str) -> str:
        now = int(time.time())
        payload = {
            "sub": user_id,
            "email": email,
            "org_id": org_id,
            "branch_id": branch_id,
            "iat": now,
            "exp": now + settings.JWT_TTL_SECONDS,
            "iss": settings.JWT_ISS,
            "aud": settings.JWT_AUD,
        }
        return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    @staticmethod
    def verify_token(token: str) -> Dict:
        return jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
            audience=settings.JWT_AUD,
            issuer=settings.JWT_ISS,
        )
