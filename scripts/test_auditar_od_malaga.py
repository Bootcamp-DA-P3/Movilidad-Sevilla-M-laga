from decimal import Decimal
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from auditar_od_malaga import audit

class AuditTests(unittest.TestCase):
    def make_matrix(self, directory, body):
        path = Path(directory) / "fixture.csv.gz"
        with gzip.open(path, "wt", encoding="utf-8") as file:
            file.write("fecha|periodo|origen|destino|residencia|viajes|viajes_km\n" + body)
        return path

    def test_denominator_excludes_internal_and_other_origins(self):
        with TemporaryDirectory() as d:
            matrix = self.make_matrix(d,
                "20241205|00|29901|29067|29|1.125|2.4\n"
                "20241205|01|29901|29067|29|2.875|4.4\n"
                "20241205|01|29901|28079|29|4|16\n"
                "20241205|02|29901|29901|29|19|38\n"
                "20241205|02|29067|29901|29|10|20\n")
            result = audit(matrix, "20241205")
            self.assertEqual(result["viajes_a_malaga"], Decimal("4.000"))
            self.assertEqual(result["salidas_a_otras_zonas"], Decimal("8.000"))
            self.assertEqual(result["porcentaje_a_malaga"], Decimal("50.00"))

    def test_missing_pair_is_not_zero(self):
        with TemporaryDirectory() as d:
            matrix = self.make_matrix(d, "20241205|01|29901|28079|29|4|16\n")
            result = audit(matrix, "20241205")
            self.assertIsNone(result["viajes_a_malaga"])
            self.assertIsNone(result["porcentaje_a_malaga"])

    def test_duplicate_dimensions_are_flagged(self):
        with TemporaryDirectory() as d:
            row = "20241205|00|29901|29067|29|1.125|2.4\n"
            matrix = self.make_matrix(d, row * 2)
            result = audit(matrix, "20241205")
            self.assertEqual(result["claves_repetidas_par"], 1)

    def test_wrong_date_fails(self):
        with TemporaryDirectory() as d:
            matrix = self.make_matrix(d, "20241206|01|29901|28079|29|4|16\n")
            with self.assertRaises(ValueError):
                audit(matrix, "20241205")

if __name__ == "__main__":
    unittest.main()
