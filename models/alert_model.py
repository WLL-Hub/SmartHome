from datetime import datetime


class Alert:

    def __init__(self, alert_id, message, severity="warning"):
        self.alert_id = alert_id
        self.message = message
        self.severity = severity
        self.timestamp = datetime.now()
        self.is_read = False

    def mark_as_read(self):
        self.is_read = True

    def get_details(self):
        return {
            "id": self.alert_id,
            "message": self.message,
            "severity": self.severity,
            "timestamp": self.timestamp.isoformat(),
            "is_read": self.is_read
        }