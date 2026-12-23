import pandas as pd
import streamlit as st

from centro.agente import _filas
from centro.calidad import CAMPOS_ANALIZADOS, evaluar_calidad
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
filas_posiciones = _filas("posiciones")
calidad = evaluar_calidad(filas_posiciones)
pos = pd.DataFrame(filas_posiciones)
pos["hora"] = pd.to_datetime(pos["ts"], utc=True, format="ISO8601").dt.floor("10min")
serie = pd.DataFrame({
    "trenes": pos.groupby("hora")["id"].nunique(),
    "con retraso": pos[pos["retraso_min"] >= 15].groupby("hora")["id"].nunique(),
}).fillna(0)
st.bar_chart(serie, stack=False)

st.subheader("Calidad de los datos")
st.caption("Comprobación del histórico almacenado; no modifica ni elimina registros.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Registros revisados", calidad["registros"])
c2.metric("Obligatorios no vacíos", calidad["completos_obligatorios"])
c3.metric("Última lectura (min)", round(calidad["edad_minutos"], 1)
          if calidad["edad_minutos"] is not None else "Sin datos")
c4.metric(
    "Estado de frescura",
    "Sin datos" if calidad["edad_minutos"] is None
    else "Reciente" if calidad["datos_recientes"] else "Antiguo",
)

nombre_campos = {
    "id": "Identificador",
    "lat": "Latitud",
    "lon": "Longitud",
    "ts": "Fecha y hora",
    "codigo": "Código",
    "producto": "Producto",
    "origen": "Origen",
    "destino": "Destino",
    "proxima": "Próxima estación",
    "retraso_min": "Retraso",
}
faltantes_descriptivos = [
    {
        "Campo": nombre_campos[campo],
        "Valores ausentes": calidad["faltantes"].get(campo, 0),
        "Porcentaje": round(
            calidad["faltantes"].get(campo, 0) * 100 / calidad["registros"], 2
        ) if calidad["registros"] else 0,
    }
    for campo in CAMPOS_ANALIZADOS
]
st.markdown("#### Valores ausentes por campo")
st.dataframe(pd.DataFrame(faltantes_descriptivos), hide_index=True, width="stretch")

incidencias_calidad = [
    {"Comprobación": "Timestamps inválidos o sin zona horaria",
     "Registros": calidad["invalidos"].get("timestamp", 0)},
    {"Comprobación": "Timestamps más de 5 min en el futuro",
     "Registros": calidad["invalidos"].get("timestamp_futuro", 0)},
    {"Comprobación": "Coordenadas fuera del rango geográfico",
     "Registros": calidad["invalidos"].get("coordenadas", 0)},
    {"Comprobación": "Claves id + timestamp duplicadas",
     "Registros": calidad["duplicados"]},
    {"Comprobación": "Retrasos sospechosos (≥180 min)",
     "Registros": calidad["retrasos_sospechosos"]},
]
st.markdown("#### Valores que requieren revisión")
st.dataframe(pd.DataFrame(incidencias_calidad), hide_index=True, width="stretch")