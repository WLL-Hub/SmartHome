# Vorbereitung für die Datenbank. Die eigentlichen SQL-Abfragen
# werden vorerst bewusst deaktiviert.

import logging

import bcrypt
import pymysql

from config import Config


logger = logging.getLogger(__name__)


class DatabaseManager:

    def __init__(self, database_path=None):

        # database_path bleibt für alte Aufrufe erhalten.
        # MariaDB verwendet stattdessen die Config-Werte.

        self.connected = False

    def connect(self):

        if not Config.DB_ENABLED:
            logger.info(
                "MariaDB ist deaktiviert."
            )
            return False

        try:

            connection = pymysql.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                database=Config.DB_NAME,
                charset="utf8mb4",
                autocommit=True,
                connect_timeout=5,
                cursorclass=pymysql.cursors.DictCursor
            )

            connection.close()

            self.connected = True
            return True

        except pymysql.MySQLError as error:

            logger.error(
                "MariaDB-Verbindung fehlgeschlagen: %s",
                error
            )

            self.connected = False
            return False

    def initialize(self):

        # CT 102 besitzt bereits eine Datenbankstruktur.
        # Keine Tabellen automatisch erstellen.

        return self.connect()

    def execute_query(self, query, params=()):

        if not Config.DB_ENABLED:
            return []

        connection = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            autocommit=True,
            connect_timeout=5,
            cursorclass=pymysql.cursors.DictCursor
        )

        try:

            with connection.cursor() as cursor:

                cursor.execute(query, params)

                if cursor.description:
                    return cursor.fetchall()

                return cursor.rowcount

        finally:

            connection.close()

    def get_current_sensor_values(self):

        return self.execute_query(
            """
            SELECT
                sensor_id,
                typ,
                ort,
                einheit,
                wert,
                zeit
            FROM v_aktuelle_werte
            """
        )

    def get_sensor_history(
        self,
        sensor_id,
        limit=100
    ):

        limit = max(1, min(int(limit), 1000))

        return self.execute_query(
            """
            SELECT
                sensor_id,
                zeit,
                wert
            FROM messwerte
            WHERE sensor_id = %s
            ORDER BY zeit DESC
            LIMIT %s
            """,
            (sensor_id, limit)
        )

    def get_sensor_data(self, sensor_type=None):

        if sensor_type is None:
            return self.get_current_sensor_values()

        return self.execute_query(
            """
            SELECT
                sensor_id,
                typ,
                ort,
                einheit,
                wert,
                zeit
            FROM v_aktuelle_werte
            WHERE typ = %s
            """,
            (sensor_type,)
        )

    def get_alerts(self):

        return self.execute_query(
            """
            SELECT
                alarm_id,
                zeit,
                typ,
                stufe,
                text
            FROM alarme
            WHERE quittiert = FALSE
            ORDER BY zeit DESC
            LIMIT 50
            """
        )

    def acknowledge_alert(
        self,
        alarm_id,
        user_id
    ):

        return self.execute_query(
            """
            UPDATE alarme
            SET
                quittiert = TRUE,
                quittiert_von = %s
            WHERE alarm_id = %s
            """,
            (user_id, alarm_id)
        )

    def authenticate_user(
        self,
        username,
        password
    ):

        users = self.execute_query(
            """
            SELECT
                benutzer_id,
                name,
                rolle,
                passwort_hash
            FROM benutzer
            WHERE name = %s
            """,
            (username,)
        )

        if not users:
            return None

        user = users[0]

        stored_hash = user["passwort_hash"]

        if isinstance(stored_hash, str):
            stored_hash = stored_hash.encode()

        if bcrypt.checkpw(
            password.encode(),
            stored_hash
        ):

            return {
                "id": user["benutzer_id"],
                "name": user["name"],
                "role": user["rolle"]
            }

        return None

    def log_switch_command(
        self,
        user_id,
        target,
        command
    ):

        return self.execute_query(
            """
            INSERT INTO schaltprotokoll
                (
                    zeit,
                    quelle,
                    benutzer_id,
                    ziel,
                    befehl
                )
            VALUES
                (
                    UTC_TIMESTAMP(),
                    'app',
                    %s,
                    %s,
                    %s
                )
            """,
            (
                user_id,
                target,
                command
            )
        )

    def save_sensor_data(self, sensor_data):

        # Der Speicherdienst auf CT 103 übernimmt
        # bereits die Speicherung der Messwerte.

        logger.info(
            "Sensordaten werden vom CT103-Speicherdienst gespeichert."
        )

        return False

    def save_alert(self, alert):

        # Alarme werden vom Speicherdienst erzeugt.

        logger.info(
            "Alarme werden vom CT103-Speicherdienst verwaltet."
        )

        return False

    def close(self):

        self.connected = False
