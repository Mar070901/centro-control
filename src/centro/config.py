import os

STREAM_URL = os.getenv(
    "RADAR_STREAM_URL", "https://radardetrenes.com/api/v1/fleet/stream?type=all"
)
DB_PATH = os.getenv("DB_PATH", "data/centro.db")
USER_AGENT = os.getenv("USER_AGENT", "centro-control-academico")
ALERTS_URL = os.getenv(
    "ALERTS_URL", "https://trenalia.org/gtfs-rt/alerts.pb?format=json"
)
