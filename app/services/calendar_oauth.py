from typing import Optional
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from app.deps import mongo_db


class CalendarService:
    def __init__(self, ctx):
        self.ctx = ctx

    def _load_credentials(self) -> tuple[Credentials, str]:
        doc = mongo_db.calendars.find_one({"_id": f"cal_{self.ctx['org_id']}__{self.ctx['branch_id']}"})
        if not doc:
            raise RuntimeError("Calendar not connected for this org/branch.")
        c = doc["creds"]
        creds = Credentials(
            token=c["access_token"],
            refresh_token=c.get("refresh_token"),
            token_uri=c["token_uri"],
            client_id=c["client_id"],
            client_secret=c["client_secret"],
            scopes=c["scopes"],
        )
        return creds, doc.get("calendar_id", "primary")

    def create_event(self, start_iso: str, end_iso: str, title: str, attendee_email: Optional[str] = None) -> str:
        creds, cal_id = self._load_credentials()
        svc = build("calendar", "v3", credentials=creds)
        ev = {
            "summary": title,
            "start": {"dateTime": start_iso},
            "end": {"dateTime": end_iso},
            "attendees": [{"email": attendee_email}] if attendee_email else [],
        }
        created = svc.events().insert(calendarId=cal_id, body=ev, sendUpdates="all").execute()
        return created["id"]

    def update_event(self, event_id: str, start_iso: str, end_iso: str) -> bool:
        creds, cal_id = self._load_credentials()
        svc = build("calendar", "v3", credentials=creds)
        ev = svc.events().get(calendarId=cal_id, eventId=event_id).execute()
        ev["start"]["dateTime"] = start_iso
        ev["end"]["dateTime"] = end_iso
        svc.events().update(calendarId=cal_id, eventId=event_id, body=ev, sendUpdates="all").execute()
        return True

    def delete_event(self, event_id: str) -> bool:
        creds, cal_id = self._load_credentials()
        svc = build("calendar", "v3", credentials=creds)
        svc.events().delete(calendarId=cal_id, eventId=event_id, sendUpdates="all").execute()
        return True
