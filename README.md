# Proyecto Júpiter: comparativa de precios en supermercados españoles

**¿Hay un riesgo real de que Mercadona pierda clientes?**

Trabajo Fin de Máster del Máster en Data Analytics de Pontia (2026). Analizamos los precios de cinco cadenas de supermercados (Mercadona, Carrefour, Hipercor, Dia y Alcampo) entre julio y octubre de 2026, con datos obtenidos mediante web scraping de sus tiendas online.

![Conclusiones del proyecto](conclusiones.png)

---

## Principales resultados

- **Precio:** Mercadona subió un 2,0 % de julio a octubre (mediana €/kg), pero sigue siendo la cadena más barata en 12 de 18 categorías.
- **Cesta:** comprar en Mercadona supone un ahorro de 462 € al año por persona frente a la siguiente cadena más barata. Su cesta mensual cuesta 134,80 € (octubre).
- **Cercanía:** el 40 % de sus tiendas tiene un competidor a menos de 500 m; en el 26 % de los casos, un Dia.

**Conclusión:** el precio no es el mayor riesgo. El riesgo está donde el cliente tiene una alternativa cerca.

**Recomendaciones:** vigilar la competencia cercana (empezando por Zaragoza, Barcelona y Madrid), comunicar la ventaja de precio de la cesta y ampliar la oferta Eat&Go.

> Estimaciones basadas en catálogos web y datos de consumo del MAPA. No miden ventas ni el abandono real de clientes.

---

## Proceso

1. **Extracción:** web scraping de los catálogos online de cada cadena en tres periodos (julio, septiembre y octubre).
2. **Limpieza:** unificación de los cinco supermercados en un esquema común de 9 columnas y 21 categorías, con cálculo del precio por kg, litro o unidad.
3. **Análisis:** comparación de precios, surtido y marca blanca entre cadenas y periodos.
4. **Cercanía:** geolocalización de tiendas para medir la distancia a la competencia.
5. **Visualización:** dashboards en Power BI.

---

## Mi aportación

Me encargué de **Hipercor**, del análisis de **estrategia de proximidad** y del **diseño del informe en Power BI**:

- **Scraper con Python y Selenium** (`scraper_hipercor.py`): recorre las 12 secciones del supermercado online, gestiona la paginación, el banner de cookies y los reintentos. Al corregir la lógica de paginación y añadir las categorías que faltaban, el dataset pasó de unos 4.000 a más de 17.000 productos.
- **Limpieza de datos** (`Limpieza_Hipercor.ipynb`): procesa los tres meses en un único notebook. Extrae el formato del envase desde la URL con expresiones regulares, corrige decimales perdidos y packs, trata outliers, reasigna las categorías a la nomenclatura común y valida los precios entre periodos. Resultado: 17.022 productos en julio, 13.424 en septiembre y 16.538 en octubre.
- **Diseño del informe en Power BI:** layout completo del dashboard del proyecto, con navegación por secciones (Datos, Precio, Surtido, Cercanía, Cliente y Conclusiones), estilo visual común y organización de los indicadores para contar la historia de los datos.
- **Estrategia de proximidad:** distribución de tiendas por provincia y cadena en Power BI.

---

## Estructura del repositorio

| Archivo | Descripción |
|---|---|
| `scraper_hipercor.py` | Extracción de productos de Hipercor con Selenium |
| `Limpieza_Hipercor.ipynb` | Limpieza y validación de los datos de Hipercor |
| `conclusiones.png` | Página de conclusiones del informe en Power BI |

---

## Herramientas

Python (pandas, NumPy, Selenium, expresiones regulares) · Google Colab · Power BI

---

## Equipo

- **Flávio Ferraz:** Hipercor, estrategia de proximidad y diseño del informe en Power BI
- **Luciana:** Carrefour
- **Gabi:** Alcampo
- **Carles:** Mercadona
- **Yabel:** Dia

---

*Proyecto con fines académicos. Los datos se obtuvieron de las tiendas online públicas de cada cadena, con pausas entre peticiones para no sobrecargar los sitios.*
