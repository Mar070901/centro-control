from centro.almacen import conectar, guardar
from centro.ingesta import eventos_flota
from centro.limpieza import limpiar_snapshot, limpiar_tren

TREN = {"id": "ld-1", "latitude": 40.4, "longitude": -3.7,
        "delayMinutes": 5, "timestamp": "2026-12-21T10:00:00Z"}


def test_descarta_coordenadas_invalidas():
    assert limpiar_tren({**TREN, "latitude": 0, "longitude": 0}) is None
    assert limpiar_tren({"id": "x"}) is None


def test_retraso_ausente_no_es_cero():
    assert limpiar_tren({**TREN, "delayMinutes": None})["retraso_min"] is None


def test_parser_sse():
    lineas = ["event: connected", 'data: {"filter":"all"}', "",
              "event: fleet", 'data: {"trains":[]}', "", ": keepalive"]
    assert list(eventos_flota(lineas)) == [{"trains": []}]


def test_no_duplica():
    con = conectar(":memory:")
    trenes = limpiar_snapshot({"trains": [TREN]})
    assert guardar(con, trenes) == 1
    assert guardar(con, trenes) == 0
