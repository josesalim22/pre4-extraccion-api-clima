"""
Extrae el clima actual de varias ciudades usando la API de OpenWeatherMap y lo guarda en un archivo CSV en data/data_extracted.csv.
"""

import os
import sys
import time 
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

# --- Configuración ---
URL_BASE = "https://api.openweathermap.org/data/2.5/weather"
CIUDADES = ["Buenos Aires,AR", "Cordoba,AR", "Rosario,AR", "Mendoza,AR", "Salta,AR", "Ushuaia,AR", "Catamarca,AR"]
MAX_INTENTOS = 3
TIMEOUT_SEGUNDOS = 10
ARCHIVO_SALIDA = Path("data") / "data_extracted.csv"

def cargar_api_key():
    """
    Carga la API key desde el archivo .env. Si no existe, detiene el script y muestra un mensaje de error.
    """
    load_dotenv()
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        print("Error: no se encontró OPENWEATHER_API_KEY. Revisa tu archivo .env (usa .env.example como guía).")
        sys.exit(1)
    return api_key

def obtener_clima(ciudad, api_key):
    """Pide el clima actual de una ciudad. Devuelve el JSON como diccionario, o None si falla."""
    parametros = {"q": ciudad, "appid": api_key, "units": "metric", "lang": "es"}

    for intento in range(1, MAX_INTENTOS + 1):
        try:
            respuesta = requests.get(URL_BASE, params=parametros, timeout=TIMEOUT_SEGUNDOS)
        except requests.exceptions.RequestException as error:
            # Solo mostramos el tipo de error: el mensaje completo incluye la URL con la API key
            print(f"  [{ciudad}] Error de conexión: {type(error).__name__} (intento {intento}/{MAX_INTENTOS})")
            respuesta = None

        if respuesta is not None:
            codigo = respuesta.status_code
            if codigo == 200:
                return respuesta.json()
            elif codigo == 401:
                print("Error 401: API key inválida o todavía no activada. Revisa tu archivo .env.")
                sys.exit(1)
            elif codigo == 404:
                print(f"  [{ciudad}] Error 404: ciudad no encontrada. Se omite.")
                return None
            elif codigo == 429 or codigo >= 500:
                print(f"  [{ciudad}] Error {codigo} temporal (intento {intento}/{MAX_INTENTOS})")
            else:
                print(f"  [{ciudad}] Error {codigo} inesperado. Se omite.")
                return None

        # Si llegamos aquí, el error es temporal: esperamos y reintentamos
        if intento < MAX_INTENTOS:
            espera = 2 ** intento
            print(f"  Reintentando en {espera} segundos...")
            time.sleep(espera)

    print(f"  [{ciudad}] No se pudo obtener después de {MAX_INTENTOS} intentos. Se omite.")
    return None


def transformar(respuestas):
    """Convierte la lista de respuestas JSON en un DataFrame limpio."""
    # 'weather' es una lista: sacamos la descripción del primer elemento
    for r in respuestas:
        r["descripcion"] = r["weather"][0]["description"]

    df = pd.json_normalize(respuestas)

    columnas = {
        "name": "ciudad",
        "sys.country": "pais",
        "coord.lat": "latitud",
        "coord.lon": "longitud",
        "dt": "fecha_consulta_utc",
        "main.temp": "temperatura_c",
        "main.feels_like": "sensacion_termica_c",
        "main.humidity": "humedad_pct",
        "main.pressure": "presion_hpa",
        "wind.speed": "viento_m_s",
        "descripcion": "descripcion",
    }
    df = df[list(columnas)].rename(columns=columnas)
    df["fecha_consulta_utc"] = pd.to_datetime(df["fecha_consulta_utc"], unit="s", utc=True)
    return df

def main():
    api_key = cargar_api_key()

    print(f"Consultando el clima de {len(CIUDADES)} ciudades...")
    respuestas = []
    for ciudad in CIUDADES:
        datos = obtener_clima(ciudad, api_key)
        if datos is not None:
            respuestas.append(datos)
            print(f"  [{ciudad}] OK")

    if not respuestas:
        print("No se obtuvo ningún dato. No se genera el archivo.")
        sys.exit(1)

    df = transformar(respuestas)
    ARCHIVO_SALIDA.parent.mkdir(exist_ok=True)
    df.to_csv(ARCHIVO_SALIDA, index=False)
    print(f"\nListo: {len(df)} ciudades guardadas en {ARCHIVO_SALIDA}")
    print(df)


if __name__ == "__main__":
    main()