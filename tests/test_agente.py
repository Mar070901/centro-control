from centro import agente


TRENES = [
    {
        "id": "1",
        "codigo": "15052",
        "producto": "Regional",
        "origen": "Barcelona - Sants",
        "destino": "Tarragona",
        "proxima": "Torredembarra",
        "retraso_min": 20,
    },
    {
        "id": "2",
        "codigo": "15053",
        "producto": "Regional",
        "origen": "Zaragoza",
        "destino": "Barcelona - Sants",
        "proxima": "Lleida",
        "retraso_min": 5,
    },
    {
        "id": "3",
        "codigo": "15054",
        "producto": "Regional",
        "origen": "Barcelona - Estació de França",
        "destino": "Girona",
        "proxima": "Figueres",
        "retraso_min": None,
    },
]


def test_consulta_estacion_da_resumen_determinista(monkeypatch):
    monkeypatch.setattr(agente, "_ultimas", lambda: TRENES)

    respuesta = agente.atajo("¿Qué pasa en Barcelona - Sants?")

    assert "Hay 2 trenes recientes relacionados" in respuesta
    assert "1 con 15 min o más de retraso" in respuesta
    assert "origen" in respuesta
    assert "destino" in respuesta
    assert "no confirma presencia física" in respuesta
    assert "15054" not in respuesta


def test_consulta_fuera_de_ambito_no_invoca_modelo(monkeypatch):
    def modelo_no_debe_invocarse(*args, **kwargs):
        raise AssertionError("El modelo no debe ejecutarse para una consulta ajena")

    monkeypatch.setattr(agente, "create_agent", modelo_no_debe_invocarse)

    respuesta = agente.responder([{"content": "¿Cuántos marcianos hay?"}])

    assert respuesta == agente.FUERA_DE_AMBITO


def test_numero_suelto_no_se_interpreta_como_codigo_de_tren(monkeypatch):
    def consulta_no_debe_invocarse(codigo):
        raise AssertionError("Un número sin contexto no es un código de tren")

    monkeypatch.setattr(agente, "consultar_tren", consulta_no_debe_invocarse)

    assert agente.atajo("¿Cuánto mide el edificio 15052?") is None


def test_consultar_tren_usa_codigo_exacto(monkeypatch):
    monkeypatch.setattr(agente, "_ultimas", lambda: TRENES)

    resultado = agente.consultar_tren("15052")

    assert len(resultado) == 1
    assert resultado[0]["codigo"] == "15052"
