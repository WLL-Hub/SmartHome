# Hier kommen die automatischen Abläufe hinein.

class AutomationService:

    def __init__(
        self,
        sensor_service,
        lighting_service,
        camera_service,
        notification_service
    ):
        self.sensor_service = sensor_service
        self.lighting_service = lighting_service
        self.camera_service = camera_service
        self.notification_service = notification_service

        self.enabled = True

    def check_humidity(self):

        values = self.sensor_service.get_sensor_values()
        humidity = values.get("humidity")

        if humidity and humidity["value"] > 70:
            self.notification_service.create_notification(
                "Luftfeuchtigkeit erhöht!"
            )

    def check_rain(self):

        values = self.sensor_service.get_sensor_values()
        rain = values.get("rain")

        if rain and rain["value"]:
            self.notification_service.create_notification(
                "Regen erkannt!"
            )

    def check_air_quality(self):

        values = self.sensor_service.get_sensor_values()
        air = values.get("air_quality")

        if air and air["value"] > 1000:
            self.notification_service.create_notification(
                "Schlechte Luftqualität! Bitte lüften."
            )

    def check_approach(self):

        values = self.sensor_service.get_sensor_values()
        distance = values.get("distance")

        if distance and distance["value"] < 50:

            triggered = self.camera_service.handle_motion_event(True)

            if triggered:
                self.notification_service.create_notification(
                    "Annäherung erkannt! Kamera aktiviert."
                )

    def execute_automation(self):

        if not self.enabled:
            return

        self.check_humidity()
        self.check_rain()
        self.check_air_quality()
        self.check_approach()

    def run_automations(self):
        self.execute_automation()

    def set_enabled(self, status):
        self.enabled = status