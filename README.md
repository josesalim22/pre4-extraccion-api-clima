# Extracción de datos climáticos vía API (OpenWeather)

Script en Python que consulta la API de OpenWeatherMap para obtener el clima actual de 7 ciudades argentinas, transforma la respuesta JSON en una tabla limpia y la guarda en `data/data_extracted.csv`.

## Estructura

- `extraer_clima.py`: script de extracción, transformación y guardado
- `data/data_extracted.csv`: datos obtenidos
- `.env.example`: plantilla de variables de entorno
- `requirements.txt`: dependencias

## Requisitos

- Python 3.11
- Una API key gratuita de [OpenWeatherMap](https://openweathermap.org)

## Instalación

1. Clonar el repositorio.
2. Crear y activar un entorno virtual:
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Instalar dependencias:
   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Copiar la plantilla de variables y completar la API key (editar `.env` y reemplazar `tu_api_key_aqui` por la key real):
   ```powershell
   Copy-Item .env.example .env
   ```

## Ejecución

```powershell
python extraer_clima.py
```

## Datos generados

Una fila por ciudad con:

- `ciudad`
- `país`
- `latitud`
- `longitud`
- `fecha de consulta (UTC)`
- `temperatura (°C)`
- `sensación térmica (°C)`
- `humedad (%)`
- `presión (hPa)`
- `velocidad del viento (m/s)`
- `descripción del clima`

## Manejo de errores

- **401 (API key inválida):** el script se detiene e indica revisar el `.env`.
- **404 (ciudad no encontrada):** se omite esa ciudad y continúa con las demás.
- **429 / 5xx y errores de conexión:** hasta 3 reintentos con espera creciente (`2 s`, `4 s`).
- Verificado: se probaron ciudad inexistente (404), key inválida (401) y ausencia del .env
- Todas las peticiones tienen un timeout de 10 segundos.

## Seguridad

La API key se lee desde un archivo `.env` con `python-dotenv`. Ese archivo está en `.gitignore` y nunca se sube al repositorio.
