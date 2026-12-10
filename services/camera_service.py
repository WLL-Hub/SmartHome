from models.camera_model import Camera


class CameraService:

    def __init__(self, camera_hardware):
        self.camera_hardware = camera_hardware
        self.camera = Camera(
            "C001",
            "Smart Home Kamera"
        )

    def activate_camera(self):
        self.camera_hardware.initialize()
        self.camera.activate()
        self.camera_hardware.start_stream()

    def deactivate_camera(self):
        self.camera.deactivate()
        self.camera_hardware.stop_stream()

    def handle_motion_event(self, detected):

        self.camera.set_motion_detected(
            detected
        )

        if detected and self.camera.active:
            self.camera.set_recording(True)
            return True

        self.camera.set_recording(False)
        return False

    def get_camera_status(self):
        return self.camera.get_status()

    def get_stream(self):
        return self.camera_hardware.get_stream_url()
