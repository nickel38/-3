"""Формат команд УВМ варианта 22."""

from typing import NamedTuple


class Format(NamedTuple):
    """Код операции и ширины операндов в порядке B, C, D."""

    opcode: int
    widths: tuple[int, ...]


OP_BITS = 5
REG_BITS = 4
ADDRESS_BITS = 22
BYTE_BITS = 8
MEMORY_SIZE = 1 << ADDRESS_BITS
REG_COUNT = 1 << REG_BITS
FORMATS = {
    "LOAD": Format(15, (REG_BITS, BYTE_BITS)),
    "READ": Format(6, (REG_BITS, REG_BITS)),
    "STORE": Format(3, (ADDRESS_BITS, REG_BITS)),
    "SHR": Format(0, (REG_BITS, REG_BITS, ADDRESS_BITS)),
}
BY_OPCODE = {fmt.opcode: fmt.widths for fmt in FORMATS.values()}


def size(widths):
    """Округлить длину команды вверх до целого числа байтов."""
    return (OP_BITS + sum(widths) + BYTE_BITS - 1) // BYTE_BITS


def encode(row):
    """Упаковать проверенные поля начиная с младшего бита."""
    word, *args = row
    widths = BY_OPCODE[word]
    offset = OP_BITS
    for value, width in zip(args, widths):
        word |= value << offset
        offset += width
    return word.to_bytes(size(widths), "little")


def decode(memory, pc, end):
    """Прочитать команду из общей памяти и вернуть адрес следующей."""
    opcode = memory[pc] & ((1 << OP_BITS) - 1)
    if opcode not in BY_OPCODE:
        raise ValueError(f"адрес {pc}: неизвестный код {opcode}")
    widths = BY_OPCODE[opcode]
    next_pc = pc + size(widths)
    if next_pc > end:
        raise ValueError(f"адрес {pc}: неполная команда")
    bits = int.from_bytes(memory[pc:next_pc], "little") >> OP_BITS
    fields = [opcode]
    for width in widths:
        fields.append(bits & ((1 << width) - 1))
        bits >>= width
    if bits:
        raise ValueError(f"адрес {pc}: ненулевые резервные биты")
    return tuple(fields), next_pc
