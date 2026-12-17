import logging

import pandas as pd
import streamlit as st

from config import Config


logger = logging.getLogger(__name__)


SENSOR_TYPES = {
    "Temperatur": "temperature",
    "Luftfeuchtigkeit": "humidity",
    "Luftqualität": "air_quality",
    "Regen": "rain",
    "Abstand": "distance"
}


def show_analytics(sensor_controller=None):

    st.title("📊 Datenanalyse")

    st.caption(
        "Historische Sensormesswerte "
        "aus der SmartHome-Datenbank."
    )

    if not Config.DB_ENABLED:

        st.info(
            "Die Datenbankanbindung ist aktuell "
            "deaktiviert. Historische Messwerte "
            "stehen erst nach Aktivierung "
            "der MariaDB-Verbindung zur Verfügung."
        )

        return

    if sensor_controller is None:

        st.warning(
            "Der SensorController wurde "
            "nicht übergeben."
        )

        return

    st.subheader("Messwerte auswählen")

    selected_sensor = st.selectbox(
        "Sensor",
        list(SENSOR_TYPES.keys())
    )

    sensor_type = SENSOR_TYPES[selected_sensor]

    limit = st.select_slider(
        "Anzahl der Messwerte",
        options=[
            25,
            50,
            100,
            250,
            500,
            1000
        ],
        value=100
    )

    try:

        history = sensor_controller.get_sensor_history(
            sensor_type,
            limit
        )

    except Exception:

        logger.exception(
            "Fehler beim Abrufen der Sensordaten."
        )

        st.error(
            "Die historischen Messwerte "
            "konnten nicht geladen werden."
        )

        return

    if not history:

        st.info(
            "Für diesen Sensor sind noch "
            "keine historischen Messwerte vorhanden."
        )

        return

    df = pd.DataFrame(history)

    required_columns = {
        "zeit",
        "wert"
    }

    if not required_columns.issubset(df.columns):

        st.error(
            "Die Datenbank liefert nicht "
            "das erwartete Datenformat."
        )

        return

    df["zeit"] = pd.to_datetime(
        df["zeit"],
        errors="coerce",
        utc=True
    )

    df["wert"] = pd.to_numeric(
        df["wert"],
        errors="coerce"
    )

    df = df.dropna(
        subset=[
            "zeit",
            "wert"
        ]
    )

    df = df.sort_values("zeit")

    if df.empty:

        st.warning(
            "Keine gültigen Messwerte vorhanden."
        )

        return

    df["zeit"] = (
        df["zeit"]
        .dt.tz_convert("Europe/Berlin")
    )

    st.subheader(
        f"{selected_sensor}: Verlauf"
    )

    st.line_chart(
        df.set_index("zeit")["wert"]
    )

    st.subheader("Statistik")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Minimum",
            round(df["wert"].min(), 2)
        )

    with col2:

        st.metric(
            "Maximum",
            round(df["wert"].max(), 2)
        )

    with col3:

        st.metric(
            "Durchschnitt",
            round(df["wert"].mean(), 2)
        )

    st.subheader("Messwerttabelle")

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
    )
