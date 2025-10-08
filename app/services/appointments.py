from app.services.calendar_oauth import CalendarService


class AppointmentService:
    def __init__(self, ctx):
        self.ctx = ctx

    def book(self, b):
        cal = CalendarService(self.ctx)
        event_id = cal.create_event(
            start_iso=b.start,
            end_iso=b.end,
            title=f"Appointment with {b.customer_name}",
            attendee_email=b.customer_email,
        )
        return {"appointment_id": event_id, "status": "confirmed"}

    def reschedule(self, appt_id, b):
        cal = CalendarService(self.ctx)
        cal.update_event(appt_id, start_iso=b.start, end_iso=b.end)
        return {"appointment_id": appt_id, "status": "rescheduled"}

    def cancel(self, appt_id):
        cal = CalendarService(self.ctx)
        cal.delete_event(appt_id)
        return {"appointment_id": appt_id, "status": "cancelled"}
