# Centro de control ferroviario

Aplicación académica para consultar el estado reciente de la red ferroviaria, visualizar trenes e incidencias, detectar anomalías y revisar la calidad de los datos. Incluye una interfaz web en Streamlit y un asistente en español con acceso a datos locales y protocolos de ejemplo.

## Funcionalidades

- Ingesta continua de posiciones de trenes y almacenamiento en SQLite.
- Descarga de incidencias activas.
- Panel con mapa, retrasos, alertas, incidencias y un asistente ferroviario.
- Vista de monitorización con métricas y comprobaciones de calidad de datos.
- Búsqueda semántica en protocolos locales. Los protocolos incluidos son ficticios y solo sirven como material de demostración.

## Requisitos

- Python 3.11 o posterior.
- Conexión a Internet para recibir posiciones e incidencias.
- [Ollama](https://ollama.com/) para las funciones del asistente que usan modelos locales.

## Instalación en Windows

Desde PowerShell, en la carpeta del repositorio:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Para indexar los protocolos locales con Ollama, inicia Ollama, descarga el modelo de embeddings y ejecuta:

```powershell
ollama pull bge-m3
python -m centro.rag
```

El índice se guarda en `data\chroma`. Si modificas los protocolos, vuelve a ejecutar `python -m centro.rag`.

## Ejecución

Los siguientes procesos se ejecutan desde la raíz del repositorio. Mantén cada proceso en su propia terminal:

1. Ingesta de posiciones:

   ```powershell
   python -m centro.ingesta
   ```

2. Actualización de incidencias activas:

   ```powershell
   python -m centro.incidencias
   ```

3. Interfaz web:

   ```powershell
   streamlit run src\centro\app.py
   ```

La aplicación se abrirá en la dirección local indicada por Streamlit. La base SQLite se crea en `data\centro.db` por defecto. El panel necesita que la ingesta haya recibido datos para mostrar información actual.

El asistente utiliza Ollama. El modelo del chat se configura con `MODELO` y, si no se define, usa `qwen3:1.7b`. El informe de urgencias usa `qwen2.5:3b` por defecto. Descarga los modelos que vayas a utilizar:

```powershell
ollama pull qwen3:1.7b
ollama pull qwen2.5:3b
```

## Configuración

La configuración se lee desde variables de entorno. `.env.example` muestra las variables habituales, pero la aplicación no carga automáticamente archivos `.env`.

| Variable | Valor predeterminado | Uso |
| --- | --- | --- |
| `DB_PATH` | `data/centro.db` | Ruta de la base de datos SQLite. |
| `USER_AGENT` | `centro-control-academico` | Identificación enviada al consultar las fuentes. |
| `RADAR_STREAM_URL` | Flujo de flota de RadarDeTrenes | URL del flujo de posiciones. |
| `ALERTS_URL` | Feed GTFS-RT de Trenalia en formato JSON | URL de las incidencias activas. |
| `MODELO` | `qwen3:1.7b` para el chat | Modelo local de Ollama para el asistente. |

Ejemplo para configurar la base de datos y el modelo en PowerShell:

```powershell
$env:DB_PATH = "data\centro.db"
$env:MODELO = "qwen3:1.7b"
```

Las variables definidas de esta manera se aplican a los procesos iniciados desde esa terminal.

## Pruebas

Con las dependencias de desarrollo instaladas:

```powershell
pytest
```

## Fuentes de datos

Las posiciones proceden del flujo de flota de [RadarDeTrenes](https://radardetrenes.com/). Las incidencias se consultan desde [Trenalia](https://trenalia.org/), basadas en datos públicos de Renfe y ADIF (CC BY 4.0). La disponibilidad y actualidad dependen de esos servicios externos.
