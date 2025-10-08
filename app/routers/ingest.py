from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from app.services.ingestion import IngestionService
from app.services.auth_services import AuthServices

router = APIRouter(prefix="/api", tags=["ingestion"])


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


class IngestBody(BaseModel):
    path: str


@router.post("/ingest")
def ingest(b: IngestBody, ctx=Depends(tenant)):
    svc = IngestionService(ctx)
    return svc.run(b.path)
