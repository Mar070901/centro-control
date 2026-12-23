import sqlite3
from pathlib import Path

COLUMNAS = ("id", "codigo", "producto", "origen", "destino", "proxima",
            "lat", "lon", "retraso_min", "ts")


def conectar(ruta: str) -> sqlite3.Connection:
    if ruta != ":memory:":
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(ruta)
    con.execute(
        f"CREATE TABLE IF NOT EXISTS posiciones ({', '.join(COLUMNAS)}, "
        "UNIQUE (id, ts))"
    )
    return con


def guardar(con: sqlite3.Connection, trenes: list[dict]) -> int:
    """Inserta las posiciones nuevas y devuelve cuántas se han añadido."""
    antes = con.total_changes
    marcas = ", ".join(f":{c}" for c in COLUMNAS)
    with con:
        con.executemany(f"INSERT OR IGNORE INTO posiciones VALUES ({marcas})", trenes)
    return con.total_changes - antes
