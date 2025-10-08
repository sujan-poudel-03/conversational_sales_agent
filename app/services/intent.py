from app.services.llm import LLMService


class IntentDetection:
    def __init__(self):
        self.llm = LLMService()

    def detect(self, message: str) -> str:
        intent, conf = self.llm.classify_intent(message)
        return intent if conf >= 0.5 else intent  # simple MVP
