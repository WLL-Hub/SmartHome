from models.alert_model import Alert


class NotificationService:

    def __init__(self):
        self.notifications = []
        self.next_id = 1

    def create_notification(self, message, severity="warning"):

        alert = Alert(
            self.next_id,
            message,
            severity
        )

        self.next_id += 1
        self.notifications.append(alert)

        return alert

    def send_notification(self, message):
        # Später externe Push-Benachrichtigung integrieren.
        return self.create_notification(message)

    def get_notifications(self):
        return [
            alert.get_details()
            for alert in self.notifications
        ]

    def mark_as_read(self, alert_id):

        for alert in self.notifications:
            if alert.alert_id == alert_id:
                alert.mark_as_read()
                return True

        return False

    def clear_notifications(self):
        self.notifications.clear()