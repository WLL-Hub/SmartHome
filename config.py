# Hier werden zentrale Einstellungen gespeichert.

import os
from dotenv import load_dotenv

load_dotenv()

class Config:

    APP_NAME = "Smart Home"
    DEBUG = True

    # Datenbank
    DATABASE_PATH = "smart_home.db"

    # Sensorgrenzwerte
    HUMIDITY_LIMIT = 70
    TEMPERATURE_LIMIT = 30
    CO2_LIMIT = 1000

    # Sensorintervall in Sekunden
    SENSOR_INTERVAL = 10

    # Beleuchtung
    DEFAULT_BRIGHTNESS = 100
    DEFAULT_COLOR = "#FFFFFF"

    # LED-Konfiguration
    LED_COUNT = 300
    LED_GPIO = 18

    # Betriebsmodus
    SIMULATION_MODE = True

    # MQTT-Konfiguration
    MQTT_BROKER = os.getenv(
        "MQTT_BROKER", "127.0.0.1"
    )

    MQTT_PORT = int(os.getenv(
        "MQTT_PORT", "1883"
    ))

    MQTT_USER = os.getenv("MQTT_USER", "")
    MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

    MQTT_TOPIC_COMMAND = "smarthome/leds/command"
    MQTT_TOPIC_STATUS = "smarthome/leds/status"

    # Kamera-Konfiguration
    CAMERA_STREAM_URL = os.getenv(
        "CAMERA_STREAM_URL", ""
    ).strip()

    # ESP32
    ESP32_CLIENT_ID = "smarthome_esp32"
