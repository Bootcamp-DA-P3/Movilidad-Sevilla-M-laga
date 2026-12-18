# Inicio de auditoría de datos: Málaga

**Resultado de revisión estática:** el repositorio tiene una base de Streamlit, exportación y cálculos, pero los viajes actuales se estiman con coeficientes fijos y las geometrías son generadas. Ninguna de esas salidas acredita movilidad municipal observada. El catálogo incrustado contiene 22 códigos distintos de Málaga y 24 de Sevilla; estas cifras describen el prototipo, no la cobertura oficial. Ver `analisis_briefing.md` para referencias de código.

## Primer trabajo verificable

1. **Muestra oficial OD:** escoger y documentar, en una misma edición, al menos un laborable y un festivo comparables; descargar solo la muestra necesaria. Registrar URL, licencia, periodo, nivel, fecha de descarga y SHA-256. Mantener el bruto fuera de Git.
2. **Calidad y granularidad:** inspeccionar columnas, tipos, unidades, nulos, valores suprimidos y duplicados sobre la clave completa de la edición. No eliminar registros que difieren en dimensiones válidas. Documentar qué códigos son zonas, municipios o agregaciones.
3. **Cruce DERA:** usar la capa de términos municipales del IECA y la correspondencia oficial si hace falta. Cuantificar municipios, códigos sin cruce y volumen observacional sin asignar. No repartir zonas agregadas sin un método defensible.
4. **Prueba reproducible:** validar a mano un flujo hacia Málaga y su denominador, comparar los totales antes y después de agregar, y registrar fechas y cobertura. Revisar con Sevilla antes de fijar el contrato común de datos.
5. **Reutilización:** conservar la estructura de Streamlit y exportación cuando pasen las pruebas; reemplazar el origen de los datos. Mantener los ejemplos simulados separados y rotulados.

**Evidencias previstas:** `inventario_fuentes_malaga.csv`, `diccionario_datos_malaga.csv`, `01_auditoria_malaga.ipynb`, `viabilidad_requisitos_malaga.csv` e `informe_auditoria_malaga.md`. Todavía no se han generado ni validado matrices de viajes oficiales como parte de esta revisión.
