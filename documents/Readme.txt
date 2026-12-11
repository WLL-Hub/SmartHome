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


3.1. Konfiguration einrichten

Die Beispielkonfiguration kopieren:

cp .env.example .env

Anschließend die lokale .env-Datei bearbeiten:

nano .env

Dort werden die eigenen MQTT- und Kamera-
Zugangsdaten sowie die entsprechenden Adressen
eingetragen.

WICHTIG:

Die .env-Datei enthält vertrauliche Informationen
und darf nicht ins öffentliche GitHub-Repository
hochgeladen werden.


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

Broker-Adresse:

Wird über MQTT_BROKER in der lokalen .env-Datei
konfiguriert.

Port:

Wird über MQTT_PORT konfiguriert.
Standardwert: 1883

Anmeldedaten:

MQTT_USER und MQTT_PASSWORD werden bei Bedarf
über die lokale .env-Datei bereitgestellt.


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

Funktion:

- Livestream
- Kameraüberwachung

Konfiguration:

Die Stream-Adresse wird über die Umgebungsvariable
CAMERA_STREAM_URL in der lokalen .env-Datei
bereitgestellt.

Beispiel:

CAMERA_STREAM_URL=http://BENUTZER:PASSWORT@192.168.1.100:81/stream

Hinweis:

Die Beispieladresse dient ausschließlich der
Veranschaulichung.

Individuelle Kamera-IP-Adressen und Zugangsdaten
dürfen nicht im öffentlichen Repository hinterlegt
werden.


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

✅ MQTT-Sensorwerte werden direkt im Dashboard angezeigt

✅ Abstandssensor (HC-SR04) über MQTT integriert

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
