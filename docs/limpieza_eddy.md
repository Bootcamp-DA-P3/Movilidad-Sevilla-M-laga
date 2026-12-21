# Limpieza y calidad de datos

**Proyecto:** Movilidad Málaga-Sevilla
**Autor:** Eddy Santana Batista
**Fecha:** 21/12/2026
**Rama:** limpieza-eddy

## 1. Objetivo

Preparar los datos de movilidad para responder a las cinco
preguntas de negocio, garantizando su integridad, calidad
y trazabilidad.

## 2. Fuente de datos

Ministerio de Transportes y Movilidad Sostenible.

Periodo: 01/07/2024 - 30/06/2025.

La base inicial de aproximadamente 55 GB se redujo a
55 MB, seleccionando la información relevante para
el proyecto.

## 3. Auditoría inicial

| Indicador | Resultado |
|---|---:|
| Flujos diarios | 3.343.877 |
| Registros de capitales | 53.640 |
| Zonas territoriales | 149 |
| Días esperados | 365 |
| Días disponibles | 360 |
| Nulos estructurales | 720 |
| Datos ausentes | 3 |
| Códigos especiales AM | 27 |

## 4. Transformaciones realizadas

- Creación de una copia independiente de la base original.
- Clasificación de los días de la semana.
- Identificación de fines de semana.
- Incorporación del calendario de festivos de Andalucía.
- Clasificación de los tipos de día.
- Identificación de valores nulos estructurales.
- Identificación de observaciones ausentes.
- Creación de una vista para analizar los viajes disponibles
  hacia las capitales.

## 5. Decisiones metodológicas

No se eliminan registros ni se sustituyen valores
desconocidos por ceros.

Los valores nulos estructurales se conservan debido
a su significado metodológico.

Los códigos territoriales con sufijo AM se conservan
para evitar la pérdida de información territorial.

Los días sin información no se imputan.

## 6. Observaciones ausentes

| Fecha | Origen | Destino |
|---|---|---|
| 17/12/2024 | 41014 | 41091 |
| 24/12/2024 | 41014 | 41091 |
| 13/03/2025 | 41014 | 41091 |

## 7. Validación de resultados

- Registros eliminados: 0.
- Valores originales modificados: 0.
- Registros disponibles de viajes a capitales: 52.917.
- Conservación de los registros originales: verificada.
- Integridad de los valores originales: verificada.

## 8. Herramientas utilizadas

- Python.
- DuckDB.
- Holidays.
- Visual Studio Code.
- Git y GitHub.

## 9. Archivos del proceso

- scripts/auditoria_eddy.py
- scripts/limpieza_datos_eddy.py
- requirements.txt

## 10. Limitaciones y validación del calendario

La cobertura temporal es de 360 días sobre 365,
equivalente al 98,63 % del periodo estudiado.

Se han comparado los 12 festivos nacionales y autonómicos
de la base con las fechas de referencia del calendario
laboral de Andalucía.

Resultado: 12 coincidencias y ninguna discrepancia.

Fuentes de referencia:

- Decreto 77/2023: calendario laboral de Andalucía 2024.
- Decreto 99/2024: calendario laboral de Andalucía 2025.

No se han incorporado los festivos municipales.
Esta decisión queda pendiente de consenso con Carol.

## 11. Próxima fase

Contrastar los resultados con la limpieza independiente
de Carol, consensuar las decisiones metodológicas e
integrar el trabajo validado antes de comenzar el
análisis exploratorio de datos (EDA).