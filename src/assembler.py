"""Разбор программы УВМ в формате YAML."""

import argparse
from pathlib import Path

import yaml

from .isa import FORMATS, MEMORY_SIZE, encode


def parse_row(row):
    """Проверить одну команду и вернуть кортеж числовых полей."""
    if not isinstance(row, list) or not row:
        raise ValueError("ожидается непустой список")
    name, *args = row
    if not isinstance(name, str) or name not in FORMATS:
        raise ValueError(f"неизвестная команда {name!r}")
    opcode, widths = FORMATS[name]
    if len(args) != len(widths):
        raise ValueError(f"{name} требует {len(widths)} операнда")
    for field, value, width in zip("BCD", args, widths):
        limit = 1 << width
        if type(value) is not int or not 0 <= value < limit:
            raise ValueError(f"{field} должно быть целым от 0 до {limit - 1}")
    return (opcode, *args)


def parse(source):
    """Преобразовать текст YAML в список команд с диагностикой по номеру."""
    rows = yaml.safe_load(source)
    if not isinstance(rows, list) or not rows:
        raise ValueError("ожидается непустой список команд")
    result = []
    for number, row in enumerate(rows, 1):
        try:
            result.append(parse_row(row))
        except ValueError as error:
            raise ValueError(f"команда {number}: {error}") from error
    return result


def show_fields(program):
    """Вывести поля по образцу из спецификации."""
    for row in program:
        pairs = zip("ABCD", row)
        print("(" + ", ".join(f"{key}={value}" for key, value in pairs) + ")")


def main():
    """Разобрать аргументы ассемблера."""
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--fields", action="store_true")
    cli.add_argument("--test", action="store_true")
    args = cli.parse_args()
    try:
        program = parse(args.source.read_text(encoding="utf-8"))
        if args.fields:
            show_fields(program)
        chunks = [encode(row) for row in program]
        code = b"".join(chunks)
        if len(code) > MEMORY_SIZE:
            raise ValueError("программа превышает объём памяти")
        if args.output.resolve() == args.source.resolve():
            raise ValueError("укажите другой выходной файл")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(code)
        if args.test:
            for chunk in chunks:
                print(", ".join(f"0x{byte:02X}" for byte in chunk))
        print(f"Ассемблировано команд: {len(program)}")
    except (OSError, ValueError, yaml.YAMLError) as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
