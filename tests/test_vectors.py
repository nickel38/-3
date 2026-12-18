"""Сквозная проверка обоих CLI на трёх векторных программах."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ([128, 64, 32, 16, 8], [1, 2, 3, 4, 5]),
    ([255, 0, 129, 1, 200], [0, 3, 7, 8, 255]),
    ([213, 177, 92, 67, 250], [2, 4, 1, 3, 5]),
]


def invoke(module, *args):
    """Запустить модуль и проверить код завершения процесса."""
    command = [sys.executable, "-m", f"src.{module}", *args]
    subprocess.run(command, cwd=ROOT, check=True, stdout=subprocess.PIPE)


class VectorTests(unittest.TestCase):
    def test_vectors(self):
        for index, (values, shifts) in enumerate(CASES, 1):
            with self.subTest(i=index), tempfile.TemporaryDirectory() as d:
                binary = Path(d) / "program.bin"
                dump = Path(d) / "memory.json"
                source = f"examples/vector{index}.yaml"
                invoke("assembler", source, binary)
                invoke("interpreter", binary, dump, "200", "209")
                actual = json.loads(dump.read_text(encoding="utf-8"))
                result = [x // (2 ** y) for x, y in zip(values, shifts)]
                cells = enumerate(result + shifts, 200)
                expected = {str(addr): value for addr, value in cells}
                self.assertEqual(actual, expected)
