def read_binary_file(binary_file: str):
    with open(binary_file, "rb") as f:
        return f.read()


def get_hex(shellcode_bytes):
    return [f"0x{byte:02x}" for byte in shellcode_bytes]


def get_asm(shellcode_hex: list):
    shellcode_str = ", ".join(shellcode_hex)
    result = f"db {shellcode_str}"

    return result


shell_code = read_binary_file("reverse_shell.bin")

xor_key = 0xAA

encoded_shellcode = bytearray()

for byte in shell_code:
    encoded_shellcode.append(byte ^ xor_key)

encoded_shellcode_hex = get_hex(encoded_shellcode)

print(get_asm(encoded_shellcode_hex))

print(f"Length: {len(encoded_shellcode_hex)}")