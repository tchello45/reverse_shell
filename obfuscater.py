#!/usr/bin/env python3
"""XOR-encode shellcode for use with obfuscated_shell.asm.

Key bytes are applied cyclically (key[i % key_len]), supporting multi-byte keys.
"""

import argparse
import sys


def parse_args():
    parser = argparse.ArgumentParser(
        description="XOR-encode a shellcode binary for use with obfuscated_shell.asm"
    )
    parser.add_argument(
        "--input", "-i",
        default="reverse_shell.bin",
        help="Input binary file (default: reverse_shell.bin)",
    )
    parser.add_argument(
        "--key", "-k",
        default="AA",
        help="XOR key as a hex string, e.g. AA or DEADBEEF (default: AA)",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Write NASM db directive to this file instead of stdout",
    )
    return parser.parse_args()


def parse_key(hex_str: str) -> bytes:
    hex_str = hex_str.strip()
    if len(hex_str) % 2 != 0:
        raise ValueError(f"Key hex string must have an even number of characters, got: {hex_str!r}")
    try:
        return bytes.fromhex(hex_str)
    except ValueError:
        raise ValueError(f"Key is not valid hexadecimal: {hex_str!r}")


def read_binary_file(path: str) -> bytes:
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found: {path!r}")


def xor_encode(data: bytes, key: bytes) -> bytearray:
    key_len = len(key)
    result = bytearray(len(data))
    for i, byte in enumerate(data):
        result[i] = byte ^ key[i % key_len]
    return result


def format_db_directive(encoded: bytearray) -> str:
    hex_values = ", ".join(f"0x{b:02x}" for b in encoded)
    return f"db {hex_values}"


def main():
    args = parse_args()

    try:
        key = parse_key(args.key)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        shellcode = read_binary_file(args.input)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    encoded = xor_encode(shellcode, key)
    db_line = format_db_directive(encoded)
    summary = f"; Payload length: {len(encoded)}, Key: {args.key.upper()}"
    output_text = f"{summary}\n{db_line}\n"

    if args.output:
        try:
            with open(args.output, "w") as f:
                f.write(output_text)
            print(f"Written to {args.output}")
        except OSError as e:
            print(f"Error writing output: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print(output_text)


if __name__ == "__main__":
    main()
