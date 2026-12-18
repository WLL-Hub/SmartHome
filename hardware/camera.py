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

        if not self.mqtt:
            return False

        success = self.mqtt.set_camera_mode("live")

        if success:
            self.streaming = True

        return success

    def stop_stream(self):
        if not self.mqtt:
            return False

        success = self.mqtt.set_camera_mode("aus")

        if success:
            self.streaming = False

        return success

    def set_auto_mode(self):
        if not self.initialized:
            self.initialize()

        if not self.mqtt:
            return False

        return self.mqtt.set_camera_mode("auto")

    def set_blitz(self, enabled):
        if not self.mqtt:
            return False

        return self.mqtt.set_camera_blitz(enabled)

    def trigger_alarm(self):
        if not self.mqtt:
            return False

        return self.mqtt.trigger_camera_alarm()

    def get_camera_state(self):
        if self.mqtt:
            return self.mqtt.get_camera_state()

        return {}

    def get_camera_status_info(self):
        if self.mqtt:
            return self.mqtt.get_status_info(
                self.mqtt.CAMERA_STATE_TOPIC
            )

        return {
            "status": "unbekannt",
            "fresh": False,
            "pending": False,
            "retained": None,
            "received_at": None,
            "device_time": None
        }

    def get_camera_telemetry(self):
        if self.mqtt:
            return self.mqtt.get_camera_telemetry()

        return {}

    def get_camera_last_event(self):
        if self.mqtt:
            return self.mqtt.get_camera_last_event()

        return None
