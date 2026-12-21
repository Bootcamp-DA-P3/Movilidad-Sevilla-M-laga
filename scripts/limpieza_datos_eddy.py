from pathlib import Path
import shutil
import duckdb

# Localizamos la base de datos original.
carpeta = Path.home() / "Documents" / "Movilidad Malaga-Sevilla - Base final"

original = carpeta / "movilidad_malaga_sevilla.duckdb"
destino = carpeta / "movilidad_limpia_eddy.duckdb"

# Creamos una copia para proteger los datos originales.
if not destino.exists():
    shutil.copy2(original, destino)
    print("Copia de trabajo creada correctamente.")
else:
    print("La copia de trabajo ya existe.")

   # Trabajamos exclusivamente sobre la copia de la base.
with duckdb.connect(str(destino)) as conexion:

    # Añadimos información temporal a las dos tablas.
    for tabla in ["flujos_diarios", "capital_diaria"]:

        conexion.execute(f"""
            ALTER TABLE {tabla}
            ADD COLUMN IF NOT EXISTS dia_semana INTEGER
        """)

        conexion.execute(f"""
            ALTER TABLE {tabla}
            ADD COLUMN IF NOT EXISTS es_fin_semana BOOLEAN
        """)

        # Lunes = 1 y domingo = 7.
        conexion.execute(f"""
            UPDATE {tabla}
            SET dia_semana = isodow(fecha),
                es_fin_semana = isodow(fecha) IN (6, 7)
        """)

        print(f"Clasificacion temporal completada: {tabla}") 

        # Incorporamos el calendario de festivos de Andalucia.
import holidays

festivos = holidays.country_holidays(
    "ES", subdiv="AN", years=[2024, 2025]
)

with duckdb.connect(str(destino)) as conexion:

    # Creamos una tabla auxiliar con las fechas festivas.
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS calendario_festivos (
            fecha DATE PRIMARY KEY,
            nombre VARCHAR
        )
    """)

    # Guardamos las fechas y nombres de los festivos.
    conexion.executemany("""
        INSERT OR REPLACE INTO calendario_festivos
        VALUES (?, ?)
    """, list(festivos.items()))

    print("Calendario de festivos incorporado.")

    # Clasificamos los dias segun el calendario disponible.
with duckdb.connect(str(destino)) as conexion:

    for tabla in ["flujos_diarios", "capital_diaria"]:

        conexion.execute(f"""
            ALTER TABLE {tabla}
            ADD COLUMN IF NOT EXISTS tipo_dia VARCHAR
        """)

        conexion.execute(f"""
            UPDATE {tabla}
            SET tipo_dia = CASE
                WHEN fecha IN (
                    SELECT fecha FROM calendario_festivos
                ) THEN 'Festivo'
                WHEN es_fin_semana THEN 'Fin de semana'
                ELSE 'Laborable'
            END
        """)

        print(f"Tipo de dia incorporado: {tabla}")

        # Identificamos los valores nulos sin alterar los viajes originales.
with duckdb.connect(str(destino)) as conexion:

    conexion.execute("""
        ALTER TABLE capital_diaria
        ADD COLUMN IF NOT EXISTS estado_dato VARCHAR
    """)

    conexion.execute("""
        UPDATE capital_diaria
        SET estado_dato = CASE
            WHEN viajes_capital_estimados IS NULL
                 AND origen_mitma = capital_mitma
                THEN 'Nulo estructural'
            WHEN viajes_capital_estimados IS NULL
                THEN 'Dato ausente'
            ELSE 'Disponible'
        END
    """)

    # Comprobamos la distribucion de los registros.
    resultados = conexion.execute("""
        SELECT estado_dato, COUNT(*)
        FROM capital_diaria
        GROUP BY estado_dato
        ORDER BY estado_dato
    """).fetchall()

    for estado, cantidad in resultados:
        print(estado, cantidad)

        # Identificamos las observaciones realmente ausentes.
with duckdb.connect(str(destino), read_only=True) as conexion:

    ausentes = conexion.execute("""
        SELECT fecha, origen_mitma, capital_mitma
        FROM capital_diaria
        WHERE estado_dato = 'Dato ausente'
        ORDER BY fecha, origen_mitma
    """).fetchall()

    print("\nObservaciones ausentes:")

    for registro in ausentes:
        print(registro)

        # Creamos una vista para analizar los viajes disponibles
# hacia las capitales, sin eliminar registros originales.
with duckdb.connect(str(destino)) as conexion:

    conexion.execute("""
        CREATE OR REPLACE VIEW capital_diaria_valida AS
        SELECT *
        FROM capital_diaria
        WHERE estado_dato = 'Disponible'
    """)

    cantidad = conexion.execute("""
        SELECT COUNT(*)
        FROM capital_diaria_valida
    """).fetchone()[0]

    print("Registros disponibles para el analisis:", cantidad)

    # Validamos que la limpieza conserva todos los registros.
with duckdb.connect(str(destino), read_only=True) as conexion:

    cantidades = {
        "flujos_diarios": 3343877,
        "capital_diaria": 53640,
        "zonas": 149
    }

    print("\nValidacion de integridad:")

    for tabla, esperado in cantidades.items():

        total = conexion.execute(
            f"SELECT COUNT(*) FROM {tabla}"
        ).fetchone()[0]

        assert total == esperado, f"Error en {tabla}"

        print(f"{tabla}: {total} - CORRECTO")

        # Comparamos los datos originales con los datos transformados.
with duckdb.connect(str(destino), read_only=True) as conexion:

    conexion.execute(
        "ATTACH ? AS base_original (READ_ONLY)",
        [str(original)]
    )

    for tabla in ["flujos_diarios", "capital_diaria", "zonas"]:

        columnas = conexion.execute(
            f"DESCRIBE base_original.{tabla}"
        ).fetchall()

        campos = ", ".join(f'"{col[0]}"' for col in columnas)

        diferencias = conexion.execute(f"""
            SELECT COUNT(*) FROM (
                SELECT {campos} FROM base_original.{tabla}
                EXCEPT ALL
                SELECT {campos} FROM {tabla}
            )
        """).fetchone()[0]

        assert diferencias == 0, f"Diferencias en {tabla}"

        print(f"{tabla}: valores originales intactos")