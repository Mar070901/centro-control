# Centro de control ferroviario

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
python -m centro.ingesta
```

Interfaz web:

```bash
streamlit run src/centro/app.py
```

Datos: Renfe y ADIF, vía [RadarDeTrenes](https://radardetrenes.com).

Incidencias (en otra terminal): `python -m centro.incidencias`

Incidencias: Trenalia (trenalia.org), a partir de datos públicos de Renfe y ADIF (CC BY 4.0).
