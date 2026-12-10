# Dieser Service verbindet die Licht-Models mit dem LED-Controller.

from models.light_model import Light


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
        light.turn_on()
        self.led_controller.turn_on(light_id)
        return light.get_status()

    def turn_off_light(self, light_id):
        light = self.lights[light_id]
        light.turn_off()
        self.led_controller.turn_off(light_id)
        return light.get_status()

    def set_brightness(self, light_id, value):
        light = self.lights[light_id]
        light.set_brightness(value)
        self.led_controller.set_brightness(light_id, value)

    def set_color(self, light_id, color):
        light = self.lights[light_id]
        light.set_color(color)
        self.led_controller.set_color(light_id, color)

    def set_animation(self, light_id, animation):
        light = self.lights[light_id]
        light.set_animation(animation)
        self.led_controller.run_animation(light_id, animation)

    def get_light_status(self, light_id):
        return self.lights[light_id].get_status()

    def get_all_lights(self):
        return {
            key: light.get_status()
            for key, light in self.lights.items()
        }