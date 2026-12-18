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

        success = self.camera_hardware.start_stream()

        if success:
            self.camera.activate()

        return success

    def deactivate_camera(self):

        success = self.camera_hardware.stop_stream()

        if success:
            self.camera.deactivate()
            self.camera.set_recording(False)

        return success

    def set_auto_mode(self):

        self.camera_hardware.initialize()

        return self.camera_hardware.set_auto_mode()

    def set_blitz(self, enabled):

        return self.camera_hardware.set_blitz(enabled)

    def handle_motion_event(self, detected):

        self.camera.set_motion_detected(detected)

        if detected:
            return self.camera_hardware.trigger_alarm()

        self.camera.set_recording(False)
        return False

    def get_camera_status(self):

        status = self.camera.get_status()

        mqtt_status = self.camera_hardware.get_camera_state()

        status_info = (
            self.camera_hardware.get_camera_status_info()
        )

        # Zusätzliche Statusinformationen für Streamlit
        status["connection_status"] = status_info["status"]
        status["status_fresh"] = status_info["fresh"]
        status["command_pending"] = status_info["pending"]
        status["status_retained"] = status_info["retained"]
        status["last_received"] = status_info["received_at"]
        status["last_device_time"] = status_info["device_time"]

        # Veraltete oder unbestätigte MQTT-Meldungen
        # dürfen nicht als aktueller Kamerazustand gelten.
        if not status_info["fresh"] or status_info["pending"]:

            status["active"] = False
            status["ready"] = None
            status["image_enabled"] = None
            status["flash"] = None
            status["recording"] = False

            status["mode"] = "unbekannt"

            return status

        if mqtt_status.get("modus") is not None:

            mode = mqtt_status["modus"]

            status["mode"] = mode
            status["active"] = mode != "aus"

            status["ready"] = mqtt_status.get("bereit")
            status["image_enabled"] = mqtt_status.get(
                "bild_freigegeben"
            )
            status["flash"] = mqtt_status.get("blitz")
            status["trigger_count"] = mqtt_status.get(
                "ausloesungen"
            )
            status["camera_ip"] = mqtt_status.get("ip")
            status["timestamp"] = mqtt_status.get("zeit")
            status["recording"] = False

        return status

    def get_stream(self):

        status = self.get_camera_status()

        if not status.get("status_fresh"):
            return None

        if status.get("command_pending"):
            return None

        if not status.get("active"):
            return None

        if status.get("image_enabled") is False:
            return None

        return self.camera_hardware.get_stream_url()

    def get_camera_telemetry(self):

        return self.camera_hardware.get_camera_telemetry()

    def get_camera_last_event(self):

        return self.camera_hardware.get_camera_last_event()
