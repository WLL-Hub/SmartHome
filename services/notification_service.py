import logging

from models.alert_model import Alert
from config import Config


logger = logging.getLogger(__name__)


class NotificationService:

    def __init__(self, database=None):
        self.database = database
        self.notifications = []
        self.next_id = 1

    def create_notification(
        self,
        message,
        severity="warning"
    ):

        alert = Alert(
            self.next_id,
            message,
            severity
        )

        self.next_id += 1
        self.notifications.append(alert)

        return alert

    def send_notification(self, message):
        # Externe Push-Benachrichtigung später integrieren.
        return self.create_notification(message)

    def get_notifications(self):

        return [
            alert.get_details()
            for alert in self.notifications
        ]

    def get_database_alerts(self):

        if not Config.DB_ENABLED or self.database is None:
            return []

        try:
            return self.database.get_alerts()

        except Exception:
            logger.exception(
                "Datenbankalarme konnten nicht geladen werden."
            )
            return []

    def acknowledge_database_alert(
        self,
        alert_id,
        user_id
    ):

        if not Config.DB_ENABLED or self.database is None:
            return False

        if user_id is None:
            logger.warning(
                "Alarmquittierung ohne Benutzer-ID verweigert."
            )
            return False

        try:
            result = self.database.acknowledge_alert(
                alert_id,
                user_id
            )

            return result > 0

        except Exception:
            logger.exception(
                "Alarmquittierung fehlgeschlagen."
            )
            return False

    def mark_as_read(self, alert_id):

        for alert in self.notifications:

            if alert.alert_id == alert_id:
                alert.mark_as_read()
                return True

        return False

    def clear_notifications(self):
        self.notifications.clear()
