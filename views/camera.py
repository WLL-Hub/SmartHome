import html
import streamlit as st


def show_camera(camera_controller):

    st.title("📷 Kameraüberwachung")

    # Kamerasteuerung
    st.subheader("Kamerasteuerung")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button(
            "LIVE",
            use_container_width=True
        ):
            if camera_controller.activate():
                st.toast("LIVE-Befehl gesendet.")
            else:
                st.error("LIVE-Befehl fehlgeschlagen.")

    with col2:
        if st.button(
            "AUTO",
            use_container_width=True
        ):
            if camera_controller.set_auto_mode():
                st.toast("AUTO-Befehl gesendet.")
            else:
                st.error("AUTO-Befehl fehlgeschlagen.")

    with col3:
        if st.button(
            "AUS",
            use_container_width=True
        ):
            if camera_controller.deactivate():
                st.toast("AUS-Befehl gesendet.")
            else:
                st.error("AUS-Befehl fehlgeschlagen.")

    st.caption(
        "LIVE: Dauerhafte Bildfreigabe | "
        "AUTO: Bild bei Annäherung | "
        "AUS: Kamera deaktiviert"
    )

    st.divider()

    # Blitzsteuerung
    st.subheader("Blitzsteuerung")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Blitz einschalten",
            use_container_width=True
        ):
            if camera_controller.set_blitz(True):
                st.toast("Blitzbefehl gesendet.")
            else:
                st.error("Blitzbefehl fehlgeschlagen.")

    with col2:
        if st.button(
            "Blitz ausschalten",
            use_container_width=True
        ):
            if camera_controller.set_blitz(False):
                st.toast("Blitzbefehl gesendet.")
            else:
                st.error("Blitzbefehl fehlgeschlagen.")

    st.divider()

    # Automatische Statusaktualisierung
    show_camera_status(camera_controller)


@st.fragment(run_every="2s")
def show_camera_status(camera_controller):

    status = camera_controller.get_status()
    telemetry = camera_controller.get_telemetry()

    mode = status.get("mode")
    ready = status.get("ready")
    image_enabled = status.get("image_enabled")

    # Kamerastatus
    st.subheader("Kamerastatus")

    if mode == "live":

        if image_enabled is True:
            st.success(
                "Kamera: LIVE - Bild freigegeben"
            )
        else:
            st.warning(
                "Kamera: LIVE - Bild gesperrt"
            )

    elif mode == "auto":

        st.info(
            "Kamera: Automatische Überwachung"
        )

    elif mode == "aus":

        st.warning(
            "Kamera: AUS"
        )

    else:

        st.warning(
            "Warte auf aktuellen MQTT-Kamerastatus."
        )

    if ready is False:
        st.error(
            "Die Kamera meldet einen Hardwarefehler."
        )

    # Blitzstatus
    flash = status.get("flash")

    if flash is True:
        st.write("Blitzstatus: An")

    elif flash is False:
        st.write("Blitzstatus: Aus")

    else:
        st.write("Blitzstatus: Unbekannt")

    st.divider()

    # Kameravorschau
    st.subheader("Kamera-Vorschau")

    if image_enabled is True:

        stream_url = camera_controller.get_stream()

        if stream_url:

            safe_url = html.escape(
                stream_url,
                quote=True
            )

            # Einzeiliges HTML verhindert,
            # dass Streamlit den HTML-Code als Text anzeigt.
            st.markdown(
                f'<img src="{safe_url}" '
                f'style="width:100%;max-width:100%;" '
                f'alt="ESP32-CAM Livestream">',
                unsafe_allow_html=True
            )

        else:

            st.warning(
                "Keine Kamera-Stream-URL verfügbar."
            )

    elif mode == "auto":

        st.info(
            "Automatische Überwachung aktiv. "
            "Das Kamerabild erscheint bei "
            "einer erkannten Annäherung."
        )

    elif mode == "aus":

        st.info(
            "Kamera derzeit ausgeschaltet."
        )

    else:

        st.info(
            "Warte auf Bildfreigabe."
        )

    st.divider()

    # Überwachungsinformationen
    st.subheader("Überwachungsinformationen")

    col1, col2 = st.columns(2)

    with col1:

        trigger_count = status.get(
            "trigger_count"
        )

        st.metric(
            "Auslösungen",
            trigger_count
            if trigger_count is not None
            else "--"
        )

    with col2:

        st.metric(
            "Bildfreigabe",
            (
                "Aktiv"
                if image_enabled is True
                else "Gesperrt"
                if image_enabled is False
                else "Unbekannt"
            )
        )

    if status.get("motion_detected"):
        st.warning(
            "Annäherung erkannt!"
        )

    last_event = camera_controller.get_last_event()

    if last_event:

        with st.expander(
            "Letztes Kameraereignis"
        ):
            st.json(last_event)

    st.divider()

    # ESP32-CAM Telemetrie
    st.subheader(
        "ESP32-CAM Systeminformationen"
    )

    if telemetry:

        col1, col2, col3 = st.columns(3)

        with col1:

            rssi = telemetry.get("rssi")

            st.metric(
                "WLAN-Signal",
                f"{rssi} dBm"
                if rssi is not None
                else "--"
            )

        with col2:

            heap = telemetry.get("heap")

            st.metric(
                "Freier Speicher",
                f"{heap / 1024:.1f} KB"
                if isinstance(heap, (int, float))
                else "--"
            )

        with col3:

            uptime = telemetry.get(
                "uptime_s"
            )

            st.metric(
                "Laufzeit",
                f"{int(uptime // 60)} Minuten"
                if isinstance(uptime, (int, float))
                else "--"
            )

        if telemetry.get("zeit"):

            st.caption(
                "Letzte Kamerameldung: "
                f"{telemetry['zeit']}"
            )

    else:

        st.info(
            "Noch keine Telemetriedaten empfangen."
        )
