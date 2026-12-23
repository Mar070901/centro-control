"""Validación y normalización de los trenes de RadarDeTrenes."""

# Caja aproximada: península, Baleares, Canarias y sur de Francia
LAT = (27.0, 46.0)
LON = (-19.0, 8.0)


def limpiar_tren(raw: dict) -> dict | None:
    """Devuelve el tren normalizado o None si no es utilizable."""
    try:
        tren_id = str(raw["id"])
        lat, lon = float(raw["latitude"]), float(raw["longitude"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (LAT[0] <= lat <= LAT[1] and LON[0] <= lon <= LON[1]):
        return None
    retraso = raw.get("delayMinutes")
    return {
        "id": tren_id,
        "codigo": raw.get("trainCode"),
        "producto": raw.get("productName"),
        "origen": raw.get("originName"),
        "destino": raw.get("destinationName"),
        "proxima": raw.get("nextStationName"),
        "lat": lat,
        "lon": lon,
        # None = sin dato; no se convierte en 0
        "retraso_min": int(retraso) if isinstance(retraso, (int, float)) else None,
        "ts": raw.get("timestamp"),
    }


def limpiar_snapshot(payload: dict) -> list[dict]:
    limpios = (limpiar_tren(t) for t in payload.get("trains", []))
    return [t for t in limpios if t]
