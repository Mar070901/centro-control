import os
import sqlite3
import time
from contextlib import closing
from datetime import datetime, timezone

import pandas as pd
from langchain_core.callbacks import get_usage_metadata_callback


def _con():
    con = sqlite3.connect(os.getenv("DB_PATH", "data/centro.db"))
    con.execute("CREATE TABLE IF NOT EXISTS metricas (ts, tipo, segundos, tokens, error)")
    return con


def medir(tipo, funcion, *args):
    """Ejecuta la función y registra latencia, tokens y errores."""
    inicio, tokens, error = time.perf_counter(), 0, None
    try:
        with get_usage_metadata_callback() as cb:
            resultado = funcion(*args)
            tokens = sum(u["total_tokens"] for u in cb.usage_metadata.values())
        return resultado
    except Exception as e:
        error = type(e).__name__
        raise
    finally:
        with closing(_con()) as con, con:
            con.execute("INSERT INTO metricas VALUES (?,?,?,?,?)",
                        (datetime.now(timezone.utc).isoformat(), tipo,
                         round(time.perf_counter() - inicio, 2), tokens, error))


def leer() -> pd.DataFrame:
    with closing(_con()) as con:
        return pd.read_sql_query("SELECT * FROM metricas ORDER BY ts DESC", con)