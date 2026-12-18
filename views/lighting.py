import streamlit as st


ANIMATIONS = [
    "Keine",
    "Pulsieren",
    "Lauflicht",
    "Farbverlauf",
    "Regenbogen",
    "Musik",
    "Aus"
]

EFFECT_MAPPING = {
    "statisch": "Keine",
    "pulsieren": "Pulsieren",
    "lauflicht": "Lauflicht",
    "farbverlauf": "Farbverlauf",
    "regenbogen": "Regenbogen",
    "musik": "Musik",
    "aus": "Aus"
}


def show_lighting(light_controller):

    st.title("💡 Lichtsteuerung")

    st.caption(
        "Vier SK6812-RGBW-Lichtzonen gemäß "
        "Smarthome-Norm v0.4."
    )

    can_control = light_controller.can_control_lights()

    if not can_control:
        st.info(
            "Du kannst die Lichtzustände ansehen, "
            "aber nicht verändern."
        )

    show_lighting_controls(
        light_controller,
        can_control
    )


@st.fragment(run_every="3s")
def show_lighting_controls(
    light_controller,
    can_control
):

    lights = light_controller.get_all_lights()

    # Sammelsteuerung
    st.subheader("Gesamte Beleuchtung")

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Alle einschalten",
            key="all_lights_on",
            use_container_width=True,
            disabled=not can_control
        ):

            success = light_controller.turn_on("alle")

            if success:
                st.toast(
                    "Einschaltbefehle wurden übertragen."
                )
            else:
                st.error(
                    "Mindestens ein Einschaltbefehl "
                    "konnte nicht übertragen werden."
                )

    with col2:

        if st.button(
            "Alle ausschalten",
            key="all_lights_off",
            use_container_width=True,
            disabled=not can_control
        ):

            success = light_controller.turn_off("alle")

            if success:
                st.toast(
                    "Ausschaltbefehle wurden übertragen."
                )
            else:
                st.error(
                    "Mindestens ein Ausschaltbefehl "
                    "konnte nicht übertragen werden."
                )

    st.divider()
    st.subheader("Lichtzonen")

    for light_id, light in lights.items():

        with st.expander(
            light["name"],
            expanded=True
        ):

            connection_status = light.get(
                "connection_status",
                "unbekannt"
            )

            pending = light.get(
                "command_pending",
                False
            )

            fresh = light.get(
                "status_fresh",
                False
            )

            last_device_time = light.get(
                "last_device_time"
            )

            if pending:

                st.warning(
                    "Befehl gesendet. "
                    "Warte auf Bestätigung durch den ESP32."
                )

            elif fresh:

                enabled = light.get(
                    "enabled",
                    False
                )

                st.success(
                    "Bestätigter Zustand: "
                    + (
                        "Eingeschaltet"
                        if enabled
                        else "Ausgeschaltet"
                    )
                )

            elif connection_status == "veraltet":

                st.warning(
                    "Der letzte gemeldete Lichtzustand "
                    "ist veraltet."
                )

            else:

                st.info(
                    "Noch kein aktueller Lichtzustand "
                    "vom ESP32 empfangen."
                )

            if last_device_time is not None:

                st.caption(
                    "Letzte Gerätemeldung: "
                    f"{last_device_time.astimezone().strftime('%d.%m.%Y %H:%M:%S')}"
                )

            # Ein/Aus
            col_on, col_off = st.columns(2)

            with col_on:

                if st.button(
                    "Einschalten",
                    key=f"on_{light_id}",
                    use_container_width=True,
                    disabled=not can_control
                ):

                    success = light_controller.turn_on(
                        light_id
                    )

                    if success:
                        st.toast(
                            "Einschaltbefehl übertragen."
                        )
                    else:
                        st.error(
                            "Einschaltbefehl fehlgeschlagen."
                        )

            with col_off:

                if st.button(
                    "Ausschalten",
                    key=f"off_{light_id}",
                    use_container_width=True,
                    disabled=not can_control
                ):

                    success = light_controller.turn_off(
                        light_id
                    )

                    if success:
                        st.toast(
                            "Ausschaltbefehl übertragen."
                        )
                    else:
                        st.error(
                            "Ausschaltbefehl fehlgeschlagen."
                        )

            st.divider()

            # Helligkeit
            brightness = st.slider(
                "Helligkeit in %",
                min_value=0,
                max_value=100,
                value=int(
                    light.get("brightness", 100)
                ),
                key=f"brightness_{light_id}",
                disabled=not can_control
            )

            if st.button(
                "Helligkeit übernehmen",
                key=f"b_{light_id}",
                use_container_width=True,
                disabled=not can_control
            ):

                success = light_controller.set_brightness(
                    light_id,
                    brightness
                )

                if success:
                    st.toast(
                        "Helligkeitsbefehl übertragen."
                    )
                else:
                    st.error(
                        "Helligkeitsbefehl fehlgeschlagen."
                    )

            st.divider()

            # Farbe
            color = st.color_picker(
                "LED-Farbe",
                value=light.get(
                    "color",
                    "#FFFFFF"
                ),
                key=f"color_{light_id}",
                disabled=not can_control
            )

            if st.button(
                "Farbe übernehmen",
                key=f"c_{light_id}",
                use_container_width=True,
                disabled=not can_control
            ):

                success = light_controller.set_color(
                    light_id,
                    color
                )

                if success:
                    st.toast(
                        "Farbbefehl übertragen."
                    )
                else:
                    st.error(
                        "Farbbefehl fehlgeschlagen."
                    )

            st.divider()

            # Animationen
            effect_key = str(
                light.get("animation") or "statisch"
            ).lower()

            selected_effect = EFFECT_MAPPING.get(
                effect_key,
                "Keine"
            )

            animation = st.selectbox(
                "Lichtanimation",
                ANIMATIONS,
                index=ANIMATIONS.index(
                    selected_effect
                ),
                key=f"animation_{light_id}",
                disabled=not can_control
            )

            if st.button(
                "Animation übernehmen",
                key=f"a_{light_id}",
                use_container_width=True,
                disabled=not can_control
            ):

                success = light_controller.set_animation(
                    light_id,
                    animation
                )

                if success:
                    st.toast(
                        "Animationsbefehl übertragen."
                    )
                else:
                    st.error(
                        "Animationsbefehl fehlgeschlagen."
                    )

            st.caption(
                "Die Anzeige unterscheidet zwischen "
                "MQTT-Befehl und bestätigtem Gerätezustand."
            )
