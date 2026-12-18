"""Проверка трансляции варианта 22."""

import unittest
from pathlib import Path

from src.assembler import parse
from src.isa import encode

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
SPEC = (EXAMPLES / "spec.yaml").read_text(encoding="utf-8")


class AssemblerTests(unittest.TestCase):
    def test_fields(self):
        self.assertEqual(parse(SPEC), [
            (15, 5, 83), (6, 2, 8), (3, 759, 6), (0, 0, 13, 782)
        ])

    def test_invalid(self):
        for row in ("LOAD, 16, 1", "READ, -1, 0", "STORE, 4194304, 1",
                    "SHR, 0, 0", "LOAD, 1, 256", "LOAD, 0, true", "BAD"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                parse(f"- [{row}]")

    def test_bytes(self):
        expected = ["AF A6 00", "46 10", "E3 5E 00 30", "00 DA 61 00 00"]
        self.assertEqual([encode(row) for row in parse(SPEC)],
                         [bytes.fromhex(item) for item in expected])
