# Auditoría piloto: Torremolinos → Málaga

Se analizaron dos matrices diarias del [estudio básico del Ministerio de Transportes](https://cdn.transportes.gob.es/portal-web-transportes/ministerio/bigdata/a3_informe_metodologico_resumen_v3.pdf), zonificación municipal. Son datos oficiales de viajes estimados mediante expansión de una muestra; no son conteos directos de personas ni datos en tiempo real.

## Resultado

| Fecha | Filas nacionales | Viajes estimados hacia Málaga | Salidas estimadas de Torremolinos a otras zonas | Proporción hacia Málaga |
| --- | ---: | ---: | ---: | ---: |
| 05/12/2024 · jueves laborable | 14.638.145 | 48.822,449 | 104.070,821 | 46,91 % |
| 06/12/2024 · viernes festivo nacional | 12.396.652 | 38.555,303 | 87.125,215 | 44,25 % |

**Correspondencia comprobada:** Torremolinos `29901` y Málaga `29067` existen como identificadores propios en la [zonificación oficial](https://movilidad-opendata.mitma.es/zonificacion/zonificacion_municipios/zonificacion_municipios.dbf). La [tabla de correspondencia censal](https://movilidad-opendata.mitma.es/zonificacion/relacion_ine_zonificacionMitma.csv) devuelve una relación 1:1 en ambos sentidos para estos dos códigos. No se asignaron viajes de zonas agregadas a ninguno de los dos municipios.

**Cálculo:** suma de `viajes` para el origen `29901` y el destino `29067` a lo largo de 24 tramos horarios. El denominador excluye el destino interno `29901`, pero incluye todos los demás destinos publicados, también los de fuera de la provincia y la categoría `externo` si aparece. El cálculo no filtra por residencia ni por motivo. Se comprobó que la suma por destino coincide con la suma por franja horaria, y no se detectaron claves dimensionales repetidas en las 5863 y 5459 filas del par.

**Interpretación:** el viernes festivo tuvo un 21,03 % menos de viajes estimados en este trayecto que el jueves. Son dos fechas consecutivas de un puente y distintos días de la semana: no permiten aislar el efecto del festivo, estimar un patrón habitual ni concluir que Torremolinos sea un «municipio dormitorio». La métrica es preliminar, no un porcentaje de personas residentes. El [calendario laboral del BOE](https://www.boe.es/buscar/doc.php?id=BOE-A-2023-22014) confirma el festivo del 6 de diciembre.

## Reproducción

Guardar los dos CSV.gz originales en una carpeta local de datos, **fuera del repositorio**. Los ficheros se consultaron el 18/12/2026; sus observaciones corresponden a diciembre de 2024.

| Descarga oficial | Bytes comprimidos | SHA-256 |
| --- | ---: | --- |
| [20241205_Viajes_municipios.csv.gz](https://movilidad-opendata.mitma.es/estudios_basicos/por-municipios/viajes/ficheros-diarios/2024-12/20241205_Viajes_municipios.csv.gz) | 162096871 | `9d03ed6056ff4f975b83446322ebdac4e67c9986297d50c207aa8b2722dd3286` |
| [20241206_Viajes_municipios.csv.gz](https://movilidad-opendata.mitma.es/estudios_basicos/por-municipios/viajes/ficheros-diarios/2024-12/20241206_Viajes_municipios.csv.gz) | 137908785 | `1f3bfa1910b2d86c3ff68b899ec56531a271ff8a0e121f124ade157c6814ac78` |

```bash
python scripts/auditar_od_malaga.py /ruta/local/a/los/datos
python scripts/test_auditar_od_malaga.py -v
```

Ejecutado con Python 3.13, sin dependencias externas. Pasaron cuatro pruebas con datos ficticios: denominador, par sin registros, detección de claves repetidas y fecha incorrecta. No se han publicado matrices, microdatos ni geometrías. Antes de integrar la app: ampliar a varias fechas por clase de día, acordar el denominador con Sevilla y auditar la cobertura municipal completa y el cruce con DERA.
