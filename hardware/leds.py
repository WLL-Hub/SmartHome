class LEDController:

    def __init__(
        self,
        mqtt_client
    ):
        self.mqtt = mqtt_client

    def initialize(self):
        return True

    def turn_on(
        self,
        light_id
    ):
        self.mqtt.publish_led(
            "ON"
        )

    def turn_off(
        self,
        light_id
    ):
        self.mqtt.publish_led(
            "OFF"
        )

    def set_color(
        self,
        light_id,
        color
    ):

        color = color.lower()

        mapping = {
            "#ff0000": "RED",
            "#00ff00": "GREEN",
            "#0000ff": "BLUE",
        }

        if color in mapping:

            self.mqtt.publish_led(
                mapping[color]
            )

        else:

            self.mqtt.publish_led(
                "ON"
            )

    def set_brightness(
        self,
        light_id,
        brightness
    ):
        pass

    def run_animation(
        self,
        light_id,
        animation
    ):

        animation = animation.lower()

        if animation == "regenbogen":

            self.mqtt.publish_led(
                "AUTO"
            )

        elif animation == "blinken":

            self.mqtt.publish_led(
                "TEST"
            )

        elif animation == "keine":

            self.mqtt.publish_led(
                "OFF"
            )

        elif animation == "pulsieren":

            self.mqtt.publish_led(
                "TEST"
            )

    def get_state(
        self,
        light_id
    ):
        return {}
