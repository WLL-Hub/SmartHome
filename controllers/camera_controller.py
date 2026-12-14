class CameraController:

    def __init__(self, camera_service):
        self.camera_service = camera_service

    def activate(self):
        return self.camera_service.activate_camera()

    def deactivate(self):
        return self.camera_service.deactivate_camera()

    def set_auto_mode(self):
        return self.camera_service.set_auto_mode()

    def set_blitz(self, enabled):
        return self.camera_service.set_blitz(enabled)

    def get_status(self):
        return self.camera_service.get_camera_status()

    def handle_motion(self, detected):
        return self.camera_service.handle_motion_event(
            detected
        )

    def get_stream(self):
        return self.camera_service.get_stream()

    def get_telemetry(self):
        return self.camera_service.get_camera_telemetry()

    def get_last_event(self):
        return self.camera_service.get_camera_last_event()
