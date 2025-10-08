from typing import Dict, List, Tuple
from google import genai
from app.settings import settings

_client = genai.Client()


class LLMService:
    def __init__(self):
        self.client = _client
        self.model = settings.LLM_MODEL

    def classify_intent(self, message: str) -> Tuple[str, float]:
        prompt = f"""Return JSON only.
Classify intent as one of ["purchase","booking","info"] and include confidence (0-1).
message: {message}
json keys: intent, confidence"""
        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        data = resp.json or {}
        return (data.get("intent", "info"), float(data.get("confidence", 0.6)))

    def extract_lead_slots(self, message: str, known: Dict) -> Dict:
        prompt = f"""Extract fields present in message. Do not invent.
Possible keys: products(list), reason, budget_text, contact{{name,email,phone}}.
message: {message}
known: {known}
Return JSON with any keys you can fill."""
        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        return resp.json or {}

    def compose_answer(self, question: str, contexts: List[str]) -> str:
        system = "Answer ONLY from context. If missing, say: 'I don't have that info yet.' Cite [CTX i]."
        joined = "\n\n".join([f"[CTX {i+1}]\n{c}" for i, c in enumerate(contexts)])
        prompt = f"{system}\n\n{joined}\n\nQuestion: {question}\nAnswer:"
        resp = self.client.models.generate_content(model=self.model, contents=prompt)
        return resp.text.strip() if getattr(resp, "text", None) else "I don't have that info yet."
