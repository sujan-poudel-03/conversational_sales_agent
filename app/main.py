from fastapi import FastAPI
from app.settings import settings
from app.routers import auth, ingest, chat, appointments, oauth_google

app = FastAPI(title="Multi-tenant Conversational Sales Agent")

app.include_router(auth.router)
app.include_router(ingest.router)
app.include_router(chat.router)
app.include_router(appointments.router)
app.include_router(oauth_google.router)


@app.get("/")
def root():
    return {"status": "ok", "env": settings.APP_ENV}
