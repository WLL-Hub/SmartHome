import json
import logging
import re
import threading
import time

from datetime import datetime, timezone

import paho.mqtt.client as mqtt

from config import Config


logger = logging.getLogger(__name__)


class SmartHomeMQTT:

    STATUS_MAX_AGE_SECONDS = 120

    SENSOR_TOPICS = {
        "haus/sensor/temp01": "temperature",
        "haus/sensor/feuchte01": "humidity",
        "haus/sensor/luft01": "air_quality",
        "haus/sensor/co201": "co2",
        "haus/sensor/regen01": "rain",
        "haus/sensor/abstand01": "distance",
        "haus/sensor/hell01": "brightness"
    }

    CAMERA_COMMAND_TOPIC = "haus/kamera/kamera01/set"
    CAMERA_STATE_TOPIC = "haus/kamera/kamera01/state"
    CAMERA_TELEMETRY_TOPIC = "haus/telemetrie/esp-cam"
    CAMERA_EVENT_TOPIC = "haus/kamera/kamera01/ereignis"
    CAMERA_BLITZ_TOPIC = "haus/kamera/kamera01/blitz/set"
    CAMERA_ALARM_TOPIC = "haus/alarm/annaeherung"

    LED_ZONES = {
        "schlafzimmer": "schlafzimmer",
        "wohnkueche": "wohnkueche",
        "dachterrasse": "dachterrasse",
        "pavillon": "pavillon"
    }

    LED_STATE_TOPICS = {
        f"haus/licht/{zone}/state": zone
        for zone in LED_ZONES
    }

    LED_EFFECTS = {
        "statisch",
        "pulsieren",
        "lauflicht",
        "farbverlauf",
        "regenbogen",
        "musik",
        "aus"
    }

    LED_TELEMETRY_TOPIC = "haus/telemetrie/esp-licht"

    DOOR_STATE_TOPIC = "haus/tuer/tuer01/state"
    WINDOW_STATE_TOPIC = "haus/fenster/fenster01/state"
    DOORBELL_EVENT_TOPIC = "haus/klingel/klingel01/ereignis"
    SPEAKER_STATE_TOPIC = "haus/lautsprecher/lautsprecher01/state"

    def __init__(self):

        self.latest_values = {
            sensor_type: None
            for sensor_type in self.SENSOR_TOPICS.values()
        }

        self.camera_state = {
            "modus": None,
            "bereit": None,
            "bild_freigegeben": None,
            "blitz": None,
            "ausloesungen": None,
            "ip": None,
            "zeit": None
        }

        self.camera_telemetry = {}
        self.camera_last_event = None

        self.led_states = {}
        self.led_telemetry = {}

        self.door_state = {}
        self.window_state = {}
        self.doorbell_last_event = None
        self.speaker_state = {}

        self.status_metadata = {}
        self.pending_commands = {}

        self.connected = False
        self._lock = threading.RLock()

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2
        )

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

    @staticmethod
    def _parse_device_time(value):

        if not value:
            return None

        try:
            timestamp = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )

            if timestamp.tzinfo is None:
                return None

            return timestamp.astimezone(timezone.utc)

        except (ValueError, TypeError):
            return None

    def _record_status(self, topic, data, retained):

        received_at = datetime.now(timezone.utc)

        device_time = self._parse_device_time(
            data.get("zeit")
        )

        self.status_metadata[topic] = {
            "received_at": received_at,
            "device_time": device_time,
            "retained": bool(retained)
        }

        pending = self.pending_commands.get(topic)

        if pending is not None:

            # Nur eine neue, nicht-retained Statusmeldung
            # kann einen ausstehenden Befehl bestätigen.
            if (
                not retained
                and device_time is not None
                and device_time >= pending["sent_at"]
            ):
                self.pending_commands.pop(topic, None)

    def _mark_command_pending(self, state_topic):

        with self._lock:

            self.pending_commands[state_topic] = {
                "sent_at": datetime.now(timezone.utc)
            }

    def get_status_info(self, topic):

        with self._lock:

            metadata = self.status_metadata.get(
                topic
            )

            pending = self.pending_commands.get(
                topic
            )

            if metadata is None:

                return {
                    "status": "unbekannt",
                    "fresh": False,
                    "pending": pending is not None,
                    "retained": None,
                    "received_at": None,
                    "device_time": None
                }

            device_time = metadata.get("device_time")

            fresh = False

            if device_time is not None:

                age = (
                    datetime.now(timezone.utc) - device_time
                ).total_seconds()

                fresh = (
                    0 <= age <= self.STATUS_MAX_AGE_SECONDS
                )

            if pending is not None:
                status = "wartet"

            elif fresh:
                status = "bestaetigt"

            else:
                status = "veraltet"

            return {
                "status": status,
                "fresh": fresh,
                "pending": pending is not None,
                "retained": metadata.get("retained"),
                "received_at": metadata.get("received_at"),
                "device_time": device_time
            }

    def connect(self):

        if Config.MQTT_USER:

            self.client.username_pw_set(
                Config.MQTT_USER,
                Config.MQTT_PASSWORD
            )

        self.client.connect(
            Config.MQTT_BROKER,
            Config.MQTT_PORT,
            60
        )

        self.client.loop_start()
        self.wait_for_first_values()

    def on_connect(
        self,
        client,
        userdata,
        flags,
        reason_code,
        properties
    ):

        if reason_code.is_failure:

            with self._lock:
                self.connected = False

            logger.error(
                "MQTT-Verbindung fehlgeschlagen: %s",
                reason_code
            )

            return

        with self._lock:
            self.connected = True

        topics = [
            *self.SENSOR_TOPICS.keys(),
            self.CAMERA_STATE_TOPIC,
            self.CAMERA_TELEMETRY_TOPIC,
            self.CAMERA_EVENT_TOPIC,
            *self.LED_STATE_TOPICS.keys(),
            self.LED_TELEMETRY_TOPIC,
            self.DOOR_STATE_TOPIC,
            self.WINDOW_STATE_TOPIC,
            self.DOORBELL_EVENT_TOPIC,
            self.SPEAKER_STATE_TOPIC
        ]

        for topic in topics:
            client.subscribe(topic, qos=1)

        logger.info(
            "MQTT verbunden. Norm-v0.4-Topics abonniert."
        )

    def on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties
    ):

        with self._lock:
            self.connected = False

        logger.warning(
            "MQTT-Verbindung getrennt: %s",
            reason_code
        )

    def wait_for_first_values(self):

        timeout = time.monotonic() + 5

        while time.monotonic() < timeout:

            with self._lock:
                temperature = self.latest_values["temperature"]

            if temperature is not None:
                return True

            time.sleep(0.2)

        return False

    def on_message(
        self,
        client,
        userdata,
        msg
    ):

        try:

            value = msg.payload.decode("utf-8")

            if msg.topic in self.SENSOR_TOPICS:

                sensor_type = self.SENSOR_TOPICS[msg.topic]

                if value.strip().startswith("{"):

                    data = json.loads(value)

                    if not isinstance(data, dict):
                        return

                    sensor_value = data.get("wert")
                    json_format = True

                else:
                    sensor_value = value
                    json_format = False

                if sensor_value is None:
                    return

                if sensor_type == "rain":

                    if isinstance(sensor_value, bool):
                        parsed_value = sensor_value

                    elif str(sensor_value).lower() in (
                        "true", "false"
                    ):
                        parsed_value = (
                            str(sensor_value).lower() == "true"
                        )

                    elif json_format:
                        parsed_value = bool(int(sensor_value))

                    else:
                        parsed_value = int(sensor_value) < 2000

                elif sensor_type in ("air_quality", "co2"):
                    parsed_value = int(float(sensor_value))

                else:
                    parsed_value = float(sensor_value)

                with self._lock:
                    self.latest_values[sensor_type] = parsed_value

            elif msg.topic == self.CAMERA_STATE_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):

                    with self._lock:

                        self.camera_state.update(data)

                        self._record_status(
                            msg.topic,
                            data,
                            msg.retain
                        )

            elif msg.topic == self.CAMERA_TELEMETRY_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.camera_telemetry = data

            elif msg.topic == self.CAMERA_EVENT_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.camera_last_event = data

            elif msg.topic in self.LED_STATE_TOPICS:

                data = json.loads(value)

                if isinstance(data, dict):

                    zone = self.LED_STATE_TOPICS[msg.topic]

                    with self._lock:

                        self.led_states[zone] = data

                        self._record_status(
                            msg.topic,
                            data,
                            msg.retain
                        )

            elif msg.topic == self.LED_TELEMETRY_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.led_telemetry = data

            elif msg.topic == self.DOOR_STATE_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.door_state = data
                        self._record_status(
                            msg.topic,
                            data,
                            msg.retain
                        )

            elif msg.topic == self.WINDOW_STATE_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.window_state = data
                        self._record_status(
                            msg.topic,
                            data,
                            msg.retain
                        )

            elif msg.topic == self.DOORBELL_EVENT_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.doorbell_last_event = data

            elif msg.topic == self.SPEAKER_STATE_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    with self._lock:
                        self.speaker_state = data
                        self._record_status(
                            msg.topic,
                            data,
                            msg.retain
                        )

        except (ValueError, TypeError, UnicodeDecodeError) as error:

            logger.warning(
                "Ungültige MQTT-Nachricht auf %s: %s",
                msg.topic,
                error
            )

    def publish(self, topic, payload, qos=0):

        with self._lock:
            connected = self.connected

        if not connected:

            logger.warning(
                "MQTT nicht verbunden. Befehl nicht gesendet."
            )

            return False

        result = self.client.publish(
            topic,
            payload,
            qos=qos
        )

        return result.rc == mqtt.MQTT_ERR_SUCCESS

    def publish_led_zone(
        self,
        zone,
        enabled=None,
        color=None,
        brightness=None,
        effect=None
    ):

        if zone not in self.LED_ZONES and zone != "alle":
            raise ValueError(
                f"Unbekannte LED-Zone: {zone}"
            )

        payload = {"quelle": "app"}

        if enabled is not None:
            payload["an"] = bool(enabled)

        if color is not None:

            if not isinstance(color, str) or not re.fullmatch(
                r"#[0-9A-Fa-f]{6}",
                color
            ):
                raise ValueError("Ungültiger HEX-Farbcode.")

            payload["farbe"] = color.upper()

        if brightness is not None:

            brightness = int(brightness)

            if not 0 <= brightness <= 100:
                raise ValueError(
                    "Helligkeit muss zwischen 0 und 100 liegen."
                )

            payload["helligkeit"] = brightness

        if effect is not None:

            effect = effect.lower()

            if effect not in self.LED_EFFECTS:
                raise ValueError(
                    f"Ungültiger LED-Effekt: {effect}"
                )

            payload["effekt"] = effect

        zones = (
            list(self.LED_ZONES)
            if zone == "alle"
            else [zone]
        )

        success = True

        for current_zone in zones:

            topic = f"haus/licht/{current_zone}/set"

            sent = self.publish(
                topic,
                json.dumps(payload, ensure_ascii=False),
                qos=1
            )

            if sent:
                self._mark_command_pending(
                    f"haus/licht/{current_zone}/state"
                )

            success = sent and success

        return success

    def publish_led(self, command):

        logger.warning(
            "Veralteter LED-Befehl verworfen: %s",
            command
        )

        return False

    def get_led_state(self, zone):

        with self._lock:
            return self.led_states.get(zone, {}).copy()

    def get_all_led_states(self):

        with self._lock:
            return {
                zone: state.copy()
                for zone, state in self.led_states.items()
            }

    def get_led_telemetry(self):

        with self._lock:
            return self.led_telemetry.copy()

    def set_camera_mode(self, mode):

        mode = mode.lower()

        if mode not in ("live", "auto", "aus"):
            raise ValueError("Ungültiger Kameramodus.")

        payload = json.dumps({
            "modus": mode,
            "quelle": "app"
        })

        success = self.publish(
            self.CAMERA_COMMAND_TOPIC,
            payload,
            qos=1
        )

        if success:
            self._mark_command_pending(
                self.CAMERA_STATE_TOPIC
            )

        return success

    def set_camera_blitz(self, enabled):

        payload = json.dumps({
            "blitz": bool(enabled),
            "quelle": "app"
        })

        success = self.publish(
            self.CAMERA_COMMAND_TOPIC,
            payload,
            qos=1
        )

        if success:
            self._mark_command_pending(
                self.CAMERA_STATE_TOPIC
            )

        return success

    def trigger_camera_alarm(self):

        payload = json.dumps({
            "typ": "annaeherung",
            "quelle": "app"
        })

        return self.publish(
            self.CAMERA_ALARM_TOPIC,
            payload,
            qos=1
        )

    def get_camera_state(self):

        with self._lock:
            return self.camera_state.copy()

    def get_camera_telemetry(self):

        with self._lock:
            return self.camera_telemetry.copy()

    def get_camera_last_event(self):

        with self._lock:

            if self.camera_last_event is None:
                return None

            return self.camera_last_event.copy()

    def get_door_state(self):

        with self._lock:
            return self.door_state.copy()

    def get_window_state(self):

        with self._lock:
            return self.window_state.copy()

    def get_doorbell_last_event(self):

        with self._lock:

            if self.doorbell_last_event is None:
                return None

            return self.doorbell_last_event.copy()

    def get_speaker_state(self):

        with self._lock:
            return self.speaker_state.copy()

    def disconnect(self):

        self.client.disconnect()
        self.client.loop_stop()

        with self._lock:
            self.connected = False
