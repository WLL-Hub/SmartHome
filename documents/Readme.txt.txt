1. Projekt öffnen

Projektordner SmartHome in einer IDE (z. B. PyCharm oder VS Code) öffnen.
Terminal im Projektordner öffnen, in dem main.py und requirements.txt liegen.
Repository: https://github.com/WLL-Hub/SmartHome


2. Virtuelle Umgebung erstellen

Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1

Windows (Eingabeaufforderung):
venv\Scripts\activate.bat

Linux / Raspberry Pi:
python3 -m venv venv
source venv/bin/activate


3. Benötigte Python-Pakete installieren

python -m pip install -r requirements.txt

Die requirements.txt im Projekt-Hauptverzeichnis enthält insbesondere:
streamlit, paho-mqtt, PyMySQL, bcrypt, python-dotenv, pandas, requests und pytest.

Für MariaDB wird PyMySQL verwendet, nicht das zusätzliche Python-Paket mariadb.
Ein Importtest prüft die wichtigsten Module:
python -c "import streamlit, paho.mqtt.client, pymysql, bcrypt, dotenv, pandas, requests; print('Import OK')"


3.1. Konfiguration einrichten

Die Beispielkonfiguration kopieren:
Linux / Raspberry Pi: cp .env.example .env
Windows PowerShell: Copy-Item .env.example .env

Die lokale .env bearbeiten und nur die eigenen Werte eintragen.
Wichtige Variablen: APP_ENV, DB_ENABLED, DB_HOST, DB_PORT, DB_NAME,
DB_BENUTZER, DB_PASSWORT, MQTT_BROKER, MQTT_PORT, MQTT_USER,
MQTT_PASSWORD, CAMERA_STREAM_URL.

PI-SMART (lokaler Betrieb): APP_ENV=raspberry_pi und DB_ENABLED=false.
CT103-STREAMLIT (Serverbetrieb): APP_ENV=ct103 und DB_ENABLED=true,
sofern die Datenbankverbindung dort geprüft und freigegeben ist.

WICHTIG: .env enthält vertrauliche Informationen und gehört weder in GitHub
noch in ZIP-Dateien, Chats oder Screenshots. .gitignore schützt diese Datei.


4. Streamlit starten

Im aktivierten venv:
python -m streamlit run main.py

Der Raspberry Pi startet die App im Dauerbetrieb über smarthome.service.
Status: sudo systemctl status smarthome --no-pager
Logs: sudo journalctl -u smarthome -n 50 --no-pager
Neustart nach geprüftem Git-Update: sudo systemctl restart smarthome

Vor dem Neustart:
git pull --ff-only origin main
python -m compileall -q main.py config.py mqtt hardware services controllers models views database

Hinweis: Ein erfolgreicher Syntaxcheck ersetzt keinen Funktionstest.


5. Hardware-Komponenten

ESP8266 Raumklima-Modul:
- Temperatur (SHT30)
- Luftfeuchtigkeit (SHT30)
- Luftqualität / Gas-Rohwert (MQ-2; kein kalibriertes CO2-Messgerät)

ESP32 Licht-/Sensor-Modul:
- SK6812 RGBW LED-Streifen
- Regensensor
- Abstandssensor HC-SR04
- Ersatzplatine bzw. aktuelle Firmware und Zonenaufteilung noch praktisch prüfen

ESP32-CAM:
- Authentifizierter Livestream über HTTP
- MQTT-Steuerung LIVE / AUTO / AUS und Blitz
- Status, Ereignisse und Telemetrie über MQTT

Zusätzlich gemäß Smarthome-Norm v0.4 geplant bzw. vorbereitet:
- CO2-Sensor co201 und Helligkeitssensor hell01
- Haustür tuer01, Fenster fenster01, Klingel klingel01
- Musikbox lautsprecher01 und KI-Assistent FRIDAY auf CT 105
Diese Funktionen nicht ohne End-to-End-Test als fertig bezeichnen.


6. MQTT

Broker, Port und Zugangsdaten werden aus .env gelesen.
Standardport: 1883. Die ESP-Geräte kommunizieren lokal mit dem Pi;
die Serverarchitektur sieht den zentralen MQTT-Broker auf CT 101 vor.

Sensor-Topics:
haus/sensor/temp01
haus/sensor/feuchte01
haus/sensor/luft01
haus/sensor/regen01
haus/sensor/abstand01
haus/sensor/co201 (vorbereitet)
haus/sensor/hell01 (vorbereitet)

Lichtzonen gemäß Norm v0.4:
schlafzimmer, wohnkueche, dachterrasse, pavillon
Sammelsteuerung: alle (in der App als einzelne Zonenbefehle umgesetzt)

Befehl: haus/licht/<zone>/set
Status: haus/licht/<zone>/state
Beispiel-Payload:
{"an":true,"farbe":"#FF8800","helligkeit":40,"effekt":"statisch","quelle":"app"}

Normierte Effekte:
statisch, pulsieren, lauflicht, farbverlauf, regenbogen, musik, aus

Kamera:
haus/kamera/kamera01/set
haus/kamera/kamera01/state
haus/telemetrie/esp-cam

Statusanzeigen unterscheiden zwischen bestätigt, veraltet, unbekannt
und auf Bestätigung wartend. Ein angenommener MQTT-Befehl ist keine
Bestätigung der Hardwareausführung. Statusgültigkeit derzeit vorläufig 120 s.


7. Raspberry Pi Vorbereitung (PI-SMART)

Grundpakete nach Bedarf:
sudo apt update
sudo apt install python3-pip python3-venv mosquitto-clients

Nur wenn der Raspberry Pi selbst den MQTT-Broker betreibt:
sudo apt install mosquitto
sudo systemctl status mosquitto --no-pager

Ein eigener MariaDB-Server auf dem Raspberry Pi ist für die aktuelle
Zielarchitektur nicht erforderlich. Die zentrale Datenbank liegt auf CT 102.


8. Kamera

Die Kamera-Streamadresse wird über CAMERA_STREAM_URL in .env festgelegt.
Keine echten Zugangsdaten oder interne Kameraadressen ins öffentliche Repo schreiben.
Die Anzeige verwendet aktuelle MQTT-Bildfreigaben und kennzeichnet alte
Retained-Meldungen als veraltet. Bei fehlender aktueller Bestätigung
wird der Stream nicht als verfügbar behauptet.

Die bisherige direkte HTML-Einbettung kann Kamera-Zugangsdaten an den Browser
weitergeben. Für einen späteren Mehrbenutzerbetrieb ist ein serverseitiger
Stream-Proxy als Sicherheitsverbesserung zu prüfen.


9. Datenbank, Server und Benutzeranmeldung

CT 101: zentraler MQTT-Broker
CT 102: MariaDB (Datenbank smarthome)
CT 103: Streamlit-Zielanwendung; bestehende Flask-Umgebung getrennt behandeln
CT 105: geplanter KI-Dienst FRIDAY

Der Speicherdienst übernimmt das Speichern der Sensordaten. Die App liest
aktuelle und historische Werte; Alarmquittierung und Schaltprotokoll sind
softwareseitig vorbereitet. Die produktive MariaDB-Anbindung ist noch zu testen.

Die App besitzt eine vorbereitete bcrypt-Anmeldung über die Tabelle benutzer.
Rollen: admin und bewohner dürfen Licht steuern; gast darf nur lesen.
Auf PI-SMART ist der Login bei DB_ENABLED=false deaktiviert.

CT103-STREAMLIT ist gemäß Norm v0.4 für Port 8000 vorgesehen.
Die bestehende Flask-Konfiguration darf nicht unkontrolliert überschrieben
werden. Deployment, Firewall, WireGuard-Zugriff und tatsächliche Portbelegung
müssen vor der Umstellung auf CT 103 geprüft werden.


10. Aktueller Projektstatus

Bereits softwareseitig umgesetzt und auf dem Pi gestartet:
- Streamlit-Dashboard, Navigation, Sensorübersicht und Kameraansicht
- MQTT-Client für Sensoren, Lichtzonen und Kamerasteuerung
- Statusprüfung für veraltete Retained-Meldungen
- Vier Lichtzonen gemäß Norm v0.4 und Sammelsteuerung
- MariaDB-Zugriffsschicht, Analytics-Ansicht, Login und Alarmquittierung vorbereitet
- systemd-Dienst smarthome.service

Noch offen bzw. nicht abschließend getestet:
- Neue ESP32-Hardware, vier Lichtzonen, Farben, Helligkeit und Effekte
- Kamera und Sensorik nach Wiederanschluss der Hardware
- MariaDB-Zugriff auf CT 103, historische Diagramme, Alarmquittierung
- Login, Rollen und Schaltprotokoll mit produktiven Datenbankbenutzern
- Tests aus der Simulationsphase aktualisieren
- Ausstehende MQTT-Befehle mit Timeout behandeln
- CT103-Streamlit-Deployment, VPN/Firewall und sichere Streambereitstellung
- Zusätzliche Aktoren, Szenen und FRIDAY-Anbindung gemäß Norm v0.4


11. Wichtige Dateien

main.py                 Startpunkt, Sitzung und gemeinsame Ressourcen
config.py               Konfiguration aus .env
mqtt/mqtt_client.py      MQTT, JSON-Nachrichten, Status und Befehle
hardware/sensors.py     Livewerte aus MQTT
hardware/leds.py        Zonenbefehle an den ESP32
hardware/camera.py      Kamera-Hardwareabstraktion und Stream-URL
services/               Geschäftslogik und Datenverarbeitung
controllers/            Schnittstelle zwischen View und Service
views/                  Streamlit-Benutzeroberfläche, Login und Analytics
database/database.py    MariaDB-Abfragen, Login, Alarme und Schaltprotokoll
database/schema.sql     Alte SQLite-Vorlage; NICHT auf CT 102 ausführen
scripts/                Hintergrundskripte, Funktion noch prüfen
tests/                  Tests aus der Simulationsphase, Anpassung ausstehend
requirements.txt        Python-Abhängigkeiten für pip
