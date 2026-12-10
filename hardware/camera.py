class CameraHardware:

    CAMERA_STREAM_URL = (
        "http://team:kamera1234@192.168.50.23:81/stream"
    )

    def __init__(self):
        self.initialized = False
        self.streaming = False

    def initialize(self):
        self.initialized = True
        return True

    def get_stream_url(self):

        if not self.initialized:
            return None

        return self.CAMERA_STREAM_URL

    def start_stream(self):

        if self.initialized:
            self.streaming = True

    def stop_stream(self):
        self.streaming = False
