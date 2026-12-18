"""Проверки полного пути от исходного текста до памяти."""

import unittest
from pathlib import Path

from src.assembler import parse
from src.interpreter import run
from src.isa import decode, encode


def example(name):
    """Собрать и исполнить программу из examples."""
    path = Path(__file__).resolve().parents[1] / "examples" / name
    rows = parse(path.read_text(encoding="utf-8"))
    return run(b"".join(map(encode, rows)))


class MachineTests(unittest.TestCase):
    def test_copy(self):
        memory = example("copy.yaml")
        self.assertEqual(list(memory[100:106]), [17, 85, 255] * 2)

    def test_shared_memory(self):
        """STORE меняет второй байт LOAD по адресу 7, загружая 42."""
        rows = parse("""
        - [LOAD, 0, 84]
        - [STORE, 8, 0]
        - [LOAD, 1, 0]
        - [STORE, 4194303, 1]
        """)
        memory = run(b"".join(map(encode, rows)))
        self.assertEqual(memory[-1], 42)

    def test_boundaries(self):
        for row in [(15, 15, 255), (6, 15, 15), (3, 4194303, 15),
                    (0, 15, 15, 4194303)]:
            data = encode(row)
            self.assertEqual(decode(data, 0, len(data)), (row, len(data)))

    def test_invalid_binary(self):
        for data in [b"", b"\xff", b"\x0f", b"\x06\x80"]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                run(data)

    def test_shift(self):
        memory = example("shift.yaml")
        self.assertEqual(list(memory[782:784]), [212, 26])
