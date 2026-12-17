import streamlit as st

from config import Config


def show_notifications(alert_controller):

    st.title("🔔 Warnmeldungen")

    # --------------------------------------------------
    # 1. Lokale Warnmeldungen
    # --------------------------------------------------

    st.subheader("Lokale Warnmeldungen")

    alerts = alert_controller.get_alerts()

    if not alerts:
        st.info("Keine lokalen Warnmeldungen vorhanden.")

    else:

        for alert in reversed(alerts):

            with st.container(border=True):

                st.write(alert["message"])

                st.caption(
                    f"Zeit: {alert['timestamp']} | "
                    f"Status: "
                    f"{'Gelesen' if alert['is_read'] else 'Ungelesen'}"
                )

                if not alert["is_read"]:

                    if st.button(
                        "Als gelesen markieren",
                        key=f"read_{alert['id']}"
                    ):

                        alert_controller.mark_as_read(
                            alert["id"]
                        )

                        st.rerun()

    # --------------------------------------------------
    # 2. MariaDB-Alarme
    # --------------------------------------------------

    if not Config.DB_ENABLED:
        return

    st.divider()

    st.subheader("Zentrale Alarme (MariaDB)")

    database_alerts = alert_controller.get_database_alerts()

    if not database_alerts:

        st.info(
            "Keine offenen Datenbankalarme vorhanden."
        )

        return

    user_id = st.session_state.get("benutzer_id")

    for alert in database_alerts:

        with st.container(border=True):

            st.write(
                f"**{alert['stufe'].upper()}** "
                f"– {alert['text']}"
            )

            st.caption(
                f"Typ: {alert['typ']} | "
                f"Zeit: {alert['zeit']}"
            )

            if user_id is None:

                st.warning(
                    "Zum Quittieren ist eine "
                    "Benutzeranmeldung erforderlich."
                )

                continue

            if st.button(
                "Alarm quittieren",
                key=f"ack_{alert['alarm_id']}"
            ):

                success = (
                    alert_controller.acknowledge_database_alert(
                        alert["alarm_id"],
                        user_id
                    )
                )

                if success:

                    st.toast(
                        "Alarm wurde quittiert."
                    )

                    st.rerun()

                else:

                    st.error(
                        "Alarm konnte nicht "
                        "quittiert werden."
                    )
