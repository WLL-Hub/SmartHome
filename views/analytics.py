import streamlit as st
import pandas as pd
import random


def show_analytics():

    st.title("📊 Datenanalyse")

    st.info(
        "Aktuell werden Beispieldaten angezeigt. "
        "Die Datenbankanbindung folgt später."
    )

    data = {
        "Uhrzeit": list(range(1, 13)),
        "Temperatur": [
            round(random.uniform(19, 25), 1)
            for _ in range(12)
        ],
        "Luftfeuchtigkeit": [
            random.randint(40, 80)
            for _ in range(12)
        ]
    }

    df = pd.DataFrame(data)

    st.subheader("Temperaturverlauf")
    st.line_chart(df.set_index("Uhrzeit")["Temperatur"])

    st.subheader("Luftfeuchtigkeitsverlauf")
    st.line_chart(df.set_index("Uhrzeit")["Luftfeuchtigkeit"])

    st.subheader("Messwerttabelle")
    st.dataframe(df, width='stretch')