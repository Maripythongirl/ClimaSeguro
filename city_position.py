import requests
import geojson
import weather
from shapely.geometry import shape


def update_temperature(region):
    latitude, longitude = get_center_point(region["geometry"])

    weather_status = weather.get_weather(latitude, longitude)

    if weather_status is None:
        print("Dados meteorológicos indisponíveis\n")
        return

    region["properties"]["weather"] = weather_status["current"]

    region["properties"]["forecast"] = weather_status["daily"]

    return


def get_center_point(region):
    geometry = shape(region)

    point = geometry.representative_point()

    latitude = point.y
    longitude = point.x
    return latitude, longitude


def get_location(city, estate):
    url = "https://nominatim.openstreetmap.org/search"

    params = {
        "q": f"{city}, {estate}, Brasil",
        "format": "geojson",
        "polygon_geojson": 1
    }

    headers = {
        "User-Agent": "WeatherWarning/1.0 (projeto pessoal)"
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()
    except requests.RequestException as error:
        print("Erro na requisição:", error)
        return

    try:
        locations = response.json()
    except ValueError as error:
        print("Erro ao interpretar a resposta:", error)
        print("Conteúdo recebido:", response.text[:500])
        return

    if locations and locations.get("features"):
        for location in locations["features"]:
            update_temperature(location)
        with open("poligon2.geojson", "w", encoding="UTF-8") as file:
            geojson.dump(locations, file,
                         ensure_ascii=False, indent=4)
        return locations
    else:
        print("Localização não encontrada")
        return None


def new_city(city, estate):
    return get_location(city, estate)
