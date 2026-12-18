# Dieser Service verbindet die Licht-Models mit dem LED-Controller.

import logging

from models.light_model import Light


logger = logging.getLogger(__name__)


class LightingService:

    LIGHT_ZONES = {
        "schlafzimmer": ("L001", "Schlafzimmer"),
        "wohnkueche": ("L002", "Wohnküche"),
        "dachterrasse": ("L003", "Dachterrasse"),
        "pavillon": ("L004", "Pavillon")
    }

    def __init__(self, led_controller):

        self.led_controller = led_controller

        self.lights = {
            zone: Light(light_id, name)
            for zone, (light_id, name)
            in self.LIGHT_ZONES.items()
        }

        self.led_controller.initialize()

    def _get_light(self, light_id):

        if light_id not in self.lights:
            raise ValueError(
                f"Unbekannte Lichtzone: {light_id}"
            )

        return self.lights[light_id]

    def _get_status_info(self, light_id):

        mqtt_client = self.led_controller.mqtt

        topic = f"haus/licht/{light_id}/state"

        return mqtt_client.get_status_info(topic)

    def _execute_for_zone(
        self,
        light_id,
        command,
        update_state
    ):

        if light_id == "alle":

            success = True

            for zone, light in self.lights.items():

                result = command(zone)

                if result:
                    update_state(light)
                else:
                    success = False

            return success

        light = self._get_light(light_id)

        success = command(light_id)

        if not success:
            return False

        update_state(light)

        return True

    def turn_on_light(self, light_id):

        return self._execute_for_zone(
            light_id,
            self.led_controller.turn_on,
            lambda light: light.turn_on()
        )

    def turn_off_light(self, light_id):

        return self._execute_for_zone(
            light_id,
            self.led_controller.turn_off,
            lambda light: light.turn_off()
        )

    def set_brightness(self, light_id, value):

        value = int(value)

        if not 0 <= value <= 100:
            raise ValueError(
                "Helligkeit muss zwischen 0 und 100 liegen."
            )

        return self._execute_for_zone(
            light_id,
            lambda zone: self.led_controller.set_brightness(
                zone,
                value
            ),
            lambda light: light.set_brightness(value)
        )

    def set_color(self, light_id, color):

        if not isinstance(color, str):
            raise ValueError(
                "Ungültiger Farbwert."
            )

        color = color.upper()

        if (
            len(color) != 7
            or not color.startswith("#")
            or any(
                char not in "0123456789ABCDEF"
                for char in color[1:]
            )
        ):
            raise ValueError(
                "Ungültiger HEX-Farbcode."
            )

        def update_color(light):

            light.set_color(color)
            light.turn_on()
            light.set_animation("statisch")

        return self._execute_for_zone(
            light_id,
            lambda zone: self.led_controller.set_color(
                zone,
                color
            ),
            update_color
        )

    def set_animation(self, light_id, animation):

        if not isinstance(animation, str):
            raise ValueError(
                "Ungültige Animation."
            )

        animation = animation.lower()

        def update_animation(light):

            light.set_animation(animation)

            if animation == "aus":
                light.turn_off()
            else:
                light.turn_on()

        return self._execute_for_zone(
            light_id,
            lambda zone: self.led_controller.run_animation(
                zone,
                animation
            ),
            update_animation
        )

    def sync_light_state(self, light_id):

        light = self._get_light(light_id)

        status_info = self._get_status_info(
            light_id
        )

        # Nur aktuelle, bestätigte MQTT-Meldungen
        # dürfen das lokale Light-Model überschreiben.
        if (
            status_info["fresh"]
            and not status_info["pending"]
        ):

            mqtt_state = self.led_controller.get_state(
                light_id
            )

            enabled = mqtt_state.get("an")

            if enabled is True:
                light.turn_on()

            elif enabled is False:
                light.turn_off()

            color = mqtt_state.get("farbe")

            if isinstance(color, str):

                try:
                    light.set_color(color)

                except ValueError:
                    logger.warning(
                        "Ungültige MQTT-Farbe für %s: %s",
                        light_id,
                        color
                    )

            brightness = mqtt_state.get("helligkeit")

            if isinstance(brightness, int) and not isinstance(
                brightness, bool
            ):
                if 0 <= brightness <= 100:
                    light.set_brightness(brightness)

            effect = mqtt_state.get("effekt")

            if isinstance(effect, str):
                light.set_animation(effect)

        status = light.get_status()

        # Zusätzliche Informationen für die Oberfläche
        status["connection_status"] = status_info["status"]
        status["status_fresh"] = status_info["fresh"]
        status["command_pending"] = status_info["pending"]
        status["status_retained"] = status_info["retained"]
        status["last_received"] = status_info["received_at"]
        status["last_device_time"] = status_info["device_time"]

        return status

    def get_light_status(self, light_id):

        if light_id == "alle":
            return self.get_all_lights()

        return self.sync_light_state(light_id)

    def get_all_lights(self):

        return {
            zone: self.sync_light_state(zone)
            for zone in self.lights
        }
