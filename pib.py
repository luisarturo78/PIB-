import folium
import requests
import json

# 1. Configuración y obtención de datos del PIB (Banco Mundial)
# Indicador: NY.GDP.MKTP.CD (PIB a precios actuales)
print("Obteniendo datos de la API del banco mundial...")
url_api = 'http://api.worldbank.org/v2/country/all/indicator/NY.GDP.MKTP.CD?format=json&per_page=300&date=2022'
respuesta = requests.get(url_api)
datos_pib = respuesta.json()[1]

# Creamos un directorio para busqueda rapida: {'Nombre del pais': Valos_PIB}
pib_dict = {item['country']['value']: item['value'] for item in datos_pib if item['value']}

# 2. GeoJSON de los paises (Fronteras)
# Usamos un repositorio publico que tiene las fronteras del mundo

url_geo = 'https://raw.githubusercontent.com/python-visualization/folium/master/examples/data/world-countries.json'
geo_data = requests.get(url_geo).json()

# Filtramos solo los paises de America para este proyecto

paises_america = ["Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela",
    "Belize", "Costa Rica", "El Salvador", "Guatemala", "Honduras", "Mexico", "Nicaragua", "Panama",
    "Canada", "United States of America", "Cuba", "Dominican Republic", "Haiti", "Jamaica", "Puerto Rico"
]

# 3. Crear el mapa base centrado en el continente americano
m = folium.Map(location=[10,-80], zoom_start=3, titles='CartoDB positron')

# 4. Agregamos la capa de colores (Choropleth)
# 'RdYlGn' es la escala de rojo (Bajo) -> Amarillo -> verde (Alto)

folium.Choropleth(
    geo_data=geo_data,
    name='PIB en america',
    data=pib_dict,
    columns=[None, None], # Usamos las llaves del diccionario directamente
    key_on='feature.properties.name',
    fill_color='RdYlGn',
    fill_opacity=0.7,
    line_opacity=0.2,
    legend_name='Producto Interno Bruto (USD)',
    highlight=True
).add_to(m)

# 5. Agregar interactividad (Popus con detalles y coordenadas)
# Esta funcion agrega un marcador invisible que muestra info al hacer clic

def style_function(feature):
    return {'fillOpacity': 0, 'weight': 0}

for feature in geo_data['features']:
    nombre = feature['properties']['name']
    if nombre in paises_america:
        valor_pib = pib_dict.get(nombre, "No Disponible")
        # Coordenadas aproximadas (centro del pais para el clic)
        coords = feature['geometry']['coordinates']

        # El formato del popup
        texto_popup = f"<b>Pais:</b> {nombre}<br>" \
                      f"<b>PIB:</b> ${valor_pib:}<br>" \
                      f"<b>Coords:</b>{coords[0][0][1]}, {coords[0][0][0]}" 
        
        # Agregamos un marcador interactivo transperente sobre el pais
        folium.GeoJson(
            feature,
            style_function=lambda x: {'fillColor': '#ffffff00', 'color': '#ffffff00'},
            tooltip=f"Clic para ver detalles de {nombre}",
            popup=folium.Popup(texto_popup, max_width=300)
        ).add_to(m)


# 6. Guardar y mostrar
m.save('mapa_america_interactivo.html')
print("Listo! Abre 'mapa_america_interactivo.html' en tu navegador.")
        