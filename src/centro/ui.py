from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from centro.agente import _filas, anomalias_actuales, informe, responder
from centro.anomalias import incidencias_multiservicio
from centro.monitorizacion import medir

st.set_page_config(page_title="Centro de control ferroviario", layout="wide")
st.title("Centro de control ferroviario")

pos = pd.DataFrame(_filas("posiciones"))
pos["fecha"] = pd.to_datetime(pos["ts"], utc=True, format="ISO8601")
recientes = pos[pos["fecha"] >= datetime.now(timezone.utc) - timedelta(minutes=15)]
ultimas = recientes.sort_values("fecha").drop_duplicates("id", keep="last")

c1, c2, c3 = st.columns(3)
c1.metric("Trenes (15 min)", len(ultimas))
c2.metric("Con retraso ≥ 15 min", int((ultimas["retraso_min"] >= 15).sum()))
todas = _filas("incidencias")
multi = incidencias_multiservicio(todas)
c3.metric("Incidencias activas", len(todas))

if ultimas.empty:
    st.warning("Sin datos recientes: arranca la ingesta.")
else:
    mapa = ultimas.dropna(subset=["lat", "lon"]).copy()
    mapa["color"] = ["#d62728" if r >= 15 else "#2ca02c" for r in mapa["retraso_min"]]
    st.map(mapa, color="color", size=800)

st.subheader("Alertas")
datos = anomalias_actuales()
if "aviso" in datos:
    st.info(datos["aviso"])
else:
    st.write(dict(datos["total_por_tipo"]))
    st.dataframe(pd.DataFrame(datos["principales"]), hide_index=True)

st.subheader("Incidencias")
st.caption(f"{len(multi)} afectan a varios servicios")
st.dataframe(pd.DataFrame(todas, columns=["titulo", "detalle"]), hide_index=True)

if st.button("Generar informe de urgencias"):
    with st.spinner("El modelo local puede tardar un minuto..."):
        st.text(medir("informe", informe))
st.subheader("Consulta")
historial = st.session_state.setdefault("chat", [])
for m in historial:
    st.chat_message(m["role"]).write(m["content"])

if pregunta := st.chat_input("Pregunta sobre la red"):
    historial.append({"role": "user", "content": pregunta})
    st.chat_message("user").write(pregunta)
    with st.spinner("Pensando..."):
        respuesta = medir("chat", responder, historial[-5:])
    historial.append({"role": "assistant", "content": respuesta})
    st.chat_message("assistant").write(respuesta)
