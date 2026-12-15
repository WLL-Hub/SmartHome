# Dieser Service verbindet die Licht-Models mit dem LED-Controller.

import logging

from models.light_model import Light


logger = logging.getLogger(__name__)


class LightingService:

    def __init__(self, led_controller):

        self.led_controller = led_controller

        self.lights = {
            "living_room": Light("L001", "Wohnzimmer"),
            "bedroom": Light("L002", "Schlafzimmer"),
            "kitchen": Light("L003", "Küche")
        }

        self.led_controller.initialize()

    def turn_on_light(self, light_id):

        light = self.lights[light_id]

        success = self.led_controller.turn_on(light_id)

        if success:
            light.turn_on()

        return light.get_status()

    def turn_off_light(self, light_id):

        light = self.lights[light_id]

        success = self.led_controller.turn_off(light_id)

        if success:
            light.turn_off()

        return light.get_status()

    def set_brightness(self, light_id, value):

        light = self.lights[light_id]

        # Wert vor dem MQTT-Befehl validieren
        if not 0 <= value <= 100:
            raise ValueError(
                "Helligkeit muss zwischen 0 und 100 liegen."
            )

        success = self.led_controller.set_brightness(
            light_id,
            value
        )

        if success:
            light.set_brightness(value)

        return success

    def set_color(self, light_id, color):

        light = self.lights[light_id]

        # Farbwert validieren
        if not isinstance(color, str):
            raise ValueError("Ungültiger Farbwert.")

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

        success = self.led_controller.set_color(
            light_id,
            color
        )

        if success:
            light.set_color(color)
            light.turn_on()
            light.set_animation("Keine")

        return success

    def set_animation(self, light_id, animation):

        light = self.lights[light_id]

        success = self.led_controller.run_animation(
            light_id,
            animation
        )

        if success:

            light.set_animation(animation)

            if animation.lower() == "aus":
                light.turn_off()
            else:
                light.turn_on()

        return success

    def sync_light_state(self, light_id):

        light = self.lights[light_id]

        mqtt_state = self.led_controller.get_state(
            light_id
        )

        if not mqtt_state:
            return light.get_status()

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

        if isinstance(brightness, int):
            if 0 <= brightness <= 100:
                light.set_brightness(brightness)

        effect = mqtt_state.get("effekt")

        if isinstance(effect, str):
            light.set_animation(effect)

        return light.get_status()

    def get_light_status(self, light_id):

        return self.sync_light_state(light_id)

    def get_all_lights(self):

        return {
            light_id: self.sync_light_state(light_id)
            for light_id in self.lights
        }
