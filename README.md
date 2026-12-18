# Movilidad Sevilla–Málaga

Proyecto final de análisis de movilidad municipal hacia las capitales de Málaga y Sevilla.

- [Análisis del briefing](docs/analisis_briefing.md) y [matriz de requisitos](docs/matriz_requisitos.csv).
- [Inicio de la auditoría de Málaga](docs/inicio_auditoria_malaga.md).
- [Piloto Torremolinos → Málaga](docs/auditoria_piloto_malaga.md): dos días de diciembre de 2024, metodología, fuentes y limitaciones.
- [Script del piloto](scripts/auditar_od_malaga.py) y [pruebas](scripts/test_auditar_od_malaga.py).

Ejecuta las pruebas desde la raíz con Python 3:

```sh
python -m unittest discover -s scripts -p 'test_*.py'
```

Las matrices originales no se incluyen; se enlazan desde el informe. Esta entrega no cubre toda la movilidad de ambas provincias ni incluye todavía la aplicación final.
