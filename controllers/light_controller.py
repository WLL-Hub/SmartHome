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

    def _get_zones(self, light_id):

        zones = list(
            self.lighting_service.LIGHT_ZONES.keys()
        )

        if light_id == "alle":
            return zones

        if light_id not in zones:
            raise ValueError(
                f"Unbekannte Lichtzone: {light_id}"
            )

        return [light_id]

    def _log_command(
        self,
        zone,
        command
    ):

        if not Config.DB_ENABLED or self.database is None:
            return

        user_id = self.user_context.get("user_id")

        if user_id is None:
            return

        topic = f"haus/licht/{zone}/set"

        payload = json.dumps(
            {
                **command,
                "quelle": "app"
            },
            ensure_ascii=False
        )

        try:

            self.database.log_switch_command(
                user_id,
                topic,
                payload
            )

        except Exception:

            logger.exception(
                "Schaltbefehl für %s konnte "
                "nicht protokolliert werden.",
                zone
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

        zones = self._get_zones(light_id)

        if light_id == "alle":

            success = True

            for zone in zones:

                result = action(zone)

                if result:
                    self._log_command(
                        zone,
                        command
                    )
                else:
                    success = False

            return success

        zone = zones[0]

        result = action(zone)

        if result:
            self._log_command(
                zone,
                command
            )

        return bool(result)

    def turn_on(self, light_id):

        return self._execute_command(
            light_id,
            {"an": True},
            lambda zone: self.lighting_service.turn_on_light(
                zone
            )
        )

    def turn_off(self, light_id):

        return self._execute_command(
            light_id,
            {"an": False},
            lambda zone: self.lighting_service.turn_off_light(
                zone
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
            lambda zone: self.lighting_service.set_color(
                zone,
                color
            )
        )

    def set_brightness(self, light_id, value):

        return self._execute_command(
            light_id,
            {"helligkeit": value},
            lambda zone: self.lighting_service.set_brightness(
                zone,
                value
            )
        )

    def set_animation(self, light_id, animation):

        effect = animation.lower()

        if effect == "keine":
            effect = "statisch"

        # Bei "Aus" sendet der LEDController
        # nur {"an": false, "quelle": "app"}.
        if effect == "aus":

            command = {
                "an": False
            }

        else:

            command = {
                "an": True,
                "effekt": effect
            }

        return self._execute_command(
            light_id,
            command,
            lambda zone: self.lighting_service.set_animation(
                zone,
                animation
            )
        )

    def get_status(self, light_id):

        return self.lighting_service.get_light_status(
            light_id
        )

    def get_all_lights(self):

        return self.lighting_service.get_all_lights()
