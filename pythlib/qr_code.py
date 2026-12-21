"""Minimal QR Code encoder (ISO/IEC 18004, Model 2).

Byte mode only, versions 1 through 10, error correction L/M/Q/H.
The result is a module matrix: 1 is dark, 0 is light. Drawing and the
quiet zone stay with the caller. No image writer lives here.
"""

from __future__ import annotations

# (ecc codewords per block, group1 blocks, group1 data, group2 blocks, group2 data)
_BLOCKS = {
    1: {"L": (7, 1, 19, 0, 0), "M": (10, 1, 16, 0, 0), "Q": (13, 1, 13, 0, 0), "H": (17, 1, 9, 0, 0)},
    2: {"L": (10, 1, 34, 0, 0), "M": (16, 1, 28, 0, 0), "Q": (22, 1, 22, 0, 0), "H": (28, 1, 16, 0, 0)},
    3: {"L": (15, 1, 55, 0, 0), "M": (26, 1, 44, 0, 0), "Q": (18, 2, 17, 0, 0), "H": (22, 2, 13, 0, 0)},
    4: {"L": (20, 1, 80, 0, 0), "M": (18, 2, 32, 0, 0), "Q": (26, 2, 24, 0, 0), "H": (16, 4, 9, 0, 0)},
    5: {"L": (26, 1, 108, 0, 0), "M": (24, 2, 43, 0, 0), "Q": (18, 2, 15, 2, 16), "H": (22, 2, 11, 2, 12)},
    6: {"L": (18, 2, 68, 0, 0), "M": (16, 4, 27, 0, 0), "Q": (24, 4, 19, 0, 0), "H": (28, 4, 15, 0, 0)},
    7: {"L": (20, 2, 78, 0, 0), "M": (18, 4, 31, 0, 0), "Q": (18, 2, 14, 4, 15), "H": (26, 4, 13, 1, 14)},
    8: {"L": (24, 2, 97, 0, 0), "M": (22, 2, 38, 2, 39), "Q": (22, 4, 18, 2, 19), "H": (26, 4, 14, 2, 15)},
    9: {"L": (30, 2, 116, 0, 0), "M": (22, 3, 36, 2, 37), "Q": (20, 4, 16, 4, 17), "H": (24, 4, 12, 4, 13)},
    10: {"L": (18, 2, 68, 2, 69), "M": (26, 4, 43, 1, 44), "Q": (24, 6, 19, 2, 20), "H": (28, 6, 15, 2, 16)},
}
_ECC_BITS = {"L": 0b01, "M": 0b00, "Q": 0b11, "H": 0b10}
_ALIGN = {
    1: (),
    2: (6, 18),
    3: (6, 22),
    4: (6, 26),
    5: (6, 30),
    6: (6, 34),
    7: (6, 22, 38),
    8: (6, 24, 42),
    9: (6, 26, 46),
    10: (6, 28, 50),
}
_REMAINDER = {1: 0, 2: 7, 3: 7, 4: 7, 5: 7, 6: 7, 7: 0, 8: 0, 9: 0, 10: 0}


def _gf_tables():
    exp = [0] * 512
    log = [0] * 256
    value = 1
    for index in range(255):
        exp[index] = value
        log[value] = index
        value <<= 1
        if value & 0x100:
            value ^= 0x11D
    for index in range(255, 512):
        exp[index] = exp[index - 255]
    return exp, log


_EXP, _LOG = _gf_tables()


def _gf_mul(left, right):
    if left == 0 or right == 0:
        return 0
    return _EXP[_LOG[left] + _LOG[right]]


def _rs_generator(degree):
    poly = [1]
    for index in range(degree):
        nxt = [0] * (len(poly) + 1)
        for offset, coef in enumerate(poly):
            nxt[offset] ^= coef
            nxt[offset + 1] ^= _gf_mul(coef, _EXP[index])
        poly = nxt
    return poly


def _rs_encode(data, degree):
    generator = _rs_generator(degree)
    ecc = [0] * degree
    for byte in data:
        factor = byte ^ ecc[0]
        ecc = ecc[1:] + [0]
        if factor:
            for index in range(degree):
                ecc[index] ^= _gf_mul(generator[index + 1], factor)
    return ecc


def _data_codewords(payload, version, ecc):
    _ecc_per, g1, d1, g2, d2 = _BLOCKS[version][ecc]
    capacity = g1 * d1 + g2 * d2
    bits = []

    def push(value, width):
        for shift in range(width - 1, -1, -1):
            bits.append((value >> shift) & 1)

    push(0b0100, 4)
    push(len(payload), 8 if version < 10 else 16)
    for byte in payload:
        push(byte, 8)
    capacity_bits = capacity * 8
    if len(bits) > capacity_bits:
        raise ValueError("payload does not fit this QR version")
    push(0, min(4, capacity_bits - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    pad = (0xEC, 0x11)
    index = 0
    while len(bits) < capacity_bits:
        push(pad[index % 2], 8)
        index += 1
    return [int("".join(str(bit) for bit in bits[offset:offset + 8]), 2) for offset in range(0, capacity_bits, 8)]


def _interleave(data, version, ecc):
    ecc_per, g1, d1, g2, d2 = _BLOCKS[version][ecc]
    blocks = []
    offset = 0
    for count, width in ((g1, d1), (g2, d2)):
        for _ in range(count):
            block = data[offset:offset + width]
            offset += width
            blocks.append((block, _rs_encode(block, ecc_per)))
    message = []
    for index in range(max(len(block) for block, _ecc in blocks)):
        for block, _ecc in blocks:
            if index < len(block):
                message.append(block[index])
    for index in range(ecc_per):
        for _block, ecc_bytes in blocks:
            message.append(ecc_bytes[index])
    return message


def _size(version):
    return 17 + 4 * version


def _blank(size):
    return [[0] * size for _ in range(size)], [[False] * size for _ in range(size)]


def _mark(modules, reserved, row, col, dark):
    modules[row][col] = 1 if dark else 0
    reserved[row][col] = True


def _finder(modules, reserved, row, col):
    size = len(modules)
    for dy in range(-1, 8):
        for dx in range(-1, 8):
            rr, cc = row + dy, col + dx
            if 0 <= rr < size and 0 <= cc < size:
                dark = 0 <= dx <= 6 and 0 <= dy <= 6 and (dx in (0, 6) or dy in (0, 6) or (2 <= dx <= 4 and 2 <= dy <= 4))
                _mark(modules, reserved, rr, cc, dark)


def _alignment(modules, reserved, row, col):
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            dark = max(abs(dx), abs(dy)) != 1
            _mark(modules, reserved, row + dy, col + dx, dark)


def _function_patterns(version):
    size = _size(version)
    modules, reserved = _blank(size)
    _finder(modules, reserved, 0, 0)
    _finder(modules, reserved, 0, size - 7)
    _finder(modules, reserved, size - 7, 0)
    for index in range(size):
        if not reserved[6][index]:
            _mark(modules, reserved, 6, index, index % 2 == 0)
        if not reserved[index][6]:
            _mark(modules, reserved, index, 6, index % 2 == 0)
    centers = _ALIGN[version]
    last = centers[-1] if centers else None
    for row in centers:
        for col in centers:
            # Timing marks row 6 and column 6, but only the three finder corners omit alignment.
            if last is not None and (row, col) in ((6, 6), (6, last), (last, 6)):
                continue
            _alignment(modules, reserved, row, col)
    _mark(modules, reserved, size - 8, 8, True)
    for index in range(9):
        reserved[8][index] = True
        reserved[index][8] = True
    for index in range(8):
        reserved[8][size - 1 - index] = True
        reserved[size - 1 - index][8] = True
    if version >= 7:
        for index in range(6):
            for offset in range(3):
                reserved[index][size - 11 + offset] = True
                reserved[size - 11 + offset][index] = True
    return modules, reserved


def _place_data(modules, reserved, codewords, version):
    size = len(modules)
    bits = []
    for byte in codewords:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)
    bits.extend([0] * _REMAINDER[version])
    index = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for row in rows:
            for dc in (0, -1):
                cc = col + dc
                if reserved[row][cc]:
                    continue
                modules[row][cc] = bits[index] if index < len(bits) else 0
                index += 1
        upward = not upward
        col -= 2
    if index < len(bits):
        raise RuntimeError("QR data did not fit the matrix")


def _mask_bit(mask, row, col):
    if mask == 0:
        return (row + col) % 2 == 0
    if mask == 1:
        return row % 2 == 0
    if mask == 2:
        return col % 3 == 0
    if mask == 3:
        return (row + col) % 3 == 0
    if mask == 4:
        return (row // 2 + col // 3) % 2 == 0
    if mask == 5:
        return (row * col) % 2 + (row * col) % 3 == 0
    if mask == 6:
        return ((row * col) % 2 + (row * col) % 3) % 2 == 0
    return ((row + col) % 2 + (row * col) % 3) % 2 == 0


def _apply_mask(modules, reserved, mask):
    size = len(modules)
    out = [row[:] for row in modules]
    for row in range(size):
        for col in range(size):
            if not reserved[row][col] and _mask_bit(mask, row, col):
                out[row][col] ^= 1
    return out


def _format_bits(ecc, mask):
    data = (_ECC_BITS[ecc] << 3) | mask
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ (((rem >> 9) & 1) * 0x537)
    return ((data << 10) | rem) ^ 0x5412


def _version_bits(version):
    rem = version
    for _ in range(12):
        rem = (rem << 1) ^ (((rem >> 11) & 1) * 0x1F25)
    return (version << 12) | rem


def _draw_format(modules, ecc, mask):
    size = len(modules)
    bits = _format_bits(ecc, mask)
    positions_a = (
        [(8, index) for index in range(6)]
        + [(8, 7), (8, 8), (7, 8)]
        + [(index, 8) for index in range(5, -1, -1)]
    )
    positions_b = (
        [(size - 1 - index, 8) for index in range(7)]
        + [(8, size - 8 + index) for index in range(8)]
    )
    for index in range(15):
        dark = (bits >> (14 - index)) & 1
        row, col = positions_a[index]
        modules[row][col] = dark
        row, col = positions_b[index]
        modules[row][col] = dark


def _draw_version(modules, version):
    if version < 7:
        return
    size = len(modules)
    bits = _version_bits(version)
    for index in range(18):
        dark = (bits >> index) & 1
        row, col = index // 3, size - 11 + index % 3
        modules[row][col] = dark
        modules[col][row] = dark


def _penalty(modules):
    size = len(modules)
    score = 0
    for row in range(size):
        run = 1
        for col in range(1, size):
            if modules[row][col] == modules[row][col - 1]:
                run += 1
            else:
                if run >= 5:
                    score += 3 + (run - 5)
                run = 1
        if run >= 5:
            score += 3 + (run - 5)
    for col in range(size):
        run = 1
        for row in range(1, size):
            if modules[row][col] == modules[row - 1][col]:
                run += 1
            else:
                if run >= 5:
                    score += 3 + (run - 5)
                run = 1
        if run >= 5:
            score += 3 + (run - 5)
    for row in range(size - 1):
        for col in range(size - 1):
            if modules[row][col] == modules[row][col + 1] == modules[row + 1][col] == modules[row + 1][col + 1]:
                score += 3
    pattern = (1, 0, 1, 1, 1, 0, 1)
    for row in range(size):
        for col in range(size - 6):
            window = tuple(modules[row][col + offset] for offset in range(7))
            if window == pattern and (
                (col >= 4 and all(modules[row][col - step] == 0 for step in range(1, 5)))
                or (col + 10 < size and all(modules[row][col + 7 + step] == 0 for step in range(4)))
            ):
                score += 40
    for col in range(size):
        for row in range(size - 6):
            window = tuple(modules[row + offset][col] for offset in range(7))
            if window == pattern and (
                (row >= 4 and all(modules[row - step][col] == 0 for step in range(1, 5)))
                or (row + 10 < size and all(modules[row + 7 + step][col] == 0 for step in range(4)))
            ):
                score += 40
    dark = sum(sum(row) for row in modules)
    percent = dark * 100 / (size * size)
    score += 10 * int(abs(percent - 50) / 5)
    return score


def _choose_version(payload, ecc):
    for version in range(1, 11):
        _ecc_per, g1, d1, g2, d2 = _BLOCKS[version][ecc]
        capacity = g1 * d1 + g2 * d2
        count_bits = 8 if version < 10 else 16
        needed = 4 + count_bits + 8 * len(payload)
        if needed <= capacity * 8:
            return version
    raise ValueError("payload is longer than QR version 10 can hold")


def encode_qr(text, *, ecc="M"):
    """Encode text as a QR module matrix.

    text is encoded as UTF-8 bytes in byte mode. The smallest version from
    1 to 10 that fits is chosen. modules[row][col] is 1 for a dark module.
    The quiet zone is not included.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    if ecc not in _ECC_BITS:
        raise ValueError("ecc must be L, M, Q, or H")
    payload = text.encode("utf-8")
    version = _choose_version(payload, ecc)
    data = _data_codewords(payload, version, ecc)
    codewords = _interleave(data, version, ecc)
    base, reserved = _function_patterns(version)
    _place_data(base, reserved, codewords, version)
    best = None
    for mask in range(8):
        candidate = _apply_mask(base, reserved, mask)
        _draw_format(candidate, ecc, mask)
        _draw_version(candidate, version)
        score = _penalty(candidate)
        if best is None or score < best[0]:
            best = (score, mask, candidate)
    _score, mask, modules = best
    return {
        "text": text,
        "version": version,
        "ecc": ecc,
        "mask": mask,
        "size": len(modules),
        "modules": modules,
    }
