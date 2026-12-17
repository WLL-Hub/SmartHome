import logging

from models.sensor_model import SensorData
from config import Config


logger = logging.getLogger(__name__)


class SensorService:

    SENSOR_IDS = {
        "temperature": "temp01",
        "humidity": "feuchte01",
        "air_quality": "luft01",
        "rain": "regen01",
        "distance": "abstand01"
    }

    def __init__(self, sensor_reader, database=None):

        self.sensor_reader = sensor_reader
        self.database = database
        self.sensor_values = {}

    def process_sensor_data(self):

        raw_data = self.sensor_reader.read_all()

        for sensor_type, value in raw_data.items():

            sensor = SensorData(
                sensor_id=f"S_{sensor_type.upper()}",
                sensor_type=sensor_type,
                value=value
            )

            self.sensor_values[sensor_type] = sensor

        return self.sensor_values

    def get_sensor_values(self):

        return {
            name: sensor.to_dict()
            for name, sensor in self.sensor_values.items()
        }

    def check_thresholds(self):

        warnings = []

        humidity = self.sensor_values.get("humidity")
        temperature = self.sensor_values.get("temperature")
        air_quality = self.sensor_values.get("air_quality")
        rain = self.sensor_values.get("rain")

        if (
            humidity
            and humidity.value is not None
            and humidity.value > Config.HUMIDITY_LIMIT
        ):
            warnings.append(
                "Luftfeuchtigkeit ist zu hoch!"
            )

        if (
            temperature
            and temperature.value is not None
            and temperature.value > Config.TEMPERATURE_LIMIT
        ):
            warnings.append(
                "Temperatur ist zu hoch!"
            )

        if (
            air_quality
            and air_quality.value is not None
            and air_quality.value > Config.CO2_LIMIT
        ):
            warnings.append(
                "Schlechte Luftqualität! Bitte lüften."
            )

        if (
            rain
            and rain.value is not None
            and rain.value
        ):
            warnings.append(
                "Regen wurde erkannt!"
            )

        return warnings

    def calculate_average(self, values):

        if not values:
            return 0

        return round(
            sum(values) / len(values),
            2
        )

    def get_current_database_values(self):

        if not Config.DB_ENABLED or self.database is None:
            return []

        try:
            return self.database.get_current_sensor_values()

        except Exception:
            logger.exception(
                "Aktuelle Sensorwerte konnten "
                "nicht aus MariaDB gelesen werden."
            )
            return []

    def get_sensor_history(
        self,
        sensor_type,
        limit=100
    ):

        if not Config.DB_ENABLED or self.database is None:
            return []

        sensor_id = self.SENSOR_IDS.get(sensor_type)

        if sensor_id is None:
            logger.warning(
                "Unbekannter Sensortyp: %s",
                sensor_type
            )
            return []

        try:
            return self.database.get_sensor_history(
                sensor_id,
                limit
            )

        except Exception:
            logger.exception(
                "Sensorhistorie konnte nicht "
                "aus MariaDB gelesen werden."
            )
            return []
