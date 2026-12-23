"""Reglas deterministas. El agente las explica, no las decide."""
from collections import defaultdict
from datetime import datetime, timedelta

RETRASO_ALTO = 15                # min
SALTO = 10                       # min ganados dentro de la ventana
VENTANA = timedelta(minutes=15)
PROPAGACION_MIN = 10             # retraso mínimo para contar
PROPAGACION_TRENES = 3           # con la misma próxima parada
AFECTADOS_MIN = 2                # servicios por incidencia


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


def incidencias_multiservicio(alertas: list[dict]) -> list[dict]:
    return [a for a in alertas if len(a["afectados"]) >= AFECTADOS_MIN]
