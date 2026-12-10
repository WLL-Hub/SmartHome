import streamlit as st


def show_lighting(light_controller):

    st.title("💡 Lichtsteuerung")

    lights = light_controller.get_all_lights()

    for light_id, light in lights.items():

        with st.expander(light["name"], expanded=True):

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Einschalten", key=f"on_{light_id}"):
                    light_controller.turn_on(light_id)
                    st.rerun()

            with col2:
                if st.button("Ausschalten", key=f"off_{light_id}"):
                    light_controller.turn_off(light_id)
                    st.rerun()

            brightness = st.slider(
                "Helligkeit",
                0,
                100,
                light["brightness"],
                key=f"brightness_{light_id}"
            )

            if st.button("Helligkeit übernehmen", key=f"b_{light_id}"):
                light_controller.set_brightness(light_id, brightness)
                st.success("Helligkeit geändert!")

            color = st.color_picker(
                "LED-Farbe",
                light["color"],
                key=f"color_{light_id}"
            )

            if st.button("Farbe übernehmen", key=f"c_{light_id}"):
                light_controller.set_color(light_id, color)
                st.success("Farbe geändert!")

            animation = st.selectbox(
                "Lichtanimation",
                ["Keine", "Regenbogen", "Pulsieren", "Blinken"],
                key=f"animation_{light_id}"
            )

            if st.button("Animation starten", key=f"a_{light_id}"):
                light_controller.set_animation(light_id, animation)
                st.success(f"Animation {animation} ausgewählt!")