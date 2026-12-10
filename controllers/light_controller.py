class LightController:

    def __init__(self, lighting_service):
        self.lighting_service = lighting_service

    def turn_on(self, light_id):
        return self.lighting_service.turn_on_light(light_id)

    def turn_off(self, light_id):
        return self.lighting_service.turn_off_light(light_id)

    def set_color(self, light_id, color):
        return self.lighting_service.set_color(light_id, color)

    def set_brightness(self, light_id, value):
        return self.lighting_service.set_brightness(light_id, value)

    def set_animation(self, light_id, animation):
        return self.lighting_service.set_animation(light_id, animation)

    def get_status(self, light_id):
        return self.lighting_service.get_light_status(light_id)

    def get_all_lights(self):
        return self.lighting_service.get_all_lights()