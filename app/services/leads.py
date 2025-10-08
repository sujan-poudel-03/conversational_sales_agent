import uuid
import time
from app.deps import mongo_db
from app.services.llm import LLMService

REQUIRED = ["products", "reason", "budget_text", "contact.name", "contact.email", "contact.phone"]


class LeadRepo:
    def __init__(self, ctx):
        self.ctx = ctx
        self._conv = None
        self._slots = {}
        self.llm = LLMService()

    def conversation_id(self):
        if not self._conv:
            self._conv = f"conv_{uuid.uuid4().hex[:8]}"
        return self._conv

    def ingest_user_message(self, user_msg: str):
        extracted = self.llm.extract_lead_slots(user_msg, self._slots) or {}
        # Merge shallow; handle nested contact
        for k, v in extracted.items():
            if k == "contact":
                self._slots.setdefault("contact", {})
                for ck, cv in (v or {}).items():
                    if cv and not self._slots["contact"].get(ck):
                        self._slots["contact"][ck] = cv
            else:
                if v and not self._slots.get(k):
                    self._slots[k] = v

    def missing_slots(self):
        existing = set()
        for k in ["products", "reason", "budget_text"]:
            if self._slots.get(k):
                existing.add(k)
        if self._slots.get("contact", {}).get("name"):
            existing.add("contact.name")
        if self._slots.get("contact", {}).get("email"):
            existing.add("contact.email")
        if self._slots.get("contact", {}).get("phone"):
            existing.add("contact.phone")
        return [k for k in REQUIRED if k not in existing]

    def next_question(self, missing: list[str]):
        field = missing[0]
        questions = {
            "products": "Which product(s) are you interested in?",
            "reason": "What’s the main reason you’re interested?",
            "budget_text": "Do you have a budget range in mind?",
            "contact.name": "May I have your full name?",
            "contact.email": "Your email?",
            "contact.phone": "And your phone number?",
        }
        return questions[field]

    def is_complete(self) -> bool:
        return len(self.missing_slots()) == 0

    def save(self) -> str:
        doc = {
            "org_id": self.ctx["org_id"],
            "branch_id": self.ctx["branch_id"],
            "captured_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "conversation_id": self.conversation_id(),
            "products": self._slots.get("products", []),
            "interest_reason": self._slots.get("reason"),
            "budget": {"text": self._slots.get("budget_text")},
            "contact": self._slots.get("contact", {}),
            "status": "new",
            "source": {"channel": "chat"},
        }
        res = mongo_db.leads.insert_one(doc)
        return str(res.inserted_id)
