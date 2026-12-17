# Hier kommen die automatischen Abläufe hinein.

import logging

from config import Config


logger = logging.getLogger(__name__)


class AutomationService:

    APPROACH_DISTANCE_CM = 50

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
        self.active_warnings = set()

    def _get_sensor_value(self, sensor_type):

        values = self.sensor_service.get_sensor_values()
        sensor = values.get(sensor_type)

        if not sensor:
            return None

        return sensor.get("value")

    def _update_warning(self, warning_key, condition, message):

        if condition:

            if warning_key not in self.active_warnings:

                self.notification_service.create_notification(
                    message
                )

                self.active_warnings.add(warning_key)

        else:
            self.active_warnings.discard(warning_key)

    def check_humidity(self):

        humidity = self._get_sensor_value("humidity")

        if humidity is None:
            return

        self._update_warning(
            "humidity",
            humidity > Config.HUMIDITY_LIMIT,
            "Luftfeuchtigkeit erhöht!"
        )

    def check_rain(self):

        rain = self._get_sensor_value("rain")

        if rain is None:
            return

        self._update_warning(
            "rain",
            bool(rain),
            "Regen erkannt!"
        )

    def check_air_quality(self):

        air = self._get_sensor_value("air_quality")

        if air is None:
            return

        self._update_warning(
            "air_quality",
            air > Config.CO2_LIMIT,
            "Schlechte Luftqualität! Bitte lüften."
        )

    def check_approach(self):

        distance = self._get_sensor_value("distance")

        if distance is None:
            return

        approaching = distance < self.APPROACH_DISTANCE_CM

        if approaching and "approach" not in self.active_warnings:

            triggered = self.camera_service.handle_motion_event(
                True
            )

            if triggered:

                self.notification_service.create_notification(
                    "Annäherung erkannt! Kamera aktiviert."
                )

                self.active_warnings.add("approach")

        elif not approaching:
            self.active_warnings.discard("approach")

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
        self.enabled = bool(status)
