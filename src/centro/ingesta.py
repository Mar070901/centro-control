"""Consume el flujo SSE de la flota y lo guarda en SQLite."""
import json
import logging
import time
from collections.abc import Iterable, Iterator

from . import config
from .almacen import conectar, guardar
from .limpieza import limpiar_snapshot

log = logging.getLogger("ingesta")


def eventos_flota(lineas: Iterable[str]) -> Iterator[dict]:
    """Extrae los eventos 'fleet' de un flujo SSE."""
    evento = None
    for linea in lineas:
        if linea.startswith("event:"):
            evento = linea[6:].strip()
        elif linea.startswith("data:") and evento == "fleet":
            try:
                yield json.loads(linea[5:])
            except json.JSONDecodeError:
                log.warning("Evento con JSON no válido")
        elif not linea:
            evento = None


def main() -> None:
    import httpx  # aquí para poder probar el parser sin dependencias

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    con = conectar(config.DB_PATH)
    espera = 5
    while True:
        try:
            with httpx.stream(
                "GET", config.STREAM_URL,
                headers={"User-Agent": config.USER_AGENT},
                timeout=httpx.Timeout(10, read=60),
            ) as r:
                r.raise_for_status()
                for payload in eventos_flota(r.iter_lines()):
                    nuevos = guardar(con, limpiar_snapshot(payload))
                    log.info("%s posiciones nuevas", nuevos)
                    espera = 5
        except httpx.HTTPError as e:
            log.warning("Error: %s. Reintento en %s s", e, espera)
        time.sleep(espera)
        espera = min(espera * 2, 300)


if __name__ == "__main__":
    main()
