# SPDX-License-Identifier: AGPL-3.0-or-later
"""LAN IP detection & pure-Python spec-compliant QR Code SVG generator (ISO/IEC 18004, Byte mode, ECC-L)."""

import socket
from typing import List, Tuple

# GF(256) with primitive polynomial 0x11d (x^8 + x^4 + x^3 + x^2 + 1)
_EXP = [0] * 512
_LOG = [0] * 256
_v = 1
for _i in range(255):
    _EXP[_i] = _v
    _LOG[_v] = _i
    _v <<= 1
    if _v & 0x100:
        _v ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def _rs_generator(degree: int) -> List[int]:
    poly = [1]
    for i in range(degree):
        nxt = [0] * (len(poly) + 1)
        factor = _EXP[i]
        for j, coeff in enumerate(poly):
            nxt[j] ^= coeff
            nxt[j + 1] ^= _gf_mul(coeff, factor)
        poly = nxt
    return poly


def _rs_remainder(data: List[int], ec_count: int) -> List[int]:
    gen = _rs_generator(ec_count)
    res = list(data) + [0] * ec_count
    for i in range(len(data)):
        coef = res[i]
        if coef != 0:
            for j in range(1, len(gen)):
                res[i + j] ^= _gf_mul(gen[j], coef)
    return res[len(data):]


# QR Versions 1..5, Level L (single block, plenty for LAN URLs up to 106 bytes)
# (version, size, total_data_codewords, ec_codewords, alignment_centers)
_QR_SPECS: List[Tuple[int, int, int, int, List[int]]] = [
    (1, 21, 19, 7, []),
    (2, 25, 34, 10, [6, 18]),
    (3, 29, 55, 15, [6, 22]),
    (4, 33, 80, 20, [6, 26]),
    (5, 37, 108, 26, [6, 30]),
]

# Precomputed 15-bit format strings for ECC-L (01) and masks 0..7 (with XOR mask 0x5412)
_FORMAT_BITS_L = [
    0x77C4, 0x72F3, 0x7DAA, 0x789D,
    0x662F, 0x6318, 0x6C41, 0x6976,
]


def _encode_qr_matrix(text: str) -> List[List[bool]]:
    payload = text.encode("utf-8")
    spec = None
    for s in _QR_SPECS:
        # Byte mode overhead: 4-bit mode + 8-bit length + 4-bit terminator = 2 bytes max
        if len(payload) <= s[2] - 2:
            spec = s
            break
    if spec is None:
        payload = payload[:106]
        spec = _QR_SPECS[-1]

    _ver, size, data_cap, ec_count, align = spec

    # Build bit stream (Mode 0100 = Byte)
    bits: List[int] = [0, 1, 0, 0]
    for b in range(7, -1, -1):
        bits.append((len(payload) >> b) & 1)
    for byte in payload:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)
    for _ in range(min(4, data_cap * 8 - len(bits))):
        bits.append(0)
    while len(bits) % 8 != 0:
        bits.append(0)

    data_bytes = [
        int("".join(str(bits[i + k]) for k in range(8)), 2)
        for i in range(0, len(bits), 8)
    ]
    pad_cycle = (0xEC, 0x11)
    pi = 0
    while len(data_bytes) < data_cap:
        data_bytes.append(pad_cycle[pi % 2])
        pi += 1

    ec_bytes = _rs_remainder(data_bytes, ec_count)
    all_bytes = data_bytes + ec_bytes
    all_bits: List[int] = []
    for byte in all_bytes:
        for b in range(7, -1, -1):
            all_bits.append((byte >> b) & 1)

    # Initialize matrix & function mask
    grid = [[False] * size for _ in range(size)]
    is_fn = [[False] * size for _ in range(size)]

    def set_fn(r: int, c: int, val: bool) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            is_fn[r][c] = True

    def draw_finder(r0: int, c0: int) -> None:
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    on_border = dr in (0, 6) or dc in (0, 6)
                    in_center = 2 <= dr <= 4 and 2 <= dc <= 4
                    set_fn(r, c, in_outer and (on_border or in_center))

    draw_finder(0, 0)
    draw_finder(0, size - 7)
    draw_finder(size - 7, 0)

    # Timing patterns
    for i in range(8, size - 8):
        set_fn(6, i, i % 2 == 0)
        set_fn(i, 6, i % 2 == 0)

    # Alignment patterns
    for r in align:
        for c in align:
            if is_fn[r][c]:
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    val = max(abs(dr), abs(dc)) != 1
                    set_fn(r + dr, c + dc, val)

    # Dark module & reserve format info strips
    set_fn(size - 8, 8, True)
    for i in range(9):
        if i != 6:
            is_fn[8][i] = True
            is_fn[i][8] = True
    for i in range(size - 8, size):
        is_fn[8][i] = True
        is_fn[i][8] = True

    # Place data bits in zigzag columns
    bit_idx = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_fn[r][c]:
                    val = bool(all_bits[bit_idx]) if bit_idx < len(all_bits) else False
                    grid[r][c] = val
                    bit_idx += 1
        upward = not upward
        col -= 2

    # Apply Mask 0 ((r + c) % 2 == 0) — clean & reliable for short URLs
    mask_id = 0
    for r in range(size):
        for c in range(size):
            if not is_fn[r][c] and ((r + c) % 2 == 0):
                grid[r][c] = not grid[r][c]

    # Write 15-bit format info for ECC-L + Mask 0
    fmt = _FORMAT_BITS_L[mask_id]
    f_bits = [(fmt >> i) & 1 for i in range(14, -1, -1)]
    # Top-left horizontal & vertical
    h_coords = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8)]
    v_coords = [(7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    for idx, (r, c) in enumerate(h_coords + v_coords):
        grid[r][c] = bool(f_bits[idx])
    # Bottom-left vertical & top-right horizontal
    for idx in range(7):
        grid[size - 1 - idx][8] = bool(f_bits[idx])
    for idx in range(7, 15):
        grid[8][size - 15 + idx] = bool(f_bits[idx])

    return grid


def generate_qr_svg(text: str, *, dark: str = "#070b14", light: str = "#ffffff", quiet: int = 3) -> str:
    """Return a crisp, scannable standalone SVG string for `text`."""
    matrix = _encode_qr_matrix(text)
    n = len(matrix)
    total = n + quiet * 2
    rects: List[str] = []
    for r, row in enumerate(matrix):
        for c, cell in enumerate(row):
            if cell:
                rects.append(f'<rect x="{c + quiet}" y="{r + quiet}" width="1" height="1"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total} {total}" '
        f'shape-rendering="crispEdges" role="img" aria-label="QR Code for {text}">'
        f'<rect width="{total}" height="{total}" fill="{light}"/>'
        f'<g fill="{dark}">{"".join(rects)}</g>'
        f"</svg>"
    )


def detect_lan_ipv4() -> str:
    """Best-effort detection of the active local network IPv4 address (no internet traffic sent)."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            ip = s.getsockname()[0]
            if ip and not ip.startswith("127."):
                return ip
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and not ip.startswith("127."):
                return ip
    except OSError:
        pass
    return "127.0.0.1"
