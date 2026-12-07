
import requests
import sqlite3
import json
import time
import os


URL = "https://api.open-meteo.com/v1/forecast"

CACHE_TTL = 1800  # 30 minutos

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "weather_cache.sqlite3"
)


def get_weather(latitude, longitude):
    print("DEBUG: get_weather foi chamada", flush=True)

    location = f"{latitude:.3f},{longitude:.3f}"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "precipitation,"
            "wind_speed_10m"
        ),
        "daily": (
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_sum"
        ),
        "timezone": "America/Sao_Paulo"
    }

    try:
        with sqlite3.connect(DB_PATH, timeout=30) as conn:
            print("DEBUG: Banco:", DB_PATH, flush=True)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS weather_cache (
                    location TEXT PRIMARY KEY,
                    data TEXT NOT NULL,
                    updated_at REAL NOT NULL
                )
            """)

            cached = conn.execute(
                """
                SELECT data, updated_at
                FROM weather_cache
                WHERE location = ?
                """,
                (location,)
            ).fetchone()

        now = time.time()

        print(
            "DEBUG: Cache encontrado:",
            cached is not None,
            flush=True
        )

        # Utiliza o cache se ainda estiver válido.
        if cached and now - cached[1] < CACHE_TTL:
            print("DEBUG: Utilizando cache válido", flush=True)
            return json.loads(cached[0])

        print("DEBUG: Consultando Open-Meteo...", flush=True)

        try:
            response = requests.get(
                URL,
                params=params,
                timeout=15
            )

            response.raise_for_status()
            weather_data = response.json()

            print(
                "DEBUG: Resposta recebida:",
                response.status_code,
                flush=True
            )

        except (requests.RequestException, ValueError) as error:
            print("DEBUG: Erro na consulta:", repr(error), flush=True)

            if isinstance(error, requests.RequestException):
                if error.response is not None:
                    print(
                        "DEBUG: Corpo da resposta:",
                        error.response.text,
                        flush=True
                    )

            # Reaproveita o último dado disponível,
            # mesmo que esteja vencido.
            if cached:
                print("DEBUG: Utilizando cache antigo", flush=True)
                return json.loads(cached[0])

            return None

        # Salva a resposta bem-sucedida.
        with sqlite3.connect(DB_PATH, timeout=30) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO weather_cache
                (location, data, updated_at)
                VALUES (?, ?, ?)
                """,
                (
                    location,
                    json.dumps(weather_data),
                    time.time()
                )
            )

        print("DEBUG: Cache atualizado", flush=True)

        return weather_data

    except sqlite3.Error as error:
        print("DEBUG: Erro SQLite:", repr(error), flush=True)
        return None
