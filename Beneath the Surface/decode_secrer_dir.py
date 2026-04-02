encoded = [
    0x293b3f75,
    0x05283f2e,
    0x34342f38,
    0x3f290523,
    0x2e3f2839,
    0x282f3805,
    0x2d352828
]

key = (0xB5 ^ 0xFF) + 0x10
print(hex(key))# 0x5A

decoded = []

for val in encoded:
    # little-endian: extract lowest byte first
    for j in range(4):
        byte = (val >> (j * 8)) & 0xFF
        decoded.append(byte ^ key)

# trim null bytes
decoded_str = bytes(decoded).rstrip(b'\x00').decode()
print("Recovered secret:")
print(decoded_str)
