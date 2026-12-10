1. Projekt öffnen

Projektordner SmartHome in der IDE (z. B. PyCharm oder VS Code) öffnen.

Terminal in der IDE öffnen.

In den Projektordner wechseln, in dem sich main.py befindet.


2. Virtuelle Umgebung erstellen

Windows:

python -m venv venv

venv\Scripts\activate


Linux / Raspberry Pi:

python3 -m venv venv

source venv/bin/activate


3. Benötigte Python-Pakete installieren

pip install streamlit
pip install pandas
pip install pytest

pip install paho-mqtt
pip install requests
pip install python-dotenv

Optional für die spätere Datenbankanbindung:

pip install mariadb


4. Streamlit starten

python -m streamlit run main.py


Hinweis zu -m:

Das -m bedeutet, dass Python ein Modul als Skript ausführt, anstatt direkt eine Python-Datei aufzurufen.


5. Hardware-Komponenten

Der aktuelle Projektstand verwendet folgende Geräte:

ESP8266 Raumklima-Modul

- Temperatur (SHT30)
- Luftfeuchtigkeit (SHT30)
- Luftqualität (MQ-2)

ESP32 Lichtmodul

- SK6812 RGBW LED-Streifen
- Regensensor
- Abstandssensor HC-SR04

ESP32-CAM

- Livestream
- Kameraüberwachung

Raspberry Pi 4

- SmartHome-Anwendung
- MQTT-Broker (Mosquitto)
- zukünftige Datenbank


6. MQTT

Broker:

192.168.50.10

Port:

1883

Der MQTT-Broker läuft auf der Raspberry Pi.

Aktuelle Sensor-Topics:

haus/sensor/temp01
haus/sensor/feuchte01
haus/sensor/luft01
haus/sensor/regen01
haus/sensor/abstand01

Aktuelle LED-Steuerung:

Topic:

haus/licht/led01/set

Unterstützte Befehle:

ON
OFF
RED
GREEN
BLUE
AUTO
TEST


7. Raspberry Pi Vorbereitung

Pakete installieren:

sudo apt update

sudo apt install mosquitto
sudo apt install mosquitto-clients

sudo apt install mariadb-server

sudo apt install python3-pip
sudo apt install python3-venv

sudo apt install i2c-tools

Status prüfen:

sudo systemctl status mosquitto

sudo systemctl status mariadb


8. Kamera

ESP32-CAM

IP-Adresse:

192.168.50.23

Zugangsdaten:

Benutzer:
team

Passwort:
kamera1234

Livestream:

http://192.168.50.23:81/stream

Die Kamera wird über die SmartHome-Anwendung angezeigt.


9. Aktueller Projektstatus

Bereits umgesetzt:

✅ Dashboard

✅ Sensorübersicht

✅ Lichtsteuerung

✅ Kameraüberwachung

✅ MQTT-Kommunikation

✅ Temperatur

✅ Luftfeuchtigkeit

✅ Luftqualität

✅ Regenüberwachung

✅ Abstandssensor

✅ ESP32-CAM Livestream

✅ LED-Steuerung über MQTT

✅ Warnmeldungen

✅ Automatisierungen

Noch offen:

🔶 Datenbankintegration

🔶 Historische Datenspeicherung

🔶 Analytics mit Echtdaten

🔶 Login / PIN

🔶 Netzwerk- und VPN-Dokumentation

🔶 Erweiterte LED-Animationen

🔶 MQTT-Helligkeitssteuerung


10. Wichtige Dateien

main.py

Startpunkt der Anwendung.

mqtt/mqtt_client.py

MQTT-Kommunikation zwischen Raspberry Pi und ESP-Geräten.

hardware/sensors.py

Sensorwerte aus MQTT abrufen.

hardware/leds.py

LED-Kommandos per MQTT senden.

hardware/camera.py

ESP32-CAM Stream einbinden.

services/

Geschäftslogik.

controllers/

Verbindung zwischen UI und Services.

views/

Benutzeroberfläche.

database/

Vorbereitete Datenbankschicht.
