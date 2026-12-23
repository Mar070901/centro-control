"""Reglas deterministas. El agente las explica, no las decide."""
import json
import re
from collections import defaultdict
from datetime import datetime, timedelta

RETRASO_ALTO = 15                # min
SALTO = 10                       # min ganados dentro de la ventana
VENTANA = timedelta(minutes=15)
PROPAGACION_MIN = 10             # retraso mínimo para contar
PROPAGACION_TRENES = 3           # con la misma próxima parada
AFECTADOS_MIN = 2                # servicios por incidencia
RETRASO_DUDOSO = 180             # min: a verificar

LINEA = re.compile(r"\b(?:C-?\d{1,2}[ab]?|R\d{1,2}|RG1|RT\d)\b", re.IGNORECASE)


def _fecha(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def detectar(posiciones: list[dict], ahora: datetime) -> list[dict]:
    """Anomalías con las posiciones de la última ventana."""
    historico = defaultdict(list)
    for p in posiciones:
        if p["retraso_min"] is None or not p["ts"]:
            continue
        if ahora - VENTANA <= _fecha(p["ts"]) <= ahora:
            historico[p["id"]].append(p)

    anomalias, por_parada = [], defaultdict(list)
    for tren_id, filas in historico.items():
        filas.sort(key=lambda p: _fecha(p["ts"]))
        actual = filas[-1]
        retraso = actual["retraso_min"]
        if retraso >= RETRASO_DUDOSO:
            anomalias.append({"tipo": "dato_sospechoso", "tren": tren_id, "min": retraso})
            continue
        if retraso >= RETRASO_ALTO:
            anomalias.append({"tipo": "retraso_alto", "tren": tren_id, "min": retraso})
        salto = retraso - min(p["retraso_min"] for p in filas)
        if salto >= SALTO:
            anomalias.append({"tipo": "salto_retraso", "tren": tren_id, "min": salto})
        if retraso >= PROPAGACION_MIN and actual["proxima"]:
            por_parada[actual["proxima"]].append(tren_id)

    for parada, trenes in por_parada.items():
        if len(trenes) >= PROPAGACION_TRENES:
            anomalias.append({"tipo": "propagacion", "parada": parada,
                              "trenes": sorted(trenes)})
    return anomalias

def _afectados(valor) -> set:
    """Estaciones, líneas o viajes distintos de una incidencia."""
    if isinstance(valor, str):
        valor = json.loads(valor)
    claves = set()
    for item in valor:
        d = json.loads(item) if isinstance(item, str) else item
        if d.get("stop_id"):
            claves.add(("parada", d["stop_id"][-5:]))
        if d.get("route_id"):
            claves.add(("linea", d["route_id"]))
        if d.get("trip"):
            claves.add(("viaje", str(d["trip"])))
    return claves


def incidencias_multiservicio(alertas: list[dict]) -> list[dict]:
    resultado = []
    for a in alertas:
        lineas = {l.upper().replace("-", "") for l in LINEA.findall(a.get("detalle") or "")}
        if len(lineas) >= AFECTADOS_MIN or len(_afectados(a["afectados"])) >= AFECTADOS_MIN:
            resultado.append(a)
    return resultado