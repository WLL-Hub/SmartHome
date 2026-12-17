import streamlit as st

from config import Config
from database.database import DatabaseManager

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
from views.login import show_login, is_authenticated, logout


st.set_page_config(
    page_title="Smart Home",
    page_icon="🏠",
    layout="wide"
)


@st.cache_resource
def get_mqtt_client():
    """Eine gemeinsame MQTT-Verbindung für alle Sitzungen."""

    mqtt_client = SmartHomeMQTT()
    mqtt_client.connect()

    return mqtt_client


@st.cache_resource
def get_database_manager():
    """Datenbank nur bei aktivierter MariaDB verwenden."""

    if not Config.DB_ENABLED:
        return None

    database = DatabaseManager()

    if database.connect():
        return database

    return None


def initialize_system():
    """SmartHome-Komponenten einmal pro Sitzung initialisieren."""

    if st.session_state.get("system_initialized"):
        return

    mqtt_client = get_mqtt_client()
    database_manager = get_database_manager()

    # Hardware-Komponenten
    sensor_reader = SensorReader(mqtt_client)
    led_controller = LEDController(mqtt_client)
    camera_hardware = CameraHardware(mqtt_client)

    # Services
    sensor_service = SensorService(
        sensor_reader,
        database=database_manager
    )

    lighting_service = LightingService(
        led_controller
    )

    camera_service = CameraService(
        camera_hardware
    )

    notification_service = NotificationService(
        database=database_manager
    )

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

    light_controller = LightController(
        lighting_service,
        database=database_manager
    )

    light_controller.set_user_context(
        user_id=st.session_state.get("benutzer_id"),
        role=st.session_state.get("benutzer_rolle")
    )

    st.session_state.light_controller = light_controller

    st.session_state.camera_controller = CameraController(
        camera_service
    )

    st.session_state.alert_controller = AlertController(
        notification_service
    )

    st.session_state.automation_service = automation_service

    # Ressourcen für diese Sitzung speichern
    st.session_state.mqtt_client = mqtt_client
    st.session_state.database_manager = database_manager

    # Erste Sensorwerte abrufen
    st.session_state.sensor_controller.update_sensors()

    st.session_state.system_initialized = True


def show_user_info():
    """Angemeldeten Benutzer in der Seitenleiste anzeigen."""

    if not Config.DB_ENABLED:
        return

    username = st.session_state.get(
        "benutzer_name",
        "Unbekannt"
    )

    role = st.session_state.get(
        "benutzer_rolle",
        "Unbekannt"
    )

    st.sidebar.divider()

    st.sidebar.write(
        f"Angemeldet: **{username}**"
    )

    st.sidebar.caption(
        f"Rolle: {role}"
    )

    if st.sidebar.button(
        "Abmelden",
        use_container_width=True
    ):
        logout()


def main():
    """Hauptfunktion der SmartHome-Anwendung."""

    # Anmeldung nur bei aktivierter Datenbank
    if Config.DB_ENABLED:

        database_manager = get_database_manager()

        if database_manager is None:
            st.error(
                "Die Datenbankverbindung ist nicht verfügbar. "
                "Bitte Serverkonfiguration prüfen."
            )
            st.stop()

        if not is_authenticated():
            show_login(database_manager)
            st.stop()

    # SmartHome-System initialisieren
    initialize_system()

    # Benutzerkontext bei jedem Durchlauf aktualisieren
    st.session_state.light_controller.set_user_context(
        user_id=st.session_state.get("benutzer_id"),
        role=st.session_state.get("benutzer_rolle")
    )

    # Benutzerinformationen anzeigen
    show_user_info()

    # Navigation anzeigen
    show_navigation(
        st.session_state.sensor_controller,
        st.session_state.light_controller,
        st.session_state.camera_controller,
        st.session_state.alert_controller,
        st.session_state.automation_service
    )


if __name__ == "__main__":
    main()
