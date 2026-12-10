import time
import paho.mqtt.client as mqtt

from config import Config


class SmartHomeMQTT:

    def __init__(self):

        self.latest_values = {
            "temperature": None,
            "humidity": None,
            "air_quality": None,
            "rain": None,
            "distance": None
        }

        self.client = mqtt.Client()

    def connect(self):

        # MQTT-Anmeldung
        if Config.MQTT_USER:
            self.client.username_pw_set(
                Config.MQTT_USER,
                Config.MQTT_PASSWORD
            )

        self.client.on_message = (
            self.on_message
        )

        # Verbindung zum MQTT-Broker
        self.client.connect(
            Config.MQTT_BROKER,
            Config.MQTT_PORT,
            60
        )

        # Sensor-Themen abonnieren
        self.client.subscribe(
            "haus/sensor/temp01"
        )

        self.client.subscribe(
            "haus/sensor/feuchte01"
        )

        self.client.subscribe(
            "haus/sensor/luft01"
        )

        self.client.subscribe(
            "haus/sensor/regen01"
        )

        self.client.subscribe(
            "haus/sensor/abstand01"
        )

        self.client.loop_start()

        self.wait_for_first_values()

    def wait_for_first_values(self):

        timeout = time.time() + 5

        while time.time() < timeout:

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

        value = msg.payload.decode()

        try:

            if msg.topic == "haus/sensor/temp01":

                self.latest_values[
                    "temperature"
                ] = float(value)

            elif msg.topic == "haus/sensor/feuchte01":

                self.latest_values[
                    "humidity"
                ] = float(value)

            elif msg.topic == "haus/sensor/luft01":

                self.latest_values[
                    "air_quality"
                ] = int(value)

            elif msg.topic == "haus/sensor/regen01":

                self.latest_values[
                    "rain"
                ] = (
                    int(value) < 2000
                )

            elif msg.topic == "haus/sensor/abstand01":

                self.latest_values[
                    "distance"
                ] = float(value)

        except Exception:
            pass

    def publish_led(
        self,
        command
    ):

        self.client.publish(
            "haus/licht/led01/set",
            command
        )
