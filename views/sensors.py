import streamlit as st


def show_sensors(
    sensor_controller
):

    st.title(
        "🌡️ Sensorübersicht"
    )

    sensor_controller.update_sensors()

    if st.button(
        "Messwerte erfassen"
    ):
        sensor_controller.update_sensors()
        st.rerun()

    values = sensor_controller.get_values()

    if not values:

        st.info(
            "Noch keine Messwerte vorhanden."
        )

        return

    for name, sensor in values.items():

        value = sensor["value"]

        if name == "temperature":

            st.metric(
                "Temperatur",
                (
                    f"{value} °C"
                    if value is not None
                    else "--"
                )
            )

        elif name == "humidity":

            st.metric(
                "Luftfeuchtigkeit",
                (
                    f"{value} %"
                    if value is not None
                    else "--"
                )
            )

        elif name == "air_quality":

            st.metric(
                "Luftqualität",
                (
                    f"{value} ppm"
                    if value is not None
                    else "--"
                )
            )

        elif name == "rain":

            if value is None:

                st.metric(
                    "Regensensor",
                    "--"
                )

            else:

                st.metric(
                    "Regensensor",
                    (
                        "Regen"
                        if value
                        else "Trocken"
                    )
                )

        elif name == "distance":

            st.metric(
                "Abstand",
                (
                    f"{value} cm"
                    if value is not None
                    else "--"
                )
            )

        st.caption(
            f"Sensor-ID: {sensor['sensor_id']} | "
            f"Zeit: {sensor['timestamp']}"
        )
