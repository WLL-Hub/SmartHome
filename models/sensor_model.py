# Einheitliches Datenmodell für alle Sensoren.
# Das Model ist für die Speicherung und das Abrufen der Messwerte zuständig.

from datetime import datetime


class SensorData:

    def __init__(self, sensor_id, sensor_type, value):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type
        self.value = value
        self.timestamp = datetime.now()

    def set_value(self, value):
        self.value = value
        self.timestamp = datetime.now()

    def get_value(self):
        return self.value

    def get_timestamp(self):
        return self.timestamp

    def to_dict(self):
        return {
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "value": self.value,
            "timestamp": self.timestamp.isoformat()
        }