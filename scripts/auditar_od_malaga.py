"""Auditoría de dos matrices municipales del Ministerio sin cargar todos los datos en RAM."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ORIGEN = "29901"  # Torremolinos
CAPITAL = "29067"  # Málaga

def audit(path: Path, day: str) -> dict:
    by_hour = defaultdict(Decimal)
    outgoing = defaultdict(Decimal)
    domestic = Decimal(0)
    pairs = set()
    duplicates = rows = origin_rows = pair_rows = 0
    with path.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, delimiter="|", strict=True)
        header = next(reader)
        indexes = {k: header.index(k) for k in ("fecha", "periodo", "origen", "destino", "viajes", "viajes_km")}
        for row in reader:
            rows += 1
            if len(row) != len(header) or row[indexes["fecha"]] != day:
                raise ValueError(f"{path.name}: fila {reader.line_num} no válida")
            if row[indexes["origen"]] != ORIGEN:
                continue
            origin_rows += 1
            hour = row[indexes["periodo"]]
            if hour not in {f"{i:02d}" for i in range(24)}:
                raise ValueError(f"Tramo horario inesperado: {hour}")
            value = Decimal(row[indexes["viajes"]])
            if not value.is_finite() or value < 0:
                raise ValueError("Número de viajes no válido")
            dest = row[indexes["destino"]]
            if dest == ORIGEN:
                domestic += value
                continue
            outgoing[dest] += value
            if dest == CAPITAL:
                pair_rows += 1
                key = tuple(v for i, v in enumerate(row) if i not in (indexes["viajes"], indexes["viajes_km"]))
                duplicates += key in pairs
                pairs.add(key)
                by_hour[hour] += value
    total = sum(outgoing.values(), Decimal(0))
    trips = sum(by_hour.values(), Decimal(0)) if pair_rows else None
    if trips is not None and trips != outgoing[CAPITAL]:
        raise ValueError("No concuerdan los totales por destino y por hora")
    return {
        "fecha": day, "archivo": path.name, "bytes": path.stat().st_size, "sha256": sha,
        "filas": rows, "filas_origen": origin_rows, "filas_par": pair_rows,
        "claves_repetidas_par": duplicates, "destinos_distintos": len(outgoing),
        "horas_con_registros_del_par": len(by_hour), "viajes_a_malaga": trips,
        "salidas_a_otras_zonas": total, "viajes_internos": domestic,
        "porcentaje_a_malaga": (trips * 100 / total).quantize(Decimal("0.01")) if trips is not None and total else None,
    }

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directorio", type=Path, help="Carpeta con los dos CSV.gz originales")
    args = cli.parse_args()
    dates = ("20241205", "20241206")
    print(json.dumps([
        audit(args.directorio / f"{date}_Viajes_municipios.csv.gz", date) for date in dates
    ], default=str, ensure_ascii=False))
