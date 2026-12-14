from config import Config


class CameraHardware:

    def __init__(self, mqtt_client=None):
        self.mqtt = mqtt_client
        self.initialized = False
        self.streaming = False

    def initialize(self):
        self.initialized = True
        return True

    def get_stream_url(self):
        if not self.initialized:
            return None

        return Config.CAMERA_STREAM_URL or None

    def start_stream(self):
        if not self.initialized:
            self.initialize()

        self.streaming = True

        if self.mqtt:
            return self.mqtt.set_camera_mode("live")

        return False

    def stop_stream(self):
        self.streaming = False

        if self.mqtt:
            return self.mqtt.set_camera_mode("aus")

        return False

    def set_auto_mode(self):
        if not self.initialized:
            self.initialize()

        if self.mqtt:
            return self.mqtt.set_camera_mode("auto")

        return False

    def set_blitz(self, enabled):
        if self.mqtt:
            return self.mqtt.set_camera_blitz(enabled)

        return False

    def trigger_alarm(self):
        if self.mqtt:
            return self.mqtt.trigger_camera_alarm()

        return False

    def get_camera_state(self):
        if self.mqtt:
            return self.mqtt.get_camera_state()

        return {}

    def get_camera_telemetry(self):
        if self.mqtt:
            return self.mqtt.get_camera_telemetry()

        return {}

    def get_camera_last_event(self):
        if self.mqtt:
            return self.mqtt.get_camera_last_event()

        return None
