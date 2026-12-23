"""Comprobaciones descriptivas de calidad para las posiciones almacenadas."""
import math
from collections import Counter
from datetime import datetime, timedelta, timezone

from .anomalias import RETRASO_DUDOSO
from .limpieza import LAT, LON

CAMPOS_DESCRIPTIVOS = ("codigo", "producto", "origen", "destino", "proxima")
CAMPOS_OBLIGATORIOS = ("id", "lat", "lon", "ts")
CAMPOS_ANALIZADOS = (
    *CAMPOS_OBLIGATORIOS,
    *CAMPOS_DESCRIPTIVOS,
    "retraso_min",
)
ANTIGUEDAD_MAXIMA = timedelta(minutes=15)
DESFASE_FUTURO_MAXIMO = timedelta(minutes=5)


def _ausente(valor) -> bool:
    return valor is None or isinstance(valor, str) and not valor.strip()


def evaluar_calidad(posiciones: list[dict],
                    ahora: datetime | None = None) -> dict:
    """Cuenta problemas observables sin descartar ni modificar registros."""
    ahora = ahora or datetime.now(timezone.utc)
    if ahora.tzinfo is None:
        raise ValueError("'ahora' debe incluir zona horaria")
    ahora = ahora.astimezone(timezone.utc)

    faltantes = Counter()
    invalidas = Counter()
    claves = Counter()
    latest = None
    completos_obligatorios = 0
    retrasos_sospechosos = 0

    for posicion in posiciones:
        for campo in CAMPOS_ANALIZADOS:
            valor = posicion.get(campo)
            if _ausente(valor):
                faltantes[campo] += 1

        obligatorios_completos = all(
            not _ausente(posicion.get(campo)) for campo in CAMPOS_OBLIGATORIOS
        )
        completos_obligatorios += obligatorios_completos

        latitud, longitud = posicion.get("lat"), posicion.get("lon")
        if not _ausente(latitud) and not _ausente(longitud):
            try:
                lat, lon = float(latitud), float(longitud)
            except (TypeError, ValueError):
                invalidas["coordenadas"] += 1
            else:
                if not (
                    math.isfinite(lat)
                    and math.isfinite(lon)
                    and LAT[0] <= lat <= LAT[1]
                    and LON[0] <= lon <= LON[1]
                ):
                    invalidas["coordenadas"] += 1

        ts = posicion.get("ts")
        try:
            fecha = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            if fecha.tzinfo is None:
                raise ValueError("timestamp sin zona horaria")
            fecha = fecha.astimezone(timezone.utc)
        except (AttributeError, TypeError, ValueError):
            invalidas["timestamp"] += 1
        else:
            latest = fecha if latest is None or fecha > latest else latest
            if fecha > ahora + DESFASE_FUTURO_MAXIMO:
                invalidas["timestamp_futuro"] += 1

        retraso = posicion.get("retraso_min")
        if not _ausente(retraso):
            try:
                retraso_num = float(retraso)
            except (TypeError, ValueError):
                invalidas["retraso"] += 1
            else:
                if not math.isfinite(retraso_num):
                    invalidas["retraso"] += 1
                elif retraso_num >= RETRASO_DUDOSO:
                    retrasos_sospechosos += 1

        if not _ausente(posicion.get("id")) and not _ausente(posicion.get("ts")):
            claves[(posicion["id"], posicion["ts"])] += 1

    duplicados = sum(cantidad - 1 for cantidad in claves.values() if cantidad > 1)
    edad_minutos = (
        max(0.0, (ahora - latest).total_seconds() / 60)
        if latest is not None else None
    )
    return {
        "registros": len(posiciones),
        "completos_obligatorios": completos_obligatorios,
        "faltantes": dict(faltantes),
        "invalidos": dict(invalidas),
        "duplicados": duplicados,
        "retrasos_sospechosos": retrasos_sospechosos,
        "ultima_lectura": latest,
        "edad_minutos": edad_minutos,
        "datos_recientes": edad_minutos is not None
        and edad_minutos <= ANTIGUEDAD_MAXIMA.total_seconds() / 60,
    }
