from models.light_model import Light
from hardware.leds import LEDController
from services.lighting_service import LightingService


def test_light_turn_on():

    light = Light("L001", "Wohnzimmer")

    light.turn_on()

    assert light.enabled is True


def test_light_turn_off():

    light = Light("L001", "Wohnzimmer")

    light.turn_on()
    light.turn_off()

    assert light.enabled is False


def test_light_brightness():

    light = Light("L001", "Wohnzimmer")

    light.set_brightness(50)

    assert light.brightness == 50


def test_lighting_service():

    controller = LEDController()
    service = LightingService(controller)

    service.turn_on_light("living_room")

    status = service.get_light_status("living_room")

    assert status["enabled"] is True