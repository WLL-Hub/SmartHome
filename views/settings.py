import streamlit as st
from config import Config


def show_settings():

    st.title("⚙️ Systemeinstellungen")

    st.subheader("Sensorgrenzwerte")

    humidity = st.number_input(
        "Maximale Luftfeuchtigkeit (%)",
        min_value=0,
        max_value=100,
        value=Config.HUMIDITY_LIMIT
    )

    temperature = st.number_input(
        "Maximale Temperatur (°C)",
        min_value=0,
        max_value=60,
        value=Config.TEMPERATURE_LIMIT
    )

    air_quality = st.number_input(
        "CO₂-Grenzwert (ppm)",
        min_value=0,
        max_value=5000,
        value=Config.CO2_LIMIT
    )

    if st.button("Einstellungen übernehmen"):

        Config.HUMIDITY_LIMIT = humidity
        Config.TEMPERATURE_LIMIT = temperature
        Config.CO2_LIMIT = air_quality

        st.success("Einstellungen übernommen!")

    st.divider()

    st.subheader("Systeminformationen")

    st.write("Anwendung:", Config.APP_NAME)
    st.write("Simulation:", Config.SIMULATION_MODE)
    st.write("Datenbank:", Config.DATABASE_PATH)