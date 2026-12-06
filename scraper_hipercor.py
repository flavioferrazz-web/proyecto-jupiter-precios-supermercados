"""
Scraper de productos del supermercado online de Hipercor (Proyecto Júpiter).

Recorre las categorías del supermercado, pagina cada una hasta agotar los
productos y guarda nombre, precio, formato (kg/l equivalente), id y URL
en CSV y Excel. El nombre de los archivos incluye el mes de descarga
(AAAA-MM).

Requisitos:
    pip install selenium webdriver-manager pandas openpyxl

Uso:
    python scraper_hipercor.py
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime
import time
import re
import os


# ================= CONFIGURACION =================
ruta_guardado = "."
os.makedirs(ruta_guardado, exist_ok=True)

COMPETIDOR = "Hipercor"

# Mes de descarga, usado en el nombre de los archivos de salida.
FECHA_ARCHIVO = datetime.now().strftime("%Y-%m")

CATEGORIAS = [
    {"nombre": "Frutas_y_Verduras", "url": "https://www.hipercor.es/supermercado/frescos/frutas-y-verduras/"},
    {"nombre": "Carniceria", "url": "https://www.hipercor.es/supermercado/frescos/carniceria/"},
    {"nombre": "Pescaderia", "url": "https://www.hipercor.es/supermercado/frescos/pescaderia/"},
    {"nombre": "Lacteos", "url": "https://www.hipercor.es/supermercado/lacteos/"},
    {"nombre": "Alimentacion_General", "url": "https://www.hipercor.es/supermercado/alimentacion/alimentacion-general/"},
    {"nombre": "Bebidas", "url": "https://www.hipercor.es/supermercado/bebidas/"},
    {"nombre": "Congelados", "url": "https://www.hipercor.es/supermercado/congelados/"},
    {"nombre": "Drogueria_Limpieza", "url": "https://www.hipercor.es/supermercado/drogueria-y-limpieza/"},
    {"nombre": "Mascotas", "url": "https://www.hipercor.es/supermercado/mascotas/"},
    # Categorias añadidas despues de mapear el menu completo del sitio
    # (no incluimos "ECO" ni "Club del Gourmet" porque son FILTROS que
    # reunen productos que ya existen dentro de las categorias de arriba -
    # incluirlos generaria productos duplicados en el dataset final).
    {"nombre": "Desayunos_Dulces_y_Pan", "url": "https://www.hipercor.es/supermercado/desayunos-dulces-y-pan/"},
    {"nombre": "Bebes", "url": "https://www.hipercor.es/supermercado/bebes/"},
    {"nombre": "Cuidado_Personal_y_Belleza", "url": "https://www.hipercor.es/supermercado/cuidado-personal-y-belleza/"},
]

# Categorias grandes (ej: Alimentacion_General con 3500+ productos) pueden
# necesitar mas de 140 paginas. Dejamos margen generoso.
MAX_PAGINAS = 220

# Cuantas veces reintentar una pagina que fallo antes de desistir de ella
INTENTOS_POR_PAGINA = 3

# Cuantos scrolls hacer en cada pagina, esperando entre cada uno
SCROLLS_POR_PAGINA = 4
ESPERA_ENTRE_SCROLLS = 2.0

# Espera maxima (segundos) intentando encontrar productos en la pagina antes
# de considerar que la pagina cargo (o que realmente no tiene productos = fin
# de la categoria)
ESPERA_MAX_PRODUCTOS = 12

SELECTOR_PRODUCTO = 'a[href*="/supermercado/B"]'
PATRON_PRECIO = re.compile(r"\d+,\d{2}\s*€(?:\s*/\s*\w+)?")

# Patrones para extraer el formato del producto desde su nombre.
# Primero se busca un patron tipo "6x330ml" (pack), y si no hay, uno
# simple tipo "500 g" o "1,5 kg".
PATRON_FORMATO_PACK = re.compile(
    r"(\d+)\s*[xX]\s*(\d+(?:[.,]\d+)?)\s*(kg|g|l|ml|cl)\b", re.IGNORECASE
)
PATRON_FORMATO_SIMPLE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(kg|g|l|ml|cl)\b", re.IGNORECASE
)
FACTORES_A_KG = {"kg": 1.0, "g": 0.001, "l": 1.0, "ml": 0.001, "cl": 0.01}


def extraer_formato_kg_de_texto(texto):
    """Busca en un texto (nombre o URL) un peso/volumen y lo convierte a
    un valor equivalente en kg (litros y mililitros se tratan como
    kilogramos y gramos, aproximacion estandar para comparar precios).
    Devuelve None si no encuentra ningun patron reconocible."""
    coincidencias_pack = list(PATRON_FORMATO_PACK.finditer(texto))
    if coincidencias_pack:
        cantidad, valor, unidad = coincidencias_pack[-1].groups()
        total = float(cantidad) * float(valor.replace(",", ".")) * FACTORES_A_KG[unidad.lower()]
        return round(total, 4)

    coincidencias_simple = list(PATRON_FORMATO_SIMPLE.finditer(texto))
    if coincidencias_simple:
        valor, unidad = coincidencias_simple[-1].groups()
        total = float(valor.replace(",", ".")) * FACTORES_A_KG[unidad.lower()]
        return round(total, 4)

    return None


def extraer_formato_kg(nombre_producto, url_producto):
    """Intenta extraer el formato primero desde el nombre visible del
    producto. El listado del sitio a veces muestra el nombre truncado
    (sin el peso al final), pero la URL del producto casi siempre
    conserva esa informacion completa, asi que se usa como respaldo."""
    formato = extraer_formato_kg_de_texto(nombre_producto)
    if formato is not None:
        return formato
    return extraer_formato_kg_de_texto(url_producto.replace("-", " "))


def montar_driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })
    return driver


def aceptar_cookies(driver):
    """Cierra el banner de cookies, buscando el boton de aceptar en
    varios idiomas."""
    textos_posibles = [
        "aceitar todos os cookies", "aceitar todos", "aceptar todo",
        "aceptar todas", "accept all",
    ]
    try:
        botones = driver.find_elements(By.TAG_NAME, "button")
        for boton in botones:
            texto = boton.text.strip().lower()
            if any(t in texto for t in textos_posibles):
                try:
                    boton.click()
                except Exception:
                    driver.execute_script("arguments[0].click();", boton)
                print(f"    Banner de cookies aceptado (boton: '{boton.text.strip()}').")
                time.sleep(1)
                return
    except Exception as e:
        print(f"    Aviso: error al intentar aceptar cookies: {e}")


def construir_url_pagina(url_base, pagina):
    """Formato real de paginacion del Hipercor: numero en el path de la URL."""
    if pagina == 1:
        return url_base
    return f"{url_base.rstrip('/')}/{pagina}/"


def cargar_pagina_con_reintentos(driver, url_pagina, es_primera_pagina):
    """Carga la pagina, espera de verdad a que los productos aparezcan
    (o confirma que no hay ninguno), haciendo varios scrolls. Reintenta
    si algo sale mal."""
    for intento in range(1, INTENTOS_POR_PAGINA + 1):
        try:
            driver.get(url_pagina)

            if es_primera_pagina:
                aceptar_cookies(driver)

            try:
                WebDriverWait(driver, ESPERA_MAX_PRODUCTOS).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, SELECTOR_PRODUCTO))
                )
            except Exception:
                pass

            for _ in range(SCROLLS_POR_PAGINA):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(ESPERA_ENTRE_SCROLLS)

            return True

        except Exception as e:
            print(f"    Fallo al cargar pagina (intento {intento}/{INTENTOS_POR_PAGINA}): {e}")
            time.sleep(3 * intento)

    return False


def extraer_productos_de_pagina(driver, productos_por_href):
    """Lee los productos visibles en la pagina actual y los agrega al
    diccionario acumulado (evita duplicados por href)."""
    enlaces = driver.find_elements(By.CSS_SELECTOR, SELECTOR_PRODUCTO)
    nuevos = 0

    for enlace in enlaces:
        try:
            href = enlace.get_attribute("href")
            if not href:
                continue

            es_nuevo = href not in productos_por_href
            if es_nuevo:
                productos_por_href[href] = {"nombre": "", "precio": ""}
                nuevos += 1

            if not productos_por_href[href]["nombre"]:
                texto = enlace.text.strip()
                if not texto:
                    try:
                        texto = driver.execute_script(
                            "return arguments[0].textContent || '';", enlace
                        ).strip()
                    except Exception:
                        texto = ""
                if texto:
                    productos_por_href[href]["nombre"] = texto

            if not productos_por_href[href]["precio"]:
                try:
                    contenedor = enlace.find_element(By.XPATH, "./ancestor::li[1]")
                except Exception:
                    contenedor = enlace
                try:
                    texto_contenedor = contenedor.text
                    precios_encontrados = PATRON_PRECIO.findall(texto_contenedor)
                    if precios_encontrados:
                        productos_por_href[href]["precio"] = precios_encontrados[0]
                except Exception:
                    pass
        except Exception:
            continue

    return nuevos


def scrape_categoria(driver, cat):
    print(f"\n{'='*70}\nScraping -> {cat['nombre']}\n{'='*70}")
    productos_por_href = {}
    paginas_vacias_seguidas = 0

    for pagina in range(1, MAX_PAGINAS + 1):
        url_pagina = construir_url_pagina(cat["url"], pagina)
        print(f"  Pagina {pagina}: {url_pagina}")

        ok = cargar_pagina_con_reintentos(driver, url_pagina, es_primera_pagina=(pagina == 1))
        if not ok:
            print("    No se pudo cargar esta pagina tras varios intentos. "
                  "Se continua con la siguiente por si acaso.")
            paginas_vacias_seguidas += 1
            if paginas_vacias_seguidas >= 2:
                print("    Dos fallos seguidos, terminando esta categoria.")
                break
            continue

        antes = len(productos_por_href)
        nuevos = extraer_productos_de_pagina(driver, productos_por_href)
        despues = len(productos_por_href)

        print(f"    Productos nuevos en esta pagina: {despues - antes}")

        if nuevos == 0:
            paginas_vacias_seguidas += 1
            print(f"    Pagina sin productos nuevos ({paginas_vacias_seguidas} seguidas).")
            if paginas_vacias_seguidas >= 2:
                print("    Confirmado: no hay mas productos, terminando esta categoria.")
                break
        else:
            paginas_vacias_seguidas = 0

    return productos_por_href


def productos_a_filas(productos_por_href, cat_nombre):
    filas = []
    for href, info in productos_por_href.items():
        nombre = info["nombre"]
        if not nombre:
            continue

        id_match = re.search(r"/B(\d+)-", href)
        id_producto = id_match.group(1) if id_match else ""

        filas.append({
            "categoría": cat_nombre,
            "nombre": nombre,
            "descripcion": "",
            "precio": info["precio"],
            "formato_kg": extraer_formato_kg(nombre, href),
            "fecha_de_insercion": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "id_producto": id_producto,
            "competidor": COMPETIDOR,
            "url_producto": href,
        })
    return filas


def main():
    driver = montar_driver()
    data = []

    try:
        print("Visitando la home primero...")
        driver.get("https://www.hipercor.es/")
        time.sleep(4)
        aceptar_cookies(driver)

        for cat in CATEGORIAS:
            productos_por_href = scrape_categoria(driver, cat)
            filas = productos_a_filas(productos_por_href, cat["nombre"])
            data.extend(filas)
            print(f"  >>> Total final en {cat['nombre']}: {len(filas)} productos")

            pd.DataFrame(data).to_csv(
                os.path.join(ruta_guardado, f"hipercor_productos_parcial_{FECHA_ARCHIVO}.csv"),
                index=False, encoding="utf-8-sig"
            )
            time.sleep(2)

    except Exception as e:
        print(f"Error general: {e}")
    finally:
        driver.quit()

    df = pd.DataFrame(data)
    print("\n" + "=" * 70)
    print(f"TOTAL PRODUCTOS EXTRAIDOS: {len(df)}")

    if not df.empty:
        print(df.groupby("categoría").size())
        csv_path = os.path.join(ruta_guardado, f"hipercor_productos_{FECHA_ARCHIVO}.csv")
        xlsx_path = os.path.join(ruta_guardado, f"hipercor_productos_{FECHA_ARCHIVO}.xlsx")
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        df.to_excel(xlsx_path, index=False)
        print(f"Archivos guardados en: {ruta_guardado}")
    else:
        print("No se extrajeron productos.")


if __name__ == "__main__":
    main()
