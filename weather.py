import requests


def get_weather(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m"
        ],
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",

        "timezone": "America/Sao_Paulo"
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f"Erro na consulta meteorológica: {error}")
        return None
