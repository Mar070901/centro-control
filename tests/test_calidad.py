from datetime import datetime, timezone

from centro.calidad import evaluar_calidad

AHORA = datetime.fromisoformat("2026-12-23T12:00:00+00:00")


def posicion(**cambios):
    base = {
        "id": "tren-1",
        "codigo": "10001",
        "producto": "AVE",
        "origen": "Madrid",
        "destino": "Barcelona",
        "proxima": "Zaragoza",
        "lat": 40.4,
        "lon": -3.7,
        "retraso_min": 5,
        "ts": "2026-12-23T11:59:00Z",
    }
    return {**base, **cambios}


def test_evalua_ausencias_invalidos_duplicados_y_retrasos_sospechosos():
    filas = [
        posicion(),
        posicion(origen=None, lat=0, ts="fecha-no-valida", retraso_min=180),
        posicion(),
    ]

    resultado = evaluar_calidad(filas, AHORA)

    assert resultado["registros"] == 3
    assert resultado["completos_obligatorios"] == 3
    assert resultado["faltantes"]["origen"] == 1
    assert resultado["invalidos"] == {"coordenadas": 1, "timestamp": 1}
    assert resultado["duplicados"] == 1
    assert resultado["retrasos_sospechosos"] == 1


def test_frescura_usa_la_ultima_fecha_y_no_penaliza_historial_antiguo():
    filas = [
        posicion(id="antiguo", ts="2026-12-20T11:00:00Z"),
        posicion(id="actual", ts="2026-12-23T11:59:00Z"),
    ]

    resultado = evaluar_calidad(filas, AHORA)

    assert resultado["datos_recientes"] is True
    assert resultado["edad_minutos"] == 1
    assert resultado["ultima_lectura"] == datetime(2026, 12, 23, 11, 59,
                                                     tzinfo=timezone.utc)


def test_rechaza_hora_de_referencia_sin_zona():
    try:
        evaluar_calidad([], datetime(2026, 12, 23, 12))
    except ValueError as exc:
        assert "zona horaria" in str(exc)
    else:
        raise AssertionError("Se esperaba exigir una zona horaria")
