"""Descarga las alertas GTFS-RT (JSON) de Trenalia y las guarda en SQLite."""
import json
import logging
import sqlite3
import time

from . import config
from .almacen import conectar

log = logging.getLogger("incidencias")


def _campo(d: dict, camel: str, snake: str, defecto=None):
    return d.get(camel, d.get(snake, defecto))


def _texto(traducido: dict | None) -> str:
    opciones = (traducido or {}).get("translation") or []
    es = [o for o in opciones if o.get("language", "es").startswith("es")]
    return (es or opciones or [{}])[0].get("text", "").strip()


def limpiar_alertas(feed: dict) -> list[dict]:
    salida = []
    for entidad in feed.get("entity", []):
        alerta = entidad.get("alert")
        if not alerta or "id" not in entidad:
            continue
        titulo = _texto(_campo(alerta, "headerText", "header_text"))
        detalle = _texto(_campo(alerta, "descriptionText", "description_text"))
        if not (titulo or detalle):
            continue
        afectados = _campo(alerta, "informedEntity", "informed_entity", [])
        salida.append({
            "id": str(entidad["id"]),
            "titulo": titulo,
            "detalle": detalle,
            "afectados": sorted({json.dumps(a, sort_keys=True) for a in afectados}),
        })
    return salida


def reemplazar(con: sqlite3.Connection, alertas: list[dict]) -> None:
    """La tabla refleja solo las incidencias activas."""
    with con:
        con.execute("CREATE TABLE IF NOT EXISTS incidencias "
                    "(id PRIMARY KEY, titulo, detalle, afectados)")
        con.execute("DELETE FROM incidencias")
        con.executemany(
            "INSERT OR REPLACE INTO incidencias VALUES (?, ?, ?, ?)",
            [(a["id"], a["titulo"], a["detalle"], json.dumps(a["afectados"]))
             for a in alertas],
        )


def main() -> None:
    import httpx

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    con = conectar(config.DB_PATH)
    while True:
        try:
            r = httpx.get(config.ALERTS_URL, timeout=15,
                          headers={"User-Agent": config.USER_AGENT})
            r.raise_for_status()
            alertas = limpiar_alertas(r.json())
            reemplazar(con, alertas)
            log.info("%s incidencias activas", len(alertas))
        except (httpx.HTTPError, ValueError) as e:
            log.warning("Error: %s", e)
        time.sleep(60)


if __name__ == "__main__":
    main()
