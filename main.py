import streamlit as st

from mqtt.mqtt_client import SmartHomeMQTT

from hardware.sensors import SensorReader
from hardware.leds import LEDController
from hardware.camera import CameraHardware

from services.sensor_service import SensorService
from services.lighting_service import LightingService
from services.camera_service import CameraService
from services.notification_service import NotificationService
from services.automation_service import AutomationService

from controllers.sensor_controller import SensorController
from controllers.light_controller import LightController
from controllers.camera_controller import CameraController
from controllers.alert_controller import AlertController

from views.views import show_navigation


st.set_page_config(
    page_title="Smart Home",
    page_icon="🏠",
    layout="wide"
)


@st.cache_resource
def get_mqtt_client():

    mqtt_client = SmartHomeMQTT()
    mqtt_client.connect()

    return mqtt_client


def initialize_system():

    if st.session_state.get("system_initialized"):
        return

    # Gemeinsame MQTT-Verbindung für alle Sitzungen
    mqtt_client = get_mqtt_client()

    # Hardware-Komponenten
    sensor_reader = SensorReader(mqtt_client)
    led_controller = LEDController(mqtt_client)
    camera_hardware = CameraHardware(mqtt_client)

    # Services
    sensor_service = SensorService(sensor_reader)
    lighting_service = LightingService(led_controller)
    camera_service = CameraService(camera_hardware)
    notification_service = NotificationService()

    automation_service = AutomationService(
        sensor_service,
        lighting_service,
        camera_service,
        notification_service
    )

    # Controller
    st.session_state.sensor_controller = SensorController(
        sensor_service
    )

    st.session_state.light_controller = LightController(
        lighting_service
    )

    st.session_state.camera_controller = CameraController(
        camera_service
    )

    st.session_state.alert_controller = AlertController(
        notification_service
    )

    st.session_state.automation_service = automation_service

    st.session_state.mqtt_client = mqtt_client

    # Initiale Sensorwerte
    st.session_state.sensor_controller.update_sensors()

    st.session_state.system_initialized = True


def main():

    initialize_system()

    show_navigation(
        st.session_state.sensor_controller,
        st.session_state.light_controller,
        st.session_state.camera_controller,
        st.session_state.alert_controller,
        st.session_state.automation_service
    )


if __name__ == "__main__":
    main()
