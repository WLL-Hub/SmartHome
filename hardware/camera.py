from config import Config


class CameraHardware:

    def __init__(self):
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

        if self.initialized:
            self.streaming = True

    def stop_stream(self):
        self.streaming = False
