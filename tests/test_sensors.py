from hardware.sensors import SensorReader
from services.sensor_service import SensorService


def test_sensor_reader():

    reader = SensorReader()

    values = reader.read_all()

    assert "temperature" in values
    assert "humidity" in values
    assert "air_quality" in values
    assert "rain" in values
    assert "distance" in values


def test_sensor_service():

    reader = SensorReader()
    service = SensorService(reader)

    result = service.process_sensor_data()

    assert "temperature" in result
    assert "humidity" in result


def test_temperature_range():

    reader = SensorReader()

    temperature = reader.read_temperature()

    assert 19 <= temperature <= 27