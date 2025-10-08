from app.settings import settings


class EmailService:
    def send(self, to_email: str, subject: str, body: str):
        if settings.EMAIL_PROVIDER == "sendgrid":
            # TODO: send via SendGrid
            return True
        elif settings.EMAIL_PROVIDER == "ses":
            # TODO: send via SES
            return True
        return False
