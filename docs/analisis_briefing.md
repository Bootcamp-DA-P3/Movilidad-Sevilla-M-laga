# Análisis del briefing: movilidad Málaga–Sevilla

**Estado: listo para revisión conjunta.** La [matriz de requisitos](matriz_requisitos.csv) separa 14 requisitos del briefing, 12 indicaciones de clase y 3 mejoras opcionales. La presencia de un archivo en el repositorio no acredita que el requisito esté cumplido.

## Qué debe responder el producto

Con matrices oficiales de viajes origen–destino, identificar flujos relevantes hacia ambas capitales, medir la dependencia territorial y comparar laborables y festivos. El entregable es un pipeline Python reproducible y un dashboard nativo en Streamlit, no una maqueta HTML.

Para administración, el briefing pide `python app.py`, fechas y provincias configurables en `config.py`, dependencias en `requirements.txt`, geometrías DERA actualizables y arranque con `streamlit run streamlit_app.py`. Para usuarios, pide selección de provincia y tipo de día, Top N, umbral de dependencia, mapa de flujos, ranking, tarjetas, comparación y descarga del CSV filtrado.

## Fuentes y reglas de cálculo

- **[Ministerio de Transportes](https://www.transportes.gob.es/ministerio/proyectos-singulares/estudios-de-movilidad-con-big-data):** matrices OD. Antes de agregarlas, registrar edición, fechas, ámbito, nivel geográfico, definición de viaje, esquema y licencia. No dar por hecho que las zonas de movilidad equivalen 1:1 a municipios.
- **[DERA / IECA](https://www.juntadeandalucia.es/institutodeestadisticaycartografia/dega/datos-espaciales-de-referencia-de-andalucia-dera/):** límites municipales oficiales para mapas y cruce geográfico. Documentar la versión, el CRS y los códigos sin correspondencia. SIMA, SAE y otras fuentes son complementarias, no sustitutas de las matrices OD.
- **Propuesta de dependencia:** viajes del municipio a la capital / total de salidas intermunicipales observadas desde ese municipio × 100. Antes de fijar la métrica, confirmar con el equipo si «total» incluye destinos fuera de la provincia y cómo se tratan viajes internos, identificadores agregados y datos suprimidos. Denominador cero o desconocido → «sin dato», no 0 %.
- **Laborables vs. festivos:** documentar calendario y festivos aplicables, tratar fines de semana explícitamente y comparar promedios por día cuando el número de fechas difiera. «Viaje hacia la capital» no equivale por sí solo a «viaje por trabajo».

## Estado verificado en el código de main

- [run_pipeline.py](https://github.com/Leneda/andalucia-mobility-flows/blob/main/pipeline/run_pipeline.py) y [streamlit_app.py](https://github.com/Leneda/andalucia-mobility-flows/blob/main/pipeline/streamlit_app.py) ofrecen una base de ejecución y visualización reutilizable.
- [mitma_pipeline.py](https://github.com/Leneda/andalucia-mobility-flows/blob/main/pipeline/mitma_pipeline.py#L137-L152) calcula volúmenes a partir de población y coeficientes incrustados. No es una ingesta de las matrices oficiales. [dera_cartography.py](https://github.com/Leneda/andalucia-mobility-flows/blob/main/pipeline/dera_cartography.py#L87-L106) construye polígonos alrededor de centroides; no lee límites municipales oficiales.
- Separar la simulación de los resultados oficiales y corregir las etiquetas de procedencia antes de una demostración evaluable. No se validaron ejecución, cobertura ni fuentes vivas en esta revisión de código.

## Entregables y revisión

| Entregable | Formato |
|---|---|
| Análisis y trazabilidad | Markdown y CSV |
| Auditoría e inventario de datos | Markdown, CSV y notebook Jupyter |
| Datos procesados y geometrías | Parquet y GeoPackage, con metadatos |
| Pipeline, app y pruebas | Python, requirements.txt, informe de pruebas y cobertura |
| Manual de usuario, manual visual y defensa | Markdown y diapositivas en PDF/PPTX |

La primera tarea se puede cerrar cuando ambos integrantes revisen esta documentación y acuerden qué criterios se aplican. La implementación, las pruebas y la auditoría de datos se verifican por separado.
