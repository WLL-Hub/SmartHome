class Camera:

    def __init__(self, camera_id, name):
        self.camera_id = camera_id
        self.name = name
        self.active = False
        self.recording = False
        self.motion_detected = False

    def activate(self):
        self.active = True

    def deactivate(self):
        self.active = False
        self.recording = False

    def set_recording(self, status):
        if self.active:
            self.recording = status

    def set_motion_detected(self, status):
        self.motion_detected = status

    def get_status(self):
        return {
            "camera_id": self.camera_id,
            "name": self.name,
            "active": self.active,
            "recording": self.recording,
            "motion_detected": self.motion_detected
        }