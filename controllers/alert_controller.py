class AlertController:

    def __init__(self, notification_service):
        self.notification_service = notification_service

    def get_alerts(self):
        return self.notification_service.get_notifications()

    def create_alert(self, message, severity="warning"):
        return self.notification_service.create_notification(
            message, severity
        )

    def mark_as_read(self, alert_id):
        return self.notification_service.mark_as_read(alert_id)

    def clear_alerts(self):
        self.notification_service.clear_notifications()