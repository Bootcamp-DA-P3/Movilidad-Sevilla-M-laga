from pathlib import Path
import duckdb
# Base común del proyecto Málaga-Sevilla. Auditoría de Eddy.
ruta = (
    Path.home() / "Documents" / "Movilidad Malaga-Sevilla - Base final"
    / "movilidad_malaga_sevilla.duckdb"
)
# Solo lectura: esta auditoría no modifica la base original.
with duckdb.connect(str(ruta), read_only=True) as conexion:

    # Funciones auxiliares para consultas de una o varias filas.
    def consultar_fila(sql):
        return conexion.execute(sql).fetchone()
    def consultar_filas(sql):
        return conexion.execute(sql).fetchall()

    def mostrar_filas(filas):
        for fila in filas:
            print(fila)

    # 1. Inventario, tipos de datos y duplicados.
    flujos = consultar_fila("SELECT COUNT(*) FROM flujos_diarios")[0]
    capital = consultar_fila("SELECT COUNT(*) FROM capital_diaria")[0]
    print("Filas de flujos diarios:", flujos)
    print("Filas de capital y salidas:", capital)
    for tabla in ("flujos_diarios", "capital_diaria"):
        print(f"\nColumnas de {tabla}:")
        columnas = consultar_filas(f"DESCRIBE {tabla}")
        for columna in columnas:
            print(columna[0], columna[1])
    for tabla in ("flujos_diarios", "capital_diaria"):
        total = consultar_fila(f"SELECT COUNT(*) FROM {tabla}")[0]
        unicas = consultar_fila(f"SELECT COUNT(*) FROM (SELECT DISTINCT * FROM {tabla})")[0]
        print(f"\nDuplicados en {tabla}: {total - unicas}")
    duplicados_flujos = consultar_filas("""
        SELECT fecha, origen_mitma, destino_mitma, COUNT(*)
        FROM flujos_diarios
        GROUP BY fecha, origen_mitma, destino_mitma
        HAVING COUNT(*) > 1
    """)
    print("\nClaves repetidas en flujos_diarios:",
          len(duplicados_flujos))
    duplicados_capital = consultar_filas("""
        SELECT fecha, origen_mitma, capital_mitma, COUNT(*)
        FROM capital_diaria
        GROUP BY fecha, origen_mitma, capital_mitma
        HAVING COUNT(*) > 1
    """)
    print("Claves repetidas en capital_diaria:",
          len(duplicados_capital))

    # 2. Nulos: distinguir indicadores no aplicables de observaciones ausentes.
    for tabla in ("flujos_diarios", "capital_diaria"):
        print(f"\nValores nulos en {tabla}:")
        columnas = consultar_filas(f"DESCRIBE {tabla}")
        for columna in columnas:
            nombre = columna[0]
            nulos = consultar_fila(f"SELECT COUNT(*) FROM {tabla} "
                f"WHERE {nombre} IS NULL")[0]
            print(nombre, nulos)
    total_capital = consultar_fila("""
        SELECT COUNT(*) FROM capital_diaria
    """)[0]
    print("\nTotal de registros:", total_capital)
    print("Porcentaje de nulos:", round(consultar_fila("SELECT COUNT(*) FROM capital_diaria WHERE viajes_capital_estimados IS NULL")[0] / total_capital * 100, 4) if total_capital else None)
    registros_nulos = consultar_filas("""
        SELECT *
        FROM capital_diaria
        WHERE viajes_capital_estimados IS NULL
        LIMIT 10
    """)
    print("\nEjemplos de registros nulos:")
    for registro in registros_nulos:
        print(registro)
    resultado = consultar_filas("""
        SELECT origen_mitma, capital_mitma, COUNT(*)
        FROM capital_diaria
        WHERE viajes_capital_estimados IS NULL
        GROUP BY origen_mitma, capital_mitma
    """)
    print("\nDistribucion de valores nulos:")
    mostrar_filas(resultado)
    casos = consultar_filas("""
        SELECT fecha, origen_mitma, capital_mitma,
               viajes_capital_estimados,
               salidas_totales_estimadas
        FROM capital_diaria
        WHERE viajes_capital_estimados IS NULL
          AND origen_mitma <> capital_mitma
        ORDER BY fecha
    """)
    print("\nCasos excepcionales:")
    mostrar_filas(casos)
    contraste = consultar_filas("""
        SELECT c.fecha, c.origen_mitma, c.capital_mitma,
               f.viajes_estimados
        FROM capital_diaria c
        LEFT JOIN flujos_diarios f
            ON c.fecha = f.fecha
            AND c.origen_mitma = f.origen_mitma
            AND c.capital_mitma = f.destino_mitma
        WHERE c.viajes_capital_estimados IS NULL
          AND c.origen_mitma <> c.capital_mitma
        ORDER BY c.fecha
    """)
    print("\nContraste de valores nulos:")
    mostrar_filas(contraste)

    # 3. Coherencia: los viajes no pueden ser negativos ni superar las salidas.
    negativos_flujos = consultar_fila("""
        SELECT COUNT(*)
        FROM flujos_diarios
        WHERE viajes_estimados < 0
    """)[0]
    print("\nViajes negativos en flujos:", negativos_flujos)
    negativos_capital = consultar_fila("""
        SELECT COUNT(*)
        FROM capital_diaria
        WHERE viajes_capital_estimados < 0
           OR salidas_totales_estimadas < 0
    """)[0]
    print("Registros negativos en capital:", negativos_capital)
    incoherencias = consultar_fila("""
        SELECT COUNT(*)
        FROM capital_diaria
        WHERE viajes_capital_estimados > salidas_totales_estimadas
    """)[0]
    print("Registros incoherentes:", incoherencias)

    # 4. Cobertura temporal: mismo periodo para ambas provincias.
    for tabla in ("flujos_diarios", "capital_diaria"):
        fechas = consultar_fila(f"""
            SELECT MIN(fecha), MAX(fecha),
                   COUNT(DISTINCT fecha)
            FROM {tabla}
        """)
        primera_fecha = fechas[0]
        ultima_fecha = fechas[1]
        dias_disponibles = fechas[2]
        dias_esperados = (ultima_fecha - primera_fecha).days + 1
        dias_faltantes = dias_esperados - dias_disponibles
        print(f"\nValidacion temporal de {tabla}:")
        print("Primera fecha:", primera_fecha)
        print("Ultima fecha:", ultima_fecha)
        print("Dias disponibles:", dias_disponibles)
        print("Dias esperados:", dias_esperados)
        print("Dias faltantes:", dias_faltantes)

    # Fechas ausentes: pueden afectar a festivos y al entrenamiento.
    for tabla in ("flujos_diarios", "capital_diaria"):
        fechas_ausentes = consultar_filas(f"""
            SELECT CAST(dia AS DATE)
            FROM generate_series(
                DATE '2024-07-01',
                DATE '2025-06-30',
                INTERVAL '1 day'
            ) AS calendario(dia)

            EXCEPT

            SELECT fecha
            FROM {tabla}

            ORDER BY 1
        """)
        print(f"\nFechas ausentes en {tabla}:")
        for fecha in fechas_ausentes:
            print(fecha[0])

    # Cobertura por origen: una tabla completa no garantiza cada zona completa.
    for tabla in ("flujos_diarios", "capital_diaria"):
        dias_tabla = consultar_fila(f"""
            SELECT COUNT(DISTINCT fecha)
            FROM {tabla}
        """)[0]
        municipios_incompletos = consultar_filas(f"""
            SELECT origen_mitma,
                   COUNT(DISTINCT fecha) AS dias
            FROM {tabla}
            GROUP BY origen_mitma
            HAVING COUNT(DISTINCT fecha) < {dias_tabla}
            ORDER BY dias
        """)
        print(f"\nCobertura municipal en {tabla}:")
        print("Dias de referencia:", dias_tabla)
        print("Municipios con dias ausentes:",
              len(municipios_incompletos))
        mostrar_filas(municipios_incompletos)

    # 5. Territorio: prefijos 29 (Málaga) y 41 (Sevilla).
    for tabla in ("flujos_diarios", "capital_diaria"):
        municipios = consultar_filas(f"""
            SELECT LEFT(origen_mitma, 2) AS provincia,
                   COUNT(DISTINCT origen_mitma)
            FROM {tabla}
            GROUP BY provincia
            ORDER BY provincia
        """)
        print(f"\nDistribucion territorial en {tabla}:")
        mostrar_filas(municipios)
        codigos_invalidos = consultar_fila(f"""
            SELECT COUNT(*)
            FROM {tabla}
            WHERE NOT regexp_full_match(origen_mitma, '[0-9]{{5}}')
               OR LEFT(origen_mitma, 2) NOT IN ('29', '41')
        """)[0]
        print("Registros con origen fuera del criterio:",
              codigos_invalidos)

    # Los códigos especiales pueden ser agrupaciones legítimas de MITMA.
    for tabla in ("flujos_diarios", "capital_diaria"):
        codigos_especiales = consultar_filas(f"""
            SELECT origen_mitma,
                   LENGTH(origen_mitma) AS longitud,
                   COUNT(*) AS registros
            FROM {tabla}
            WHERE NOT regexp_full_match(
                origen_mitma, '[0-9]{{5}}'
            )
               OR LEFT(origen_mitma, 2) NOT IN ('29', '41')
            GROUP BY origen_mitma
            ORDER BY origen_mitma
        """)
        print(f"\nCodigos especiales en {tabla}:")
        print("Cantidad de codigos:", len(codigos_especiales))
        mostrar_filas(codigos_especiales)

    # Reconocemos el sufijo _AM sin alterar los identificadores originales.
    for tabla in ("flujos_diarios", "capital_diaria"):
        formatos = consultar_filas(f"""
            SELECT
                CASE
                    WHEN regexp_full_match(
                        origen_mitma, '[0-9]{{5}}'
                    ) THEN 'Codigo convencional'

                    WHEN regexp_full_match(
                        origen_mitma, '[0-9]{{5}}_AM'
                    ) THEN 'Codigo con sufijo AM'

                    ELSE 'Otro formato'
                END AS formato,

                COUNT(DISTINCT origen_mitma) AS codigos,
                COUNT(*) AS registros

            FROM {tabla}
            GROUP BY formato
            ORDER BY formato
        """)
        print(f"\nFormatos territoriales en {tabla}:")
        mostrar_filas(formatos)

    # Destinos y asignación de capital por provincia.
    destinos = consultar_filas("""
        SELECT LEFT(destino_mitma, 2) AS provincia,
               COUNT(DISTINCT destino_mitma) AS codigos,
               COUNT(*) AS registros
        FROM flujos_diarios
        GROUP BY provincia
        ORDER BY provincia
    """)
    print("\nDistribucion territorial de destinos:")
    mostrar_filas(destinos)
    destinos_especiales = consultar_filas("""
        SELECT DISTINCT destino_mitma
        FROM flujos_diarios
        WHERE NOT regexp_full_match(
            destino_mitma, '[0-9]{5}(_AM)?'
        )
        ORDER BY destino_mitma
    """)
    print("\nDestinos con otros formatos:", len(destinos_especiales))
    mostrar_filas(destinos_especiales)
    capitales_incorrectas = consultar_fila("""
        SELECT COUNT(*)
        FROM capital_diaria
        WHERE NOT (
            (LEFT(origen_mitma, 2) = '29'
             AND capital_mitma = '29067')
            OR
            (LEFT(origen_mitma, 2) = '41'
             AND capital_mitma = '41091')
        )
    """)[0]
    print("\nAsignaciones incorrectas de capital:",
          capitales_incorrectas)

    # 6. Integridad entre tablas: tolerancia decimal de 0.000001.
    diferencias = consultar_fila("""
        SELECT COUNT(*)
        FROM capital_diaria c
        LEFT JOIN flujos_diarios f
            ON c.fecha = f.fecha
            AND c.origen_mitma = f.origen_mitma
            AND c.capital_mitma = f.destino_mitma
        WHERE c.viajes_capital_estimados IS NOT NULL
          AND (
              f.viajes_estimados IS NULL
              OR ABS(c.viajes_capital_estimados
                     - f.viajes_estimados) > 0.000001
          )
    """)[0]
    print("\nDiferencias entre las dos tablas:", diferencias)

    # Contrastamos las salidas totales con la suma de flujos por origen y día.
    diferencias_salidas = consultar_fila("""
        WITH totales AS (
            SELECT fecha, origen_mitma,
                   SUM(viajes_estimados) AS total_viajes
            FROM flujos_diarios
            GROUP BY fecha, origen_mitma
        )
        SELECT COUNT(*)
        FROM capital_diaria c
        LEFT JOIN totales t
            ON c.fecha = t.fecha
            AND c.origen_mitma = t.origen_mitma
        WHERE t.total_viajes IS NULL
           OR ABS(c.salidas_totales_estimadas
                  - t.total_viajes) > 0.000001
    """)[0]
    print("\nDiferencias en salidas totales:",
          diferencias_salidas)

    # Investigamos las diferencias antes de decidir si son errores.
    comparacion = consultar_filas("""
        WITH totales AS (
            SELECT fecha, origen_mitma,
                   SUM(viajes_estimados) AS total_viajes
            FROM flujos_diarios
            GROUP BY fecha, origen_mitma
        )
        SELECT c.fecha,
               c.origen_mitma,
               ROUND(c.salidas_totales_estimadas, 2),
               ROUND(t.total_viajes, 2),
               ROUND(c.salidas_totales_estimadas
                     - t.total_viajes, 2)
        FROM capital_diaria c
        LEFT JOIN totales t
            ON c.fecha = t.fecha
            AND c.origen_mitma = t.origen_mitma
        ORDER BY c.fecha, c.origen_mitma
        LIMIT 10
    """)
    print("\nComparacion de salidas totales:")
    print("Fecha | Origen | Salidas | Flujos | Diferencia")
    mostrar_filas(comparacion)

    # Según build.py, flujos_diarios incluye viajes internos y entre zonas

    # de Málaga y Sevilla; capital_diaria incluye salidas a cualquier destino

    # excepto la propia zona. Por eso las sumas no tienen por qué coincidir.

    # Los nulos de la propia capital no aplican; los demás son observaciones

    # ausentes: no se sustituyen por cero sin justificación.

    # 7. Metadatos: contrastamos la metodología de construcción.
    metadatos = consultar_filas("""
        SELECT clave, valor
        FROM metadatos
        WHERE clave IN (
            'periodo',
            'cobertura',
            'flujos',
            'capital'
        )
        ORDER BY clave
    """)
    print("\nMetadatos originales de la base:")
    for clave, valor in metadatos:
        print(f"\n{clave}: {valor}")

    # 8. Catálogo: verificamos correspondencias antes de crear mapas.
    for tabla, columna in (
        ("flujos_diarios", "origen_mitma"),
        ("flujos_diarios", "destino_mitma"),
        ("capital_diaria", "origen_mitma"),
        ("capital_diaria", "capital_mitma")
    ):
        sin_correspondencia = consultar_filas(f"""
            SELECT DISTINCT t.{columna}
            FROM {tabla} t
            LEFT JOIN zonas z
                ON t.{columna} = z.zona_mitma
            WHERE z.zona_mitma IS NULL
        """)
        print(f"\nValidacion de {tabla} - {columna}:")
        print("Codigos sin correspondencia:",
              len(sin_correspondencia))
        mostrar_filas(sin_correspondencia)

    # Un catálogo con claves repetidas podría multiplicar viajes al cruzar tablas.
    zonas_duplicadas = consultar_filas("""
        SELECT zona_mitma, COUNT(*)
        FROM zonas
        GROUP BY zona_mitma
        HAVING COUNT(*) > 1
    """)
    print("\nCodigos duplicados en el catalogo territorial:",
          len(zonas_duplicadas))
    mostrar_filas(zonas_duplicadas)
    total_zonas = consultar_fila("""
        SELECT COUNT(*) FROM zonas
    """)[0]
    print("Total de zonas en el catalogo:", total_zonas)

    # 9. Resumen: conservar datos originales y documentar limitaciones.
    print("\n===== RESUMEN FINAL DE LA AUDITORIA =====")
    for tabla in ("flujos_diarios", "capital_diaria", "zonas"):
        registros = consultar_fila(f"SELECT COUNT(*) FROM {tabla}")[0]
        print(f"{tabla}: {registros:,} registros")
    print("\nLimitaciones documentadas:")
    dias = consultar_fila("SELECT COUNT(DISTINCT fecha) FROM flujos_diarios")[0]
    print(f"Cobertura temporal: {dias} de 365 dias")
    estructurales = sum(n for origen, capital, n in resultado if origen == capital)
    print(f"Valores nulos estructurales: {estructurales}")
    print(f"Observaciones ausentes: {len(casos)}")
    sufijos = consultar_fila("SELECT COUNT(DISTINCT origen_mitma) FROM flujos_diarios "
                            "WHERE regexp_full_match(origen_mitma, '[0-9]{5}_AM')")[0]
    print(f"Codigos territoriales con sufijo AM: {sufijos}")
    print("\nAuditoria de calidad finalizada.")
