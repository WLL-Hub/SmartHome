import streamlit as st


def show_dashboard(
    sensor_controller,
    light_controller
):

    st.title(
        "🏠 Smart Home Dashboard"
    )

    st.write(
        "Willkommen in deiner Smart-Home-Zentrale!"
    )

    sensor_controller.update_sensors()

    if st.button(
        "Sensorwerte aktualisieren"
    ):
        sensor_controller.update_sensors()
        st.rerun()

    values = sensor_controller.get_values()

    col1, col2, col3 = st.columns(3)

    temperature = values.get(
        "temperature",
        {}
    ).get(
        "value"
    )

    humidity = values.get(
        "humidity",
        {}
    ).get(
        "value"
    )

    air = values.get(
        "air_quality",
        {}
    ).get(
        "value"
    )

    col1.metric(
        "🌡️ Temperatur",
        (
            f"{temperature} °C"
            if temperature is not None
            else "--"
        )
    )

    col2.metric(
        "💧 Luftfeuchtigkeit",
        (
            f"{humidity} %"
            if humidity is not None
            else "--"
        )
    )

    col3.metric(
        "🌬️ Luftqualität",
        (
            f"{air} ppm"
            if air is not None
            else "--"
        )
    )

    st.divider()

    st.subheader(
        "Beleuchtung"
    )

    lights = (
        light_controller.get_all_lights()
    )

    for light_id, light in lights.items():

        status = (
            "🟢 An"
            if light["enabled"]
            else "⚫ Aus"
        )

        st.write(
            f"**{light['name']}**: {status}"
        )

    st.divider()

    st.subheader(
        "Sensorwarnungen"
    )

    warnings = sensor_controller.check_warnings()

    if warnings:

        for warning in warnings:
            st.warning(warning)

    else:

        st.success(
            "Alle Sensorwerte im normalen Bereich."
        )
