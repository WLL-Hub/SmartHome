import logging


logger = logging.getLogger(__name__)


class LEDController:

    # Effekte gemäß Smarthome-Norm v0.4
    EFFECT_MAPPING = {
        "keine": "statisch",
        "statisch": "statisch",
        "pulsieren": "pulsieren",
        "lauflicht": "lauflicht",
        "farbverlauf": "farbverlauf",
        "regenbogen": "regenbogen",
        "musik": "musik",
        "aus": "aus"
    }

    def __init__(self, mqtt_client):

        self.mqtt = mqtt_client
        self.initialized = False

    def initialize(self):

        self.initialized = True
        return True

    def _validate_zone(self, light_id):

        valid_zones = set(self.mqtt.LED_ZONES) | {"alle"}

        if light_id not in valid_zones:
            raise ValueError(
                f"Unbekannte LED-Zone: {light_id}"
            )

    def turn_on(self, light_id):

        self._validate_zone(light_id)

        return self.mqtt.publish_led_zone(
            zone=light_id,
            enabled=True
        )

    def turn_off(self, light_id):

        self._validate_zone(light_id)

        return self.mqtt.publish_led_zone(
            zone=light_id,
            enabled=False
        )

    def set_color(self, light_id, color):

        self._validate_zone(light_id)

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

        return self.mqtt.publish_led_zone(
            zone=light_id,
            enabled=True,
            color=color,
            effect="statisch"
        )

    def set_brightness(self, light_id, brightness):

        self._validate_zone(light_id)

        brightness = int(brightness)

        if not 0 <= brightness <= 100:
            raise ValueError(
                "Helligkeit muss zwischen 0 und 100 liegen."
            )

        return self.mqtt.publish_led_zone(
            zone=light_id,
            brightness=brightness
        )

    def run_animation(self, light_id, animation):

        self._validate_zone(light_id)

        if not isinstance(animation, str):
            raise ValueError(
                "Ungültige LED-Animation."
            )

        animation = animation.lower()

        if animation not in self.EFFECT_MAPPING:

            logger.warning(
                "Unbekannte LED-Animation: %s",
                animation
            )

            return False

        effect = self.EFFECT_MAPPING[animation]

        if effect == "aus":
            return self.turn_off(light_id)

        return self.mqtt.publish_led_zone(
            zone=light_id,
            enabled=True,
            effect=effect
        )

    def get_state(self, light_id):

        self._validate_zone(light_id)

        if light_id == "alle":

            return self.mqtt.get_all_led_states()

        return self.mqtt.get_led_state(
            light_id
        )
