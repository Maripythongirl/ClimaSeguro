import json
import folium
import geojson
from shapely.geometry import shape
import weather
import city_position


# Funções de execução ao iniciar
def generate_map(region, index):
    latitude, longitude = get_center_point(region, index)
    geo_map = folium.Map(location=(latitude, longitude),
                         zoom_start=12)
    return geo_map


def load_geojson():
    try:
        with open("poligon2.geojson", "r", encoding="UTF-8") as file:
            return geojson.load(file)
    except FileNotFoundError:
        print("Arquivo não encontrado\n")
        return {}

    except json.JSONDecodeError:
        print("Foi impossível extrair as informações\n")
        return {}


def get_polygon_vertice(region, index):
    geometry = region["features"][index]["geometry"]
    coordinates = []
    if geometry["type"] == "Polygon":
        coordinates = geometry["coordinates"][0].copy()
        if coordinates and coordinates[0] == coordinates[-1]:
            coordinates.pop()

    elif geometry["type"] == "MultiPolygon":
        for polygon in geometry["coordinates"]:
            vertices = polygon[0].copy()

            if vertices and vertices[0] == vertices[-1]:
                vertices.pop()

            coordinates.append(vertices)

    elif geometry["type"] == "Point":
        vertices = geometry["coordinates"].copy()
        coordinates = vertices

    else:
        print(f"{geometry["type"]} não possui tratamento")

    return coordinates


def get_properties(region, index):
    return region["features"][index]["properties"]


def get_geometry_type(region, index):
    return region["features"][index]["geometry"]["type"]


# Funções secundárias(chamadas dentro de outra função)
def define_region_features(region, index):
    polygon_vertices = get_polygon_vertice(region, index)
    region_properties = get_properties(region, index)
    geometry_type = get_geometry_type(region, index)
    return polygon_vertices, region_properties, geometry_type


def get_coordinate(name: str, minimum: float, maximum: float):
    while True:
        try:
            coordinate = float(input(f"Digite a {name}:\n"))
            print("")
            if not minimum <= coordinate <= maximum:
                print(f"Use números decimais de {minimum} a {maximum}\n")
                continue
            return coordinate
        except ValueError:
            show_coordinate_error()


def get_color_polygon(properties):
    if properties["weather"]["temperature_2m"] >= 40:
        return "red"
    elif properties["weather"]["temperature_2m"] >= 27:
        return "orange"
    elif properties["weather"]["temperature_2m"] >= 15:
        return "green"
    elif properties["weather"]["temperature_2m"] >= 0:
        return "lightblue"
    else:
        return "blue"


def show_coordinate_error():
    print("Use coordenadas decimais")
    print("De -90 a 90 para latitudes")
    print("De -180 a 180 para longitude\n")


def get_latitude_longitude(coordinate):
    latitude = coordinate[1]
    longitude = coordinate[0]
    return latitude, longitude


def get_center_point(region, index):
    geometry = shape(region["features"][index]["geometry"])

    point = geometry.representative_point()

    latitude = point.y
    longitude = point.x
    return latitude, longitude


# Funções principais
def save_geojson(region, index, polygon_vertices, properties):
    geometry = get_geometry_type(region, index)
    coordinates = []

    if geometry == "Polygon":
        if len(polygon_vertices) < 3:
            print("Cada polígono precisa de pelo menos 3 vértices\n")
            return
        coordinates = polygon_vertices.copy()
        coordinates.append(coordinates[0])
        polygon_coordinates = geojson.Polygon([coordinates])

    elif geometry == "MultiPolygon":
        for polygon in polygon_vertices:
            if len(polygon) < 3:
                print("Cada polígono precisa de pelo menos 3 vértices\n")
                return

            vertices = polygon.copy()
            vertices.append(vertices[0])

            coordinates.append([vertices])

        polygon_coordinates = geojson.MultiPolygon(coordinates)

    elif geometry == "Point":
        vertices = polygon_vertices.copy()
        polygon_coordinates = geojson.Point(vertices)

    region["features"][index] = geojson.Feature(
        geometry=polygon_coordinates,
        properties=properties)

    with open("poligon2.geojson", "w", encoding="UTF-8") as file:
        geojson.dump(region, file,
                     ensure_ascii=False, indent=4)


def clear_map(polygon_layer):
    polygon_layer._children.clear()
    return


def show_vertices(region, index, polygon_vertices):
    geometry = region["features"][index]["geometry"]["type"]

    if geometry == "Polygon":
        for position, coordinate in enumerate(polygon_vertices):
            latitude, longitude = get_latitude_longitude(coordinate)
            print(f"O vértice {position + 1} localiza-se em:")
            print(f"La: {latitude}, Lo: {longitude}\n")
        return

    elif geometry == "Point":
        latitude, longitude = get_latitude_longitude(polygon_vertices)
        print("O ponto se localiza em:")
        print(f"La: {latitude}, Lo: {longitude}\n")

    elif geometry == "MultiPolygon":
        for order, polygon in enumerate(polygon_vertices):
            print(f"Polígono {order + 1}")
            for position, coordinate in enumerate(polygon):
                latitude, longitude = get_latitude_longitude(coordinate)
                print(f"O vértice {position + 1} localiza-se em:")
                print(f"La: {latitude}, Lo: {longitude}\n")
        return


def update_temperature(region, index, properties):
    latitude, longitude = get_center_point(region, index)

    weather_status = weather.get_weather(latitude, longitude)
    if weather_status is None:
        print("Dados meteorológicos indisponíveis\n")
        return

    properties["weather"] = weather_status
    return


def save_map(geo_map):
    geo_map.save("index2.html")


def make_polygon(polygon_vertices, properties, polygon_layer, geometry_type):
    if geometry_type == "Polygon":
        polygons = [polygon_vertices]

    elif geometry_type == "MultiPolygon":
        polygons = polygon_vertices

    elif geometry_type == "Point":
        temperature = properties.get("weather")

        if temperature is not None:
            color = get_color_polygon(properties)
        else:
            color = "red"

        folium.CircleMarker(
            location=[polygon_vertices[1], polygon_vertices[0]],
            popup=properties["name"],
            tooltip=properties.get("weather", {}).get("precipitation"),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.4
        ).add_to(polygon_layer)
        return
    else:
        print("Geometria não suportada")
        return

    if any(len(vertices) < 3 for vertices in polygons):
        print("Cada polígono precisa de pelo menos 3 vértices\n")
        return

    temperature = properties.get("weather")
    if temperature is not None:
        color = get_color_polygon(properties)
    else:
        color = "red"

    polygon_layer._children.clear()
    for vertices in polygons:
        list_polygon = []

        for longitude, latitude in vertices:
            list_polygon.append([latitude, longitude])

        folium.Polygon(
            locations=list_polygon,
            popup=properties["name"],
            tooltip=properties.get("weather", {}).get("precipitation"),
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.4
        ).add_to(polygon_layer)


def define_region(region: dict):
    if not region.get("features"):
        print("Nenhuma região cadastrada\n")
        return None

    for item in region["features"]:
        print(f"{item["properties"]["name"]}\n")
        print(f"{item["properties"]["place_id"]}\n")

    while True:
        print("Digite a ID da região ou")
        region_name = input(
            "''cancel'' para cancelar a ação\n"
                            ).strip().lower()

        if region_name.lower() != "cancel":
            try:
                for index, item in enumerate(region["features"]):
                    if item["properties"]["place_id"] == int(region_name):
                        return index
                else:
                    print("Região inválida")
            except ValueError:
                print("Região inválida")
        else:
            print("Ação cancelada\n")
            return None


def make_all_polygons(region, all_polygon_layer):
    all_polygon_layer._children.clear()

    def define_style(feature):
        properties = feature["properties"]
        temperature = properties.get("weather")

        if temperature is None:
            color = "red"
        else:
            color = get_color_polygon(properties)

        return {
            "color": color,
            "fillColor": color,
            "fillOpacity": 0.4,
            "weight": 2
        }

    folium.GeoJson(
        region,
        name="Áreas de risco",
        style_function=define_style
    ).add_to(all_polygon_layer)


def new_region():
    return city_position.new_city()


def criar_mapa(city, estate):
    region = city_position.new_city(city, estate)
    if not region or not region.get("features"):
        return None

    index = 0
    result = define_region_features(region, index)
    polygon_vertices, region_properties, geometry_type = result

    geo_map = generate_map(region, index)

    polygon_layer = folium.FeatureGroup(name="Região selecionada")
    polygon_layer.add_to(geo_map)

    make_polygon(polygon_vertices, region_properties,
                 polygon_layer, geometry_type)

    folium.LayerControl().add_to(geo_map)
    return geo_map
