import time


class SensorCollector:

    def __init__(self, sensor_controller, interval=10):
        self.sensor_controller = sensor_controller
        self.interval = interval
        self.running = False

    def collect_once(self):
        return self.sensor_controller.update_sensors()

    def start(self):
        self.running = True

        while self.running:
            try:
                self.collect_once()
                time.sleep(self.interval)

            except Exception as error:
                print(f"Sensorfehler: {error}")
                time.sleep(self.interval)

    def stop(self):
        self.running = False


if __name__ == "__main__":
    print("Sensor Collector wird später über main.py gestartet.")