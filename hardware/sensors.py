class SensorReader:

    def __init__(
        self,
        mqtt_client
    ):
        self.mqtt = mqtt_client

    def read_temperature(self):
        return self.mqtt.latest_values[
            "temperature"
        ]

    def read_humidity(self):
        return self.mqtt.latest_values[
            "humidity"
        ]

    def read_air_quality(self):
        return self.mqtt.latest_values[
            "air_quality"
        ]

    def read_rain(self):
        return self.mqtt.latest_values[
            "rain"
        ]

    def read_distance(self):
        return self.mqtt.latest_values[
            "distance"
        ]

    def read_all(self):

        return {
            "temperature":
                self.read_temperature(),

            "humidity":
                self.read_humidity(),

            "air_quality":
                self.read_air_quality(),

            "rain":
                self.read_rain(),

            "distance":
                self.read_distance()
        }
