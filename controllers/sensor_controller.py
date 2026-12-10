class SensorController:

    def __init__(self, sensor_service):
        self.sensor_service = sensor_service

    def update_sensors(self):
        return self.sensor_service.process_sensor_data()

    def get_values(self):

        self.update_sensors()

        return self.sensor_service.get_sensor_values()

    def get_history(
        self,
        sensor_type
    ):
        return self.sensor_service.get_sensor_history(
            sensor_type
        )

    def check_warnings(self):

        self.update_sensors()

        return self.sensor_service.check_thresholds()
