import streamlit as st

from views.dashboard import show_dashboard
from views.lighting import show_lighting
from views.sensors import show_sensors
from views.camera import show_camera
from views.analytics import show_analytics
from views.automations import show_automations
from views.notifications import show_notifications
from views.settings import show_settings


def show_navigation(
    sensor_controller,
    light_controller,
    camera_controller,
    alert_controller,
    automation_service
):

    st.sidebar.title("🏠 Smart Home")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Lichtsteuerung",
            "Sensoren",
            "Kamera",
            "Datenanalyse",
            "Automatisierungen",
            "Warnmeldungen",
            "Einstellungen"
        ]
    )

    if page == "Dashboard":
        show_dashboard(sensor_controller, light_controller)

    elif page == "Lichtsteuerung":
        show_lighting(light_controller)

    elif page == "Sensoren":
        show_sensors(sensor_controller)

    elif page == "Kamera":
        show_camera(camera_controller)

    elif page == "Datenanalyse":
        show_analytics(sensor_controller)

    elif page == "Automatisierungen":
        show_automations(automation_service)

    elif page == "Warnmeldungen":
        show_notifications(alert_controller)

    elif page == "Einstellungen":
        show_settings()
