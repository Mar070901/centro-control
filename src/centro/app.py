import streamlit as st

paginas = [
    st.Page(
        "ui.py",
        title="Panel de control",
        icon="🚆",
        url_path="panel",
        default=True,
    ),
    st.Page(
        "pages/monitorizacion.py",
        title="Monitorización",
        icon="📊",
        url_path="monitorizacion",
    ),
]

st.navigation(paginas).run()
