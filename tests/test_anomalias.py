from datetime import datetime

from centro.anomalias import detectar, incidencias_multiservicio
from centro.incidencias import limpiar_alertas

AHORA = datetime.fromisoformat("2026-12-21T10:15:00+00:00")


def pos(tren, retraso, minuto=14, parada="Zaragoza"):
    return {"id": tren, "retraso_min": retraso, "proxima": parada,
            "ts": f"2026-12-21T10:{minuto:02d}:00Z"}


def tipos(filas):
    return sorted(a["tipo"] for a in detectar(filas, AHORA))


def test_salto_y_retraso_alto():
    assert tipos([pos("a", 5, 2), pos("a", 20)]) == ["retraso_alto", "salto_retraso"]


def test_propagacion():
    assert tipos([pos(t, 12) for t in "abc"]) == ["propagacion"]


def test_ignora_sin_dato_y_antiguos():
    assert tipos([pos("a", None), {**pos("b", 60), "ts": "2026-12-21T08:00:00Z"}]) == []


def test_limpia_alertas():
    feed = {"entity": [{"id": "1", "alert": {
        "header_text": {"translation": [{"text": " Corte ", "language": "es"}]},
        "informed_entity": [{"route_id": "C1"}, {"route_id": "C1"}]}}]}
    [a] = limpiar_alertas(feed)
    assert a["titulo"] == "Corte" and len(a["afectados"]) == 1
def test_misma_estacion_cuenta_una_vez():
    a = {"afectados": '["{\\"stop_id\\": \\"007161200\\"}", "{\\"stop_id\\": \\"61200\\"}"]'}
    assert incidencias_multiservicio([a]) == []

def test_retraso_enorme_es_dato_sospechoso():
    assert tipos([pos("a", 227)]) == ["dato_sospechoso"]

def test_varias_lineas_en_el_texto():
    a = {"afectados": [], "detalle": "Ascensor fuera de servicio. LINEAS C8 Y C10"}
    assert incidencias_multiservicio([a]) == [a]