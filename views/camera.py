import streamlit as st


def show_camera(camera_controller):

    st.title("📷 Kameraüberwachung")

    status = camera_controller.get_status()

    st.write(
        "Kamerastatus:",
        "🟢 Aktiv" if status["active"]
        else "🔴 Inaktiv"
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Kamera aktivieren"
        ):
            camera_controller.activate()
            st.rerun()

    with col2:

        if st.button(
            "Kamera deaktivieren"
        ):
            camera_controller.deactivate()
            st.rerun()

    st.divider()

    st.subheader("Kamera-Vorschau")

    if status["active"]:

        stream_url = (
            camera_controller.get_stream()
        )

        st.markdown(
            f"""
            <img
                src="{stream_url}"
                width="100%">
            """,
            unsafe_allow_html=True
        )

    else:

        st.info(
            "Kamera derzeit deaktiviert."
        )

    if status["motion_detected"]:

        st.warning(
            "Annäherung erkannt!"
        )

    st.write(
        "Aufnahme aktiv:",
        status["recording"]
    )
