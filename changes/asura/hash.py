"""The engine's string hash, Asura_GetHashID: h = h * 31 + c over the signed characters, with A-Z folded to lower
case and backslashes turned into slashes."""


def asura_hash(text):
    h = 0
    for b in text.encode('latin-1'):
        if b == 0:
            break
        if 0x41 <= b <= 0x5A:
            b += 32
        elif b == 0x5C:
            b = 0x2F
        elif b >= 0x80:
            b -= 256
        h = (h * 31 + b) & 0xFFFFFFFF
    return h
