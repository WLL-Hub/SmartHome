import json
import logging
import time

import paho.mqtt.client as mqtt

from config import Config


logger = logging.getLogger(__name__)


class SmartHomeMQTT:

    SENSOR_TOPICS = {
        "haus/sensor/temp01": "temperature",
        "haus/sensor/feuchte01": "humidity",
        "haus/sensor/luft01": "air_quality",
        "haus/sensor/regen01": "rain",
        "haus/sensor/abstand01": "distance"
    }

    CAMERA_COMMAND_TOPIC = "haus/kamera/kamera01/set"
    CAMERA_STATE_TOPIC = "haus/kamera/kamera01/state"
    CAMERA_TELEMETRY_TOPIC = "haus/telemetrie/esp-cam"
    CAMERA_EVENT_TOPIC = "haus/kamera/kamera01/ereignis"
    CAMERA_BLITZ_TOPIC = "haus/kamera/kamera01/blitz/set"
    CAMERA_ALARM_TOPIC = "haus/alarm/annaeherung"

    LED_COMMAND_TOPIC = "haus/licht/led01/set"

    def __init__(self):

        self.latest_values = {
            "temperature": None,
            "humidity": None,
            "air_quality": None,
            "rain": None,
            "distance": None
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

        self.connected = False

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2
        )

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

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
            self.connected = False
            logger.error(
                "MQTT-Verbindung fehlgeschlagen: %s",
                reason_code
            )
            return

        self.connected = True

        topics = [
            *self.SENSOR_TOPICS.keys(),
            self.CAMERA_STATE_TOPIC,
            self.CAMERA_TELEMETRY_TOPIC,
            self.CAMERA_EVENT_TOPIC
        ]

        for topic in topics:
            client.subscribe(topic)

        logger.info(
            "MQTT verbunden. Topics abonniert."
        )

    def on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties
    ):

        self.connected = False

        logger.warning(
            "MQTT-Verbindung getrennt: %s",
            reason_code
        )

    def wait_for_first_values(self):

        timeout = time.monotonic() + 5

        while time.monotonic() < timeout:

            if (
                self.latest_values["temperature"]
                is not None
            ):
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

                if sensor_type == "rain":

                    self.latest_values["rain"] = (
                        int(value) < 2000
                    )

                elif sensor_type == "air_quality":

                    self.latest_values["air_quality"] = int(
                        value
                    )

                else:

                    self.latest_values[sensor_type] = float(
                        value
                    )

            elif msg.topic == self.CAMERA_STATE_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    self.camera_state.update(data)

            elif msg.topic == self.CAMERA_TELEMETRY_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    self.camera_telemetry = data

            elif msg.topic == self.CAMERA_EVENT_TOPIC:

                data = json.loads(value)

                if isinstance(data, dict):
                    self.camera_last_event = data

        except (ValueError, TypeError, UnicodeDecodeError) as error:

            logger.warning(
                "Ungültige MQTT-Nachricht auf %s: %s",
                msg.topic,
                error
            )

    def publish(self, topic, payload):

        if not self.connected:
            logger.warning(
                "MQTT nicht verbunden. Befehl nicht gesendet."
            )
            return False

        result = self.client.publish(
            topic,
            payload
        )

        return result.rc == mqtt.MQTT_ERR_SUCCESS

    def publish_led(self, command):

        return self.publish(
            self.LED_COMMAND_TOPIC,
            command
        )

    def set_camera_mode(self, mode):

        mode = mode.lower()

        if mode not in ("live", "auto", "aus"):
            raise ValueError(
                "Ungültiger Kameramodus."
            )

        payload = json.dumps({
            "modus": mode,
            "quelle": "app"
        })

        return self.publish(
            self.CAMERA_COMMAND_TOPIC,
            payload
        )

    def set_camera_blitz(self, enabled):

        payload = json.dumps({
            "blitz": bool(enabled)
        })

        return self.publish(
            self.CAMERA_COMMAND_TOPIC,
            payload
        )

    def trigger_camera_alarm(self):

        payload = json.dumps({
            "typ": "annaeherung",
            "quelle": "app"
        })

        return self.publish(
            self.CAMERA_ALARM_TOPIC,
            payload
        )

    def get_camera_state(self):

        return self.camera_state.copy()

    def get_camera_telemetry(self):

        return self.camera_telemetry.copy()

    def get_camera_last_event(self):

        if self.camera_last_event is None:
            return None

        return self.camera_last_event.copy()

    def disconnect(self):

        self.client.disconnect()
        self.client.loop_stop()
        self.connected = False
