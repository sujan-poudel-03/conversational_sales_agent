from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel
from app.services.auth_services import AuthServices
from app.services.appointments import AppointmentService

router = APIRouter(prefix="/api", tags=["appointments"])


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


class BookBody(BaseModel):
    customer_name: str
    customer_email: str
    start: str
    end: str
    tz: str


@router.post("/appointments")
def book(b: BookBody, ctx=Depends(tenant)):
    return AppointmentService(ctx).book(b)


@router.patch("/appointments/{appt_id}")
def reschedule(appt_id: str, b: BookBody, ctx=Depends(tenant)):
    return AppointmentService(ctx).reschedule(appt_id, b)


@router.delete("/appointments/{appt_id}")
def cancel(appt_id: str, ctx=Depends(tenant)):
    return AppointmentService(ctx).cancel(appt_id)
