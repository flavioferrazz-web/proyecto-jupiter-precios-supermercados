# Proyecto Júpiter: comparativa de precios en supermercados españoles

**Mercadona ha subido precios: ¿hay un riesgo real de perder clientes?**

Trabajo Fin de Máster del Máster en Data Analytics de Pontia (2026). Analizamos los precios de cinco cadenas de supermercados (Mercadona, Carrefour, Hipercor, Dia y Alcampo) entre julio y octubre de 2026, con datos obtenidos mediante web scraping de sus tiendas online.

![Portada del informe](dashboard/01_portada.png)

---

## Principales resultados

- **Precio:** Mercadona subió un 2,0 % de julio a octubre (mediana €/kg), pero sigue siendo la cadena más barata en 12 de 18 categorías.
- **Cesta:** comprar en Mercadona supone un ahorro de 462 € al año por persona frente a la siguiente cadena más barata. Su cesta mensual cuesta 134,80 € (octubre).
- **Cercanía:** el 40 % de sus tiendas tiene un competidor a menos de 500 m; en el 26 % de los casos, un Dia.

**Conclusión:** el precio no es el mayor riesgo. El riesgo está donde el cliente tiene una alternativa cerca.

**Recomendaciones:** vigilar la competencia cercana (empezando por Zaragoza, Barcelona y Madrid), comunicar la ventaja de precio de la cesta y ampliar la oferta Eat&Go.

> Estimaciones basadas en catálogos web y datos de consumo del MAPA. No miden ventas ni el abandono real de clientes.

---

## Informe en Power BI

### Datos: ¿qué nos dicen los datos sobre los supermercados?
46.886 productos de alimentación de cinco cadenas en 18 categorías, con la distribución de precios por supermercado y el peso de la marca blanca.

![Datos](dashboard/02_datos.png)

### Surtido: análisis competitivo de la marca blanca
Variedad, precio de entrada y posicionamiento de la marca blanca en cada cadena.

![Marca blanca](dashboard/03_marca_blanca.png)

### Cercanía: ¿dónde puede Mercadona perder clientes?
Red de 6.208 tiendas y distancia al competidor más cercano, por provincia y por zona en Madrid.

![Cercanía](dashboard/04_cercania.png)

### Ratios: ¿quién gestiona mejor su negocio?
Rentabilidad, rotaciones y estructura financiera a partir de las cuentas anuales.

![Ratios](dashboard/05_ratios.png)

### Cliente: Mercadona gana la cesta, pero no gana el carro
Coste de la cesta MAPA por persona, por comunidad autónoma y tipo de hogar.

![Cliente](dashboard/06_cliente_cesta.png)

### Eat&Go: ¿funciona el enfoque?
Análisis de compras simuladas de clientes de la línea de comida para llevar.

![Eat&Go](dashboard/07_eat_and_go.png)

### Conclusiones

![Conclusiones](dashboard/08_conclusiones.png)

---

## Proceso

1. **Extracción:** web scraping de los catálogos online de cada cadena en tres periodos (julio, septiembre y octubre).
2. **Limpieza:** unificación de los cinco supermercados en un esquema común de 9 columnas, con cálculo del precio por kg, litro o unidad.
3. **Análisis:** comparación de precios, surtido y marca blanca entre cadenas y periodos.
4. **Cercanía:** geolocalización de tiendas para medir la distancia a la competencia.
5. **Visualización:** informe en Power BI con navegación por secciones.

---

## Mi aportación

Me encargué de **Hipercor**, del análisis de **cercanía** y del **diseño del informe en Power BI**:

- **Scraper con Python y Selenium** (`scraper_hipercor.py`): recorre las 12 secciones del supermercado online, gestiona la paginación, el banner de cookies y los reintentos. Al corregir la lógica de paginación y añadir las categorías que faltaban, el dataset pasó de unos 4.000 a más de 17.000 productos.
- **Limpieza de datos** (`Limpieza_Hipercor.ipynb`): procesa los tres meses en un único notebook. Extrae el formato del envase desde la URL con expresiones regulares, corrige decimales perdidos y packs, trata outliers, reasigna las categorías a la nomenclatura común y valida los precios entre periodos. Resultado: 17.022 productos en julio, 13.424 en septiembre y 16.538 en octubre.
- **Diseño del informe en Power BI:** layout completo del informe, con portada, navegación por secciones (Datos, Precio, Surtido, Cercanía, Cliente y Conclusiones) y un estilo visual común en todas las páginas.
- **Página de Cercanía:** red de 6.208 tiendas, tiendas por 100.000 habitantes, competidor a menos de 500 m por provincia y cuota por distancia al centro en Madrid.

---

## Estructura del repositorio

| Archivo | Descripción |
|---|---|
| `scraper_hipercor.py` | Extracción de productos de Hipercor con Selenium |
| `Limpieza_Hipercor.ipynb` | Limpieza y validación de los datos de Hipercor |
| `dashboard/` | Capturas de las páginas del informe en Power BI |

---

## Herramientas

Python (pandas, NumPy, Selenium, expresiones regulares) · Google Colab · Power BI

---

## Equipo

| Integrante | Scraping y limpieza | Página del informe |
|---|---|---|
| **Flávio Ferraz** | Hipercor | Cercanía y diseño del informe |
| **Luciana** | Carrefour | Datos |
| **Gabriela** | Alcampo | Marca blanca |
| **Carles** | Mercadona | Cliente (CCAA y unidades familiares) |
| **Yabel** | Dia | Ratios |

---

*Proyecto con fines académicos. Los datos se obtuvieron de las tiendas online públicas de cada cadena, con pausas entre peticiones para no sobrecargar los sitios.*
