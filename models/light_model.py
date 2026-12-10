# Verwaltet den Zustand einer einzelnen Leuchte.

class Light:

    def __init__(self, light_id, name):
        self.light_id = light_id
        self.name = name
        self.enabled = False
        self.brightness = 100
        self.color = "#FFFFFF"
        self.animation = None

    def turn_on(self):
        self.enabled = True

    def turn_off(self):
        self.enabled = False

    def set_brightness(self, value):
        if 0 <= value <= 100:
            self.brightness = value
        else:
            raise ValueError("Helligkeit muss zwischen 0 und 100 liegen.")

    def set_color(self, color):
        if isinstance(color, str) and len(color) == 7 and color.startswith("#"):
            self.color = color
        else:
            raise ValueError("Ungültiger HEX-Farbcode.")

    def set_animation(self, animation):
        self.animation = animation

    def get_status(self):
        return {
            "id": self.light_id,
            "name": self.name,
            "enabled": self.enabled,
            "brightness": self.brightness,
            "color": self.color,
            "animation": self.animation
        }