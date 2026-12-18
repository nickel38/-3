"""Выполнение двоичного файла УВМ и выгрузка диапазона памяти."""

import argparse
import json
from pathlib import Path

from .isa import FORMATS, MEMORY_SIZE, REG_COUNT, decode


def execute(row, registers, memory):
    """Применить команду к регистрам и общей памяти."""
    opcode, b, c, *extra = row
    if opcode == FORMATS["LOAD"].opcode:
        registers[b] = c
    elif opcode == FORMATS["READ"].opcode:
        registers[c] = memory[registers[b]]
    elif opcode == FORMATS["STORE"].opcode:
        memory[b] = registers[c]
    elif opcode == FORMATS["SHR"].opcode:
        address, = extra
        registers[c] = memory[address] >> registers[b]


def run(code):
    """Загрузить код с адреса ноль и исполнить до границы программы."""
    if not code or len(code) > MEMORY_SIZE:
        raise ValueError("недопустимая длина программы")
    memory = bytearray(MEMORY_SIZE)
    memory[:len(code)] = code
    registers = [0] * REG_COUNT
    pc = 0
    while pc < len(code):
        row, pc = decode(memory, pc, len(code))
        execute(row, registers, memory)
    return memory


def main():
    """Записать JSON с парами адрес–значение, включая обе границы."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("binary", type=Path)
    cli.add_argument("dump", type=Path)
    cli.add_argument("start", type=int)
    cli.add_argument("end", type=int)
    args = cli.parse_args()
    if not 0 <= args.start <= args.end < MEMORY_SIZE:
        cli.error(f"ожидается 0 <= start <= end < {MEMORY_SIZE}")
    if args.binary.resolve() == args.dump.resolve():
        cli.error("укажите отдельный файл для дампа")
    try:
        memory = run(args.binary.read_bytes())
        addresses = range(args.start, args.end + 1)
        result = {i: memory[i] for i in addresses}
        args.dump.parent.mkdir(parents=True, exist_ok=True)
        data = json.dumps(result, indent=2)
        args.dump.write_text(data + "\n", encoding="utf-8")
    except (ValueError, OSError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
