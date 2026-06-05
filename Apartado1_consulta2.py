# Configuración inicial necesaria
import streamlit as st
import requests
import json
import pandas as pd

# Se guardan los valores del código de la provincia y del productor a utilizar
id_provincia = "12"   # Castellón
id_producto = "1"     # Gasolina 95 E5

# Se definen funciones para hacer las llamadas a las peticiones API con una URL pasada por parámetro. En resumen las funciones hacen:
# - Llama a una API mediante una URL pasada por parámetro
# - Realiza un timeout de 10'' por si la llamada tarda demasiado
# - Devuelve los datos en formato JSON
# - Devuelve un error controlado

# Datos para realizar la llamada a la API de postes marítimos por Provincia. Devuelve una lista diccionario con todos los datos.
def obtener_postes_maritimos():
    url = f"https://energia.serviciosmin.gob.es/ServiciosRestCarburantes/PreciosCarburantes/PostesMaritimos/FiltroProvinciaProducto/{id_provincia}/{id_producto}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        datos = response.json()

        # Guardar JSON para depuración
        # with open("postes_maritimos_streamlit.json", "w", encoding="utf-8") as archivo:
        #     json.dump(datos, archivo, indent=4, ensure_ascii=False)

        return datos.get("ListaEESSPrecio", [])
    except Exception as e:
        st.error(f"Error al conectar con la API Marítima: {e}")
        return []

# Datos para realizar la llamada a la API de consulta de Provincias. Devuelve el nombre de la provincia del código introducido por parámetro.
def obtener_provincia(id_provi):
    url = "https://energia.serviciosmin.gob.es/ServiciosRESTCarburantes/PreciosCarburantes/Listados/Provincias/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        datos = response.json()

        for i in datos:
            if i.get("IDPovincia") == id_provi:
                return i.get("Provincia", "Provincia no disponible")

        return "ID Provincia no encontrado"

    except Exception as e:
        st.error(f"Error al obtener provincias: {e}")
        return "Error"

# Datos para realizar la llamada a la API de consulta de Producto. 
# Devuelve el nombre del producto del código introducido por parámetro y su abreviatura si el segundo parámetro es TRUE.
def obtener_producto(id_produc, abreviatura):
    url = "https://energia.serviciosmin.gob.es/ServiciosRestCarburantes/PreciosCarburantes/Listados/ProductosPetroliferos/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        datos = response.json()

        for i in datos:
            if i.get("IDProducto") == id_produc:
                return i.get("NombreProductoAbreviatura" if abreviatura else "NombreProducto")

        return "ID Producto no encontrado"

    except Exception as e:
        st.error(f"Error al obtener productos: {e}")
        return "Error"

# Se configura la pagina web completa con el nombre de la pestaña y la funcionalidad del menú About
st.set_page_config(
    layout="wide", 
    page_title="Postes de Castellón y Gasolina 95 E5",
    menu_items={
        "About": "Aplicación para consultar postes de Castellón y Gasolina 95 E5. Actividad 3, apartado 1, consulta 2 de Tecnologías Emergentes"
    }
)

# Se llaman a las funciones que conectan con las APIs y devuelven los datos necesarios
provincia = obtener_provincia(id_provincia)
producto = obtener_producto(id_producto, False)
# Se obtiene la abreviatura del producto para pintarla en la cabecera de la columna de la tabla
abre_produc = obtener_producto(id_producto, True)

# Se pintan texto y valores de datos consultados por pantalla
st.markdown(f"<h1 style='text-align:center;'>Postes Marítimos de {provincia}</h1>", unsafe_allow_html=True)
st.markdown(f"<h3 style='text-align:center;'>Producto: {producto}</h3>", unsafe_allow_html=True)

# Obtener datos
postes = obtener_postes_maritimos()

# Se pintan texto y total de postes econtrados por pantalla
st.markdown(f"<p style='text-align:center;'>Total encontrados: <b>{len(postes)}</b></p>", unsafe_allow_html=True)
st.divider()

# Se pinta una tabla con el detalle de los postes encontrados
filas = []
for poste in postes:
    filas.append({
        "Localidad": poste.get("Localidad", ""),
        "Puerto": poste.get("Puerto", ""),
        "Rótulo": poste.get("Rótulo", ""),
        f"Precio {abre_produc}": poste.get("PrecioProducto", "-")
    })

df = pd.DataFrame(filas)

# Mostrar tabla
st.dataframe(df, use_container_width=True, height=None)
