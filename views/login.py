import logging

import streamlit as st


logger = logging.getLogger(__name__)


def show_login(database):

    st.title("Smart Home")
    st.subheader("Benutzeranmeldung")

    if database is None:
        st.error(
            "Die Datenbankverbindung ist nicht verfügbar. "
            "Eine Anmeldung ist momentan nicht möglich."
        )
        return False

    with st.form("login_form"):

        username = st.text_input(
            "Benutzername",
            max_chars=100
        )

        password = st.text_input(
            "Passwort / PIN",
            type="password"
        )

        submitted = st.form_submit_button(
            "Anmelden",
            use_container_width=True
        )

        if submitted:

            username = username.strip()

            if not username or not password:
                st.warning(
                    "Bitte Benutzername und Passwort eingeben."
                )
                return False

            try:

                user = database.authenticate_user(
                    username,
                    password
                )

            except Exception:

                logger.exception(
                    "Fehler bei der Benutzeranmeldung."
                )

                st.error(
                    "Die Anmeldung ist momentan "
                    "nicht verfügbar."
                )

                return False

            if user is None:

                st.error(
                    "Benutzername oder Passwort ist falsch."
                )

                return False

            st.session_state.benutzer_id = user["id"]
            st.session_state.benutzer_name = user["name"]
            st.session_state.benutzer_rolle = user["role"]

            st.rerun()

    return False


def is_authenticated():

    return (
        st.session_state.get("benutzer_id")
        is not None
    )


def logout():

    for key in (
        "benutzer_id",
        "benutzer_name",
        "benutzer_rolle"
    ):
        st.session_state.pop(key, None)

    st.rerun()
