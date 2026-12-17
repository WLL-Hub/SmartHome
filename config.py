# Hier werden zentrale Einstellungen gespeichert.

import os
from dotenv import load_dotenv


load_dotenv()


class Config:

    # Allgemeine Einstellungen
    APP_NAME = "Smart Home"
    DEBUG = os.getenv(
        "DEBUG", "false"
    ).lower() == "true"

    # Betriebsumgebung
    APP_ENV = os.getenv(
        "APP_ENV", "raspberry_pi"
    )

    # Datenbank
    DATABASE_PATH = "smart_home.db"

    DB_ENABLED = os.getenv(
        "DB_ENABLED", "false"
    ).lower() == "true"

    DB_HOST = os.getenv(
        "DB_HOST", "127.0.0.1"
    )

    DB_PORT = int(os.getenv(
        "DB_PORT", "3306"
    ))

    DB_NAME = os.getenv(
        "DB_NAME", "smarthome"
    )

    DB_USER = os.getenv(
        "DB_BENUTZER", ""
    )

    DB_PASSWORD = os.getenv(
        "DB_PASSWORT", ""
    )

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
    SIMULATION_MODE = os.getenv(
        "SIMULATION_MODE", "false"
    ).lower() == "true"

    # MQTT-Konfiguration
    MQTT_BROKER = os.getenv(
        "MQTT_BROKER",
        os.getenv("MQTT_HOST", "127.0.0.1")
    )

    MQTT_PORT = int(os.getenv(
        "MQTT_PORT", "1883"
    ))

    MQTT_USER = os.getenv(
        "MQTT_USER",
        os.getenv("MQTT_BENUTZER", "")
    )

    MQTT_PASSWORD = os.getenv(
        "MQTT_PASSWORD",
        os.getenv("MQTT_PASSWORT", "")
    )

    MQTT_TOPIC_COMMAND = "smarthome/leds/command"
    MQTT_TOPIC_STATUS = "smarthome/leds/status"

    # Kamera-Konfiguration
    CAMERA_STREAM_URL = os.getenv(
        "CAMERA_STREAM_URL", ""
    ).strip()

    # ESP32
    ESP32_CLIENT_ID = "smarthome_esp32"
