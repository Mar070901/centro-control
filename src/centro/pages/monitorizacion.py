import pandas as pd
import streamlit as st

from centro.agente import _filas
from centro.monitorizacion import leer

st.title("Monitorización")

m = leer()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Peticiones", len(m))
c2.metric("Latencia media (s)", round(m["segundos"].mean(), 1) if len(m) else 0)
c3.metric("Errores", int(m["error"].notna().sum()))
c4.metric("Tokens", int(m["tokens"].sum()))
st.dataframe(m, hide_index=True)

st.subheader("Dato de la red (cada 10 min)")
pos = pd.DataFrame(_filas("posiciones"))
pos["hora"] = pd.to_datetime(pos["ts"], utc=True, format="ISO8601").dt.floor("10min")
serie = pd.DataFrame({
    "trenes": pos.groupby("hora")["id"].nunique(),
    "con retraso": pos[pos["retraso_min"] >= 15].groupby("hora")["id"].nunique(),
}).fillna(0)
st.bar_chart(serie, stack=False)