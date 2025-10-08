from app.services.retriever import Retriever
from app.services.leads import LeadRepo
from app.services.intent import IntentDetection


class ChatService:
    def __init__(self, ctx):
        self.ctx = ctx
        self.retriever = Retriever(ctx)
        self.leads = LeadRepo(ctx)
        self.intent = IntentDetection()

    def handle_message(self, message: str, conversation_id: str | None):
        intent = self.intent.detect(message)

        if intent == "purchase":
            self.leads.ingest_user_message(message)
            if self.leads.is_complete():
                lead_id = self.leads.save()
                return {
                    "reply": "Thanks! I’ve logged your interest. Would you like to book a demo?",
                    "conversation_id": conversation_id or self.leads.conversation_id(),
                    "effects": {"lead_id": lead_id},
                }
            missing = self.leads.missing_slots()
            prompt = self.leads.next_question(missing)
            return {"reply": prompt, "conversation_id": conversation_id or self.leads.conversation_id()}

        if intent == "booking":
            return {
                "reply": "Sure—please share a date/time (ISO format with timezone). Or use the booking endpoint.",
                "conversation_id": conversation_id or "conv_booking",
            }

        # Info → RAG
        answer = self.retriever.answer(message)
        return {"reply": answer, "conversation_id": conversation_id or "conv_info"}
