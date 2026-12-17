import streamlit as st


ANIMATIONS = [
    "Keine",
    "Pulsieren",
    "Lauflicht",
    "Farbverlauf",
    "Regenbogen",
    "Weihnachten",
    "Blinken",
    "Automatik",
    "Aus"
]

EFFECT_MAPPING = {
    "statisch": "Keine",
    "pulsieren": "Pulsieren",
    "lauflicht": "Lauflicht",
    "farbverlauf": "Farbverlauf",
    "regenbogen": "Regenbogen",
    "weihnachten": "Weihnachten",
    "blinken": "Blinken",
    "automatik": "Automatik",
    "aus": "Aus"
}


def show_lighting(light_controller):

    st.title("💡 Lichtsteuerung")

    st.caption(
        "Steuerung der SK6812-RGBW-Beleuchtung "
        "über ESP32 und MQTT."
    )

    can_control = light_controller.can_control_lights()

    if not can_control:

        st.info(
            "Du bist als Gast angemeldet. "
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

    for light_id, light in lights.items():

        with st.expander(
            light["name"],
            expanded=True
        ):

            enabled = light.get("enabled", False)
            brightness = light.get("brightness", 100)
            color = light.get("color", "#FFFFFF")
            current_effect = light.get("animation")

            st.write(
                "Status:",
                "🟢 Eingeschaltet"
                if enabled
                else "⚫ Ausgeschaltet"
            )

            st.caption(
                f"Aktueller Effekt: "
                f"{current_effect or 'Keine'}"
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Einschalten",
                    key=f"on_{light_id}",
                    use_container_width=True,
                    disabled=not can_control
                ):

                    light_controller.turn_on(light_id)

                    st.toast(
                        f"{light['name']} eingeschaltet."
                    )

            with col2:

                if st.button(
                    "Ausschalten",
                    key=f"off_{light_id}",
                    use_container_width=True,
                    disabled=not can_control
                ):

                    light_controller.turn_off(light_id)

                    st.toast(
                        f"{light['name']} ausgeschaltet."
                    )

            st.divider()

            st.subheader("Helligkeit")

            brightness = st.slider(
                "Helligkeit in %",
                min_value=0,
                max_value=100,
                value=int(brightness),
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
                        f"Helligkeit auf "
                        f"{brightness} % gesetzt."
                    )

                else:

                    st.error(
                        "Helligkeit konnte nicht "
                        "übertragen werden."
                    )

            st.divider()

            st.subheader("Farbsteuerung")

            color = st.color_picker(
                "LED-Farbe auswählen",
                value=color,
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
                        f"Farbe {color.upper()} "
                        f"übertragen."
                    )

                else:

                    st.error(
                        "Farbe konnte nicht "
                        "übertragen werden."
                    )

            st.divider()

            st.subheader("Lichtanimationen")

            effect_key = (
                str(current_effect).lower()
                if current_effect
                else "statisch"
            )

            selected_effect = EFFECT_MAPPING.get(
                effect_key,
                "Keine"
            )

            animation = st.selectbox(
                "Animation auswählen",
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
                        f"Animation '{animation}' "
                        f"übertragen."
                    )

                else:

                    st.error(
                        "Animation konnte nicht "
                        "übertragen werden."
                    )

            st.divider()

            st.caption(
                "Die tatsächlichen LED-Zustände "
                "werden über MQTT empfangen und "
                "regelmäßig aktualisiert."
            )
