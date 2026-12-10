import streamlit as st


def show_notifications(alert_controller):

    st.title("🔔 Warnmeldungen")

    alerts = alert_controller.get_alerts()

    if not alerts:
        st.info("Keine Warnmeldungen vorhanden.")
        return

    for alert in reversed(alerts):

        with st.container(border=True):

            st.write(alert["message"])

            st.caption(
                f"Zeit: {alert['timestamp']} | "
                f"Status: {'Gelesen' if alert['is_read'] else 'Ungelesen'}"
            )

            if not alert["is_read"]:

                if st.button(
                    "Als gelesen markieren",
                    key=f"read_{alert['id']}"
                ):
                    alert_controller.mark_as_read(alert["id"])
                    st.rerun()