from fastapi import APIRouter
from pydantic import BaseModel
from app.services.auth_services import AuthServices

router = APIRouter(prefix="/auth", tags=["auth"])


class AuthBody(BaseModel):
    email: str
    user_id: str
    org_id: str
    branch_id: str


@router.post("/token")
def get_token(b: AuthBody):
    return {
        "access_token": AuthServices.issue_token(b.email, b.user_id, b.org_id, b.branch_id),
        "token_type": "bearer",
    }
