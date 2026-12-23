from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from centro.agente import _filas, anomalias_actuales, informe, responder
from centro.anomalias import incidencias_multiservicio
from centro.monitorizacion import medir

st.set_page_config(
    page_title="Centro de control ferroviario",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse at 92% 0%, rgba(32, 113, 112, .08), transparent 34%),
            #f3f6f8;
    }
    .block-container {
        max-width: 1480px;
        padding: 2rem 2.5rem 3rem;
    }
    [data-testid="stHeader"] { background: transparent; }
    h1, h2, h3 { letter-spacing: -.025em; }
    h1 { color: #172a3a; font-size: 1.7rem !important; }
    h2 { color: #20394a; font-size: 1.35rem !important; }
    [data-testid="stMetric"] {
        background: #fff;
        border: 1px solid #e1e8ed;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        box-shadow: 0 5px 18px rgba(27, 49, 64, .045);
    }
    [data-testid="stMetricLabel"] p {
        color: #627584;
        font-size: .82rem;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] { color: #183c4d; }
    .status-pill {
        display: inline-flex;
        align-items: center;
        white-space: nowrap;
        border: 1px solid #dfe7ec;
        border-radius: 999px;
        background: #fff;
        padding: .55rem .8rem;
        color: #405765;
        font-size: .82rem;
        font-weight: 700;
    }
    [data-baseweb="tab-list"] {
        gap: .45rem;
        border-bottom: 1px solid #dfe7ec;
    }
    [data-baseweb="tab"] {
        height: 3rem;
        padding: 0 1.1rem;
        color: #526977;
        font-weight: 600;
    }
    [aria-selected="true"][data-baseweb="tab"] {
        color: #087f75;
    }
    [data-testid="stDataFrame"], [data-testid="stMap"] {
        border: 1px solid #e1e8ed;
        border-radius: 12px;
        overflow: hidden;
        background: white;
    }
    [data-testid="stChatMessage"] {
        border: 1px solid #e5ebef;
        border-radius: 14px;
        background: #fff;
        padding: .8rem 1rem;
        margin-bottom: .7rem;
    }
    [data-testid="stChatMessage"] p { line-height: 1.55; }
    [data-testid="stChatInput"] {
        border: 1px solid #d5e0e6;
        border-radius: 14px;
        background: #fff;
    }
    @media (max-width: 760px) {
        .block-container { padding: 1.25rem 1rem 2rem; }
        h1 { font-size: 1.55rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

pos = pd.DataFrame(_filas("posiciones"))
pos["fecha"] = pd.to_datetime(pos["ts"], utc=True, format="ISO8601")
recientes = pos[pos["fecha"] >= datetime.now(timezone.utc) - timedelta(minutes=15)]
ultimas = recientes.sort_values("fecha").drop_duplicates("id", keep="last")

todas = _filas("incidencias")
multi = incidencias_multiservicio(todas)
datos = anomalias_actuales()
total_anomalias = sum(datos.get("total_por_tipo", {}).values())
actualizado = recientes["fecha"].max() if not recientes.empty else None
estado = "DATOS RECIENTES" if actualizado is not None else "SIN DATOS RECIENTES"
indicador = "🟢" if actualizado is not None else "🟠"

cabecera, estado_col = st.columns([3, 2])
with cabecera:
    st.title("Centro de control ferroviario")
    st.caption("Supervisión de circulaciones, retrasos e incidencias")
with estado_col:
    st.markdown(
        f'<div class="status-pill">{indicador}&nbsp; {estado}</div>',
        unsafe_allow_html=True,
    )
    if actualizado is not None:
        st.caption(f"Última lectura: {actualizado.strftime('%H:%M:%S UTC')}")

st.divider()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Trenes · 15 min", len(ultimas))
c2.metric("Retrasados ≥ 15 min", int((ultimas["retraso_min"] >= 15).sum()))
c3.metric("Alertas", total_anomalias)
c4.metric("Incidencias", len(todas))
c4.caption(f"{len(multi)} multiservicio")

panel, alertas, informe_tab, consulta = st.tabs(
    [
        "🗺️  Estado de la red",
        "⚠️  Alertas e incidencias",
        "📄  Informe de urgencias",
        "💬  Asistente",
    ]
)

with panel:
    mapa_col, resumen_col = st.columns([1.8, 1], gap="large")
    with mapa_col:
        st.subheader("Posiciones recientes")
        if ultimas.empty:
            st.info("Aún no hay posiciones de trenes en los últimos 15 minutos.")
        else:
            mapa = ultimas.dropna(subset=["lat", "lon"]).copy()
            if mapa.empty:
                st.info("Hay trenes recientes, pero no tienen coordenadas disponibles.")
            else:
                mapa["color"] = [
                    "#d62728" if pd.notna(r) and r >= 15
                    else "#2ca02c" if pd.notna(r)
                    else "#7b8790"
                    for r in mapa["retraso_min"]
                ]
                st.map(mapa, color="color", size=800, height=470)
                st.caption("🔴 15 min o más   ·   🟢 menos de 15 min   ·   ⚪ sin dato")
    with resumen_col:
        st.subheader("Resumen operativo")
        if "aviso" in datos:
            st.info(datos["aviso"])
        else:
            nombres_alertas = {
                "retraso_alto": "Retraso alto",
                "salto_retraso": "Aumento del retraso",
                "propagacion": "Propagación",
                "dato_sospechoso": "Dato sospechoso",
            }
            resumen_alertas = [
                {
                    "Tipo de alerta": nombres_alertas.get(
                        tipo, tipo.replace("_", " ").capitalize()
                    ),
                    "Cantidad": cantidad,
                }
                for tipo, cantidad in datos["total_por_tipo"].items()
            ]
            st.dataframe(
                pd.DataFrame(resumen_alertas),
                hide_index=True,
                width="stretch",
            )
            st.dataframe(
                pd.DataFrame(datos["principales"]),
                hide_index=True,
                width="stretch",
            )
        st.caption(f"{len(multi)} incidencias afectan a varios servicios.")

with alertas:
    st.subheader("Alertas")
    if "aviso" in datos:
        st.info(datos["aviso"])
    else:
        st.dataframe(
            pd.DataFrame(datos["principales"]),
            hide_index=True,
            width="stretch",
        )
    st.subheader("Incidencias activas")
    if todas:
        st.dataframe(
            pd.DataFrame(todas, columns=["titulo", "detalle"]),
            hide_index=True,
            width="stretch",
        )
    else:
        st.success("No hay incidencias activas registradas.")

with informe_tab:
    st.subheader("Informe de urgencias")
    st.caption(
        "Genera un resumen de las anomalías recientes y los protocolos relacionados. "
        "El informe es orientativo y no ejecuta acciones."
    )
    if st.button(
        "Generar informe",
        type="primary",
        width="stretch",
        key="generar_informe_urgencias",
    ):
        with st.spinner("Analizando alertas y consultando protocolos locales..."):
            st.session_state["informe_urgencias"] = medir("informe", informe)

    if informe_actual := st.session_state.get("informe_urgencias"):
        st.markdown("#### Resultado")
        with st.container(border=True):
            st.markdown(informe_actual)

with consulta:
    st.subheader("Asistente ferroviario")
    st.caption(
        "Consulta datos recientes de trenes, estaciones, retrasos, incidencias "
        "y protocolos."
    )
    historial = st.session_state.setdefault("chat", [])
    with st.container(height=460, border=True):
        if not historial:
            with st.chat_message("assistant", avatar="🚆"):
                st.markdown("**Centro de control**")
                st.write(
                    "Hola. Puedo ayudarte a revisar el estado de la red y explicar "
                    "las alertas usando los datos y protocolos disponibles."
                )
            st.caption(
                "Prueba: «¿Cuántos trenes hay?», «¿Cómo va el tren 15052?» "
                "o «¿Qué pasa en Barcelona - Sants?»."
            )
        else:
            for mensaje in historial:
                avatar = "🚆" if mensaje["role"] == "assistant" else "👤"
                with st.chat_message(mensaje["role"], avatar=avatar):
                    st.markdown(mensaje["content"])

    if pregunta := st.chat_input("Escribe tu consulta sobre la red"):
        historial.append({"role": "user", "content": pregunta})
        with st.spinner("Consultando datos y protocolos..."):
            respuesta = medir("chat", responder, historial[-5:])
        historial.append({"role": "assistant", "content": respuesta})
        st.rerun()
