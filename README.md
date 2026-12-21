# Movilidad Sevilla–Málaga

Proyecto final de análisis de movilidad municipal hacia las capitales de Málaga y Sevilla.

## Objetivo y requisitos de la aplicación

**Objetivo.** Analizamos los principales flujos entre zonas de Málaga y Sevilla, los viajes hacia cada capital y el grado de dependencia de cada zona. Comparamos laborables y festivos para ver cómo cambian el volumen de viajes y las posiciones en el ranking.

**Usuarios.** La aplicación está pensada para quienes quieran explorar la movilidad de ambas provincias sin tener que consultar directamente la base de datos.

**Funciones.** En Streamlit, el usuario podrá elegir provincia y tipo de día, consultar un mapa de flujos y comparar gráficos y rankings. También podrá ajustar cuántas zonas se muestran, elegir el umbral de dependencia y descargar los datos filtrados en CSV.

**Criterios de aceptación.** Comprobaremos que los filtros actualicen el mapa, los gráficos y las tablas, y que las cifras mostradas y descargadas coincidan con las consultas a DuckDB. Verificaremos que los días sin archivo se distingan de los días con cero viajes y que las zonas agrupadas se mantengan como una sola unidad.

## Cómo preparamos y usamos los datos

Partimos de 360 archivos diarios del MITMA (55,13 GB) y creamos una base DuckDB de 55,06 MB para analizar la movilidad entre julio de 2024 y junio de 2025.

### Qué conservamos y por qué

- Agrupamos los viajes estimados por fecha, origen y destino para identificar los principales flujos entre zonas de Málaga y Sevilla.
- Conservamos los viajes de cada zona a su capital para comparar qué zonas aportan más viajes y cómo cambia su posición en el ranking.
- Para calcular la dependencia, dividimos los viajes a la capital entre todas las salidas de la zona. Incluimos los destinos externos y excluimos los viajes dentro de la propia zona.
- Cruzamos la fecha con el calendario para comparar las medias diarias de laborables, fines de semana y festivos comunes.

### Cómo comprobamos la base

Con `extract.py` seleccionamos y sumamos los viajes diarios. Con `build.py` construimos la base DuckDB.

Con `check.py` contrastamos los resultados del 5 y 6 de diciembre de 2024 con la prueba inicial. Con `validate.py` reabrimos la base y verificamos los 360 días disponibles.

Marcamos las cinco fechas sin archivo como días sin datos. Mantenemos las zonas agrupadas sin repartir sus viajes entre municipios.

### Próximo paso

Haremos la limpieza por separado sobre copias de la misma base y compararemos los resultados antes de integrarlos.