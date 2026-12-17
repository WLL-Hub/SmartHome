import json
import logging

from config import Config


logger = logging.getLogger(__name__)


class LightController:

    ALLOWED_ROLES = {"admin", "bewohner"}

    def __init__(
        self,
        lighting_service,
        database=None,
        user_context=None
    ):
        self.lighting_service = lighting_service
        self.database = database
        self.user_context = user_context or {}

    def set_user_context(self, user_id=None, role=None):
        self.user_context = {
            "user_id": user_id,
            "role": role
        }

    def can_control_lights(self):

        if not Config.DB_ENABLED:
            return True

        return (
            self.user_context.get("user_id") is not None
            and self.user_context.get("role") in self.ALLOWED_ROLES
        )

    def _execute_command(
        self,
        light_id,
        command,
        action
    ):

        if not self.can_control_lights():
            logger.warning(
                "Keine Berechtigung zur Lichtsteuerung."
            )
            return False

        result = action()

        if result is False:
            return False

        if Config.DB_ENABLED and self.database is not None:

            try:

                zone = self.lighting_service.led_controller.mqtt.LED_ZONES.get(
                    light_id
                )

                if zone is None:
                    logger.warning(
                        "Unbekannte Lichtzone: %s",
                        light_id
                    )
                    return result

                topic = f"haus/licht/{zone}/set"

                payload = json.dumps({
                    **command,
                    "quelle": "app"
                })

                self.database.log_switch_command(
                    self.user_context["user_id"],
                    topic,
                    payload
                )

            except Exception:

                logger.exception(
                    "Schaltbefehl konnte nicht "
                    "protokolliert werden."
                )

        return result

    def turn_on(self, light_id):

        return self._execute_command(
            light_id,
            {"an": True},
            lambda: self.lighting_service.turn_on_light(
                light_id
            )
        )

    def turn_off(self, light_id):

        return self._execute_command(
            light_id,
            {"an": False},
            lambda: self.lighting_service.turn_off_light(
                light_id
            )
        )

    def set_color(self, light_id, color):

        return self._execute_command(
            light_id,
            {
                "an": True,
                "farbe": color.upper(),
                "effekt": "statisch"
            },
            lambda: self.lighting_service.set_color(
                light_id,
                color
            )
        )

    def set_brightness(self, light_id, value):

        return self._execute_command(
            light_id,
            {"helligkeit": value},
            lambda: self.lighting_service.set_brightness(
                light_id,
                value
            )
        )

    def set_animation(self, light_id, animation):

        effect = animation.lower()

        if effect == "keine":
            effect = "statisch"

        return self._execute_command(
            light_id,
            {
                "an": effect != "aus",
                "effekt": effect
            },
            lambda: self.lighting_service.set_animation(
                light_id,
                animation
            )
        )

    def get_status(self, light_id):
        return self.lighting_service.get_light_status(
            light_id
        )

    def get_all_lights(self):
        return self.lighting_service.get_all_lights()
