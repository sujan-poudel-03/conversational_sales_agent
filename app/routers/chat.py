from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from app.services.auth_services import AuthServices
from app.services.chat import ChatService

router = APIRouter(prefix="/api", tags=["chat"])


def tenant(dep_auth: str = Header(alias="Authorization")):
    try:
        scheme, token = dep_auth.split()
        assert scheme.lower() == "bearer"
        claims = AuthServices.verify_token(token)
        return {
            "org_id": claims["org_id"],
            "branch_id": claims["branch_id"],
            "user_id": claims["sub"],
            "email": claims["email"],
        }
    except Exception:
        raise HTTPException(401, "Invalid token")


class ChatBody(BaseModel):
    message: str
    conversation_id: str | None = None


@router.post("/chat")
def chat(b: ChatBody, ctx=Depends(tenant)):
    svc = ChatService(ctx)
    return svc.handle_message(b.message, b.conversation_id)
