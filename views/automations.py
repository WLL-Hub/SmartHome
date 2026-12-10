import streamlit as st


def show_automations(automation_service):

    st.title("⚙️ Automatisierungen")

    enabled = st.toggle(
        "Automatisierungen aktivieren",
        value=automation_service.enabled
    )

    automation_service.set_enabled(enabled)

    st.divider()

    st.subheader("Verfügbare Automatisierungen")

    st.write("💧 Warnung bei hoher Luftfeuchtigkeit")
    st.write("🌧️ Erkennung von Regen")
    st.write("🌬️ Lüftungsempfehlung bei schlechter Luft")
    st.write("📷 Annäherungserkennung für die Kamera")

    if st.button("Automatisierungen jetzt prüfen"):
        automation_service.execute_automation()
        st.success("Automatisierungen wurden ausgeführt.")