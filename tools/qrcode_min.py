"""A small QR code encoder (byte mode, versions 1-40), standard library only.

The algorithm follows Project Nayuki's QR Code generator library
(https://www.nayuki.io/page/qr-code-generator-library):

    Copyright (c) Project Nayuki. (MIT License)
    Permission is hereby granted, free of charge, to any person obtaining a copy of this software
    and associated documentation files (the "Software"), to deal in the Software without
    restriction, including without limitation the rights to use, copy, modify, merge, publish,
    distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
    Software is furnished to do so, subject to the following conditions:
    - The above copyright notice and this permission notice shall be included in all copies or
      substantial portions of the Software.
    - The Software is provided "as is", without warranty of any kind, express or implied,
      including but not limited to the warranties of merchantability, fitness for a particular
      purpose and noninfringement. In no event shall the authors or copyright holders be liable
      for any claim, damages or other liability, whether in an action of contract, tort or
      otherwise, arising from, out of or in connection with the Software or the use or other
      dealings in the Software.

    from qrcode_min import encode, to_svg
    modules = encode(b'https://example.org/abc', ecl='M')   # list of rows of booleans
    svg = to_svg(modules, border=4)
"""
import collections
import struct
import zlib

ECL_INDEX = {'L': 0, 'M': 1, 'Q': 2, 'H': 3}
ECL_FORMAT_BITS = {'L': 1, 'M': 0, 'Q': 3, 'H': 2}

ECC_CODEWORDS_PER_BLOCK = (
    (-1, 7, 10, 15, 20, 26, 18, 20, 24, 30, 18, 20, 24, 26, 30, 22, 24, 28, 30, 28, 28, 28, 28, 30, 30, 26, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),
    (-1, 10, 16, 26, 18, 24, 16, 18, 22, 22, 26, 30, 22, 22, 24, 24, 28, 28, 26, 26, 26, 26, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28),
    (-1, 13, 22, 18, 26, 18, 24, 18, 22, 20, 24, 28, 26, 24, 20, 30, 24, 28, 28, 26, 30, 28, 30, 30, 30, 30, 28, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),
    (-1, 17, 28, 22, 16, 22, 28, 26, 26, 24, 28, 24, 28, 22, 24, 24, 30, 28, 28, 26, 28, 30, 24, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30),
)
NUM_ERROR_CORRECTION_BLOCKS = (
    (-1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 4, 4, 6, 6, 6, 6, 7, 8, 8, 9, 9, 10, 12, 12, 12, 13, 14, 15, 16, 17, 18, 19, 19, 20, 21, 22, 24, 25),
    (-1, 1, 1, 1, 2, 2, 4, 4, 4, 5, 5, 5, 8, 9, 9, 10, 10, 11, 13, 14, 16, 17, 17, 18, 20, 21, 23, 25, 26, 28, 29, 31, 33, 35, 37, 38, 40, 43, 45, 47, 49),
    (-1, 1, 1, 2, 2, 4, 4, 6, 6, 8, 8, 8, 10, 12, 16, 12, 17, 16, 18, 21, 20, 23, 23, 25, 27, 29, 34, 34, 35, 38, 40, 43, 45, 48, 51, 53, 56, 59, 62, 65, 68),
    (-1, 1, 1, 2, 4, 4, 4, 5, 6, 8, 8, 11, 11, 16, 16, 18, 16, 19, 21, 25, 25, 25, 34, 30, 32, 35, 37, 40, 42, 45, 48, 51, 54, 57, 60, 63, 66, 70, 74, 77, 81),
)

MASKS = (
    lambda x, y: (x + y) % 2,
    lambda x, y: y % 2,
    lambda x, y: x % 3,
    lambda x, y: (x + y) % 3,
    lambda x, y: (x // 3 + y // 2) % 2,
    lambda x, y: x * y % 2 + x * y % 3,
    lambda x, y: (x * y % 2 + x * y % 3) % 2,
    lambda x, y: ((x + y) % 2 + x * y % 3) % 2,
)


def _bit(x, i):
    return (x >> i) & 1 != 0


def _raw_data_modules(ver):
    result = (16 * ver + 128) * ver + 64
    if ver >= 2:
        numalign = ver // 7 + 2
        result -= (25 * numalign - 10) * numalign - 55
        if ver >= 7:
            result -= 36
    return result


def _data_codewords(ver, ecl):
    e = ECL_INDEX[ecl]
    return _raw_data_modules(ver) // 8 - ECC_CODEWORDS_PER_BLOCK[e][ver] * NUM_ERROR_CORRECTION_BLOCKS[e][ver]


def _rs_multiply(x, y):
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def _rs_divisor(degree):
    result = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            result[j] = _rs_multiply(result[j], root)
            if j + 1 < degree:
                result[j] ^= result[j + 1]
        root = _rs_multiply(root, 0x02)
    return result


def _rs_remainder(data, divisor):
    result = [0] * len(divisor)
    for b in data:
        factor = b ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            result[i] ^= _rs_multiply(coef, factor)
    return result


class _Symbol:
    def __init__(self, ver, ecl):
        self.ver, self.ecl, self.size = ver, ecl, ver * 4 + 17
        self.modules = [[False] * self.size for _ in range(self.size)]
        self.isfunc = [[False] * self.size for _ in range(self.size)]

    def set_function(self, x, y, dark):
        self.modules[y][x] = dark
        self.isfunc[y][x] = True

    def alignment_positions(self):
        if self.ver == 1:
            return []
        numalign = self.ver // 7 + 2
        step = (self.ver * 8 + numalign * 3 + 5) // (numalign * 4 - 4) * 2
        result = [self.size - 7 - i * step for i in range(numalign - 1)] + [6]
        return list(reversed(result))

    def draw_function_patterns(self):
        for i in range(self.size):
            self.set_function(6, i, i % 2 == 0)
            self.set_function(i, 6, i % 2 == 0)
        for (cx, cy) in ((3, 3), (self.size - 4, 3), (3, self.size - 4)):
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    x, y = cx + dx, cy + dy
                    if 0 <= x < self.size and 0 <= y < self.size:
                        self.set_function(x, y, max(abs(dx), abs(dy)) not in (2, 4))
        pos = self.alignment_positions()
        n = len(pos)
        for i in range(n):
            for j in range(n):
                if (i, j) in ((0, 0), (0, n - 1), (n - 1, 0)):
                    continue
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        self.set_function(pos[i] + dx, pos[j] + dy, max(abs(dx), abs(dy)) != 1)
        self.draw_format_bits(0)
        self.draw_version()

    def draw_format_bits(self, mask):
        data = ECL_FORMAT_BITS[self.ecl] << 3 | mask
        rem = data
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        bits = (data << 10 | rem) ^ 0x5412
        for i in range(0, 6):
            self.set_function(8, i, _bit(bits, i))
        self.set_function(8, 7, _bit(bits, 6))
        self.set_function(8, 8, _bit(bits, 7))
        self.set_function(7, 8, _bit(bits, 8))
        for i in range(9, 15):
            self.set_function(14 - i, 8, _bit(bits, i))
        for i in range(0, 8):
            self.set_function(self.size - 1 - i, 8, _bit(bits, i))
        for i in range(8, 15):
            self.set_function(8, self.size - 15 + i, _bit(bits, i))
        self.set_function(8, self.size - 8, True)

    def draw_version(self):
        if self.ver < 7:
            return
        rem = self.ver
        for _ in range(12):
            rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
        bits = self.ver << 12 | rem
        for i in range(18):
            bit = _bit(bits, i)
            a, b = self.size - 11 + i % 3, i // 3
            self.set_function(a, b, bit)
            self.set_function(b, a, bit)

    def add_ecc_and_interleave(self, data):
        e = ECL_INDEX[self.ecl]
        numblocks = NUM_ERROR_CORRECTION_BLOCKS[e][self.ver]
        blockecclen = ECC_CODEWORDS_PER_BLOCK[e][self.ver]
        rawcodewords = _raw_data_modules(self.ver) // 8
        numshortblocks = numblocks - rawcodewords % numblocks
        shortblocklen = rawcodewords // numblocks
        divisor = _rs_divisor(blockecclen)
        blocks, k = [], 0
        for i in range(numblocks):
            dat = list(data[k:k + shortblocklen - blockecclen + (0 if i < numshortblocks else 1)])
            k += len(dat)
            ecc = _rs_remainder(dat, divisor)
            if i < numshortblocks:
                dat.append(0)
            blocks.append(dat + ecc)
        result = []
        for i in range(len(blocks[0])):
            for j, blk in enumerate(blocks):
                if i != shortblocklen - blockecclen or j >= numshortblocks:
                    result.append(blk[i])
        return result

    def draw_codewords(self, data):
        i = 0
        right = self.size - 1
        while right >= 1:
            if right == 6:
                right = 5
            for vert in range(self.size):
                for j in range(2):
                    x = right - j
                    upward = (right + 1) & 2 == 0
                    y = (self.size - 1 - vert) if upward else vert
                    if not self.isfunc[y][x] and i < len(data) * 8:
                        self.modules[y][x] = _bit(data[i >> 3], 7 - (i & 7))
                        i += 1
            right -= 2

    def apply_mask(self, mask):
        f = MASKS[mask]
        for y in range(self.size):
            for x in range(self.size):
                self.modules[y][x] ^= (f(x, y) == 0) and not self.isfunc[y][x]

    # Penalty rules from the QR standard, used to choose the mask
    def _add_history(self, run, history):
        if history[0] == 0:
            run += self.size
        history.appendleft(run)

    def _count_patterns(self, history):
        n = history[1]
        core = n > 0 and history[2] == history[4] == history[5] == n and history[3] == n * 3
        return (1 if core and history[0] >= n * 4 and history[6] >= n else 0) + \
               (1 if core and history[6] >= n * 4 and history[0] >= n else 0)

    def _terminate_and_count(self, color, run, history):
        if color:
            self._add_history(run, history)
            run = 0
        run += self.size
        self._add_history(run, history)
        return self._count_patterns(history)

    def penalty(self):
        result, size, m = 0, self.size, self.modules
        for lines in (m, [list(col) for col in zip(*m)]):
            for line in lines:
                color, run, history = False, 0, collections.deque([0] * 7, 7)
                for cell in line:
                    if cell == color:
                        run += 1
                        if run == 5:
                            result += 3
                        elif run > 5:
                            result += 1
                    else:
                        self._add_history(run, history)
                        if not color:
                            result += self._count_patterns(history) * 40
                        color, run = cell, 1
                result += self._terminate_and_count(color, run, history) * 40
        for y in range(size - 1):
            for x in range(size - 1):
                if m[y][x] == m[y][x + 1] == m[y + 1][x] == m[y + 1][x + 1]:
                    result += 3
        dark = sum(cell for row in m for cell in row)
        total = size * size
        k = (abs(dark * 20 - total * 10) + total - 1) // total - 1
        return result + k * 10


def encode(data, ecl='M', boost_ecl=True):
    """The modules of a QR code for the bytes `data`, as rows of booleans (True is dark)."""
    if isinstance(data, str):
        data = data.encode('utf-8')
    for ver in range(1, 41):
        used = 4 + (8 if ver <= 9 else 16) + len(data) * 8
        if used <= _data_codewords(ver, ecl) * 8:
            break
    else:
        raise ValueError('data too long for a QR code')
    if boost_ecl:
        for better in ('M', 'Q', 'H'):
            if ECL_INDEX[better] > ECL_INDEX[ecl] and used <= _data_codewords(ver, better) * 8:
                ecl = better

    bits = [0, 1, 0, 0]
    count_bits = 8 if ver <= 9 else 16
    bits += [(len(data) >> i) & 1 for i in reversed(range(count_bits))]
    for byte in data:
        bits += [(byte >> i) & 1 for i in reversed(range(8))]
    capacity = _data_codewords(ver, ecl) * 8
    bits += [0] * min(4, capacity - len(bits))
    bits += [0] * (-len(bits) % 8)
    codewords = [int(''.join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0xEC
    while len(codewords) * 8 < capacity:
        codewords.append(pad)
        pad ^= 0xEC ^ 0x11

    sym = _Symbol(ver, ecl)
    sym.draw_function_patterns()
    sym.draw_codewords(sym.add_ecc_and_interleave(codewords))
    best, best_score = 0, None
    for mask in range(8):
        sym.apply_mask(mask)
        sym.draw_format_bits(mask)
        score = sym.penalty()
        if best_score is None or score < best_score:
            best, best_score = mask, score
        sym.apply_mask(mask)
    sym.apply_mask(best)
    sym.draw_format_bits(best)
    return sym.modules


def to_svg(modules, border=4, title=''):
    """An SVG drawing of the modules, one unit per module, with a light border (quiet zone)."""
    size = len(modules)
    parts = [f'M{x + border},{y + border}h1v1h-1z'
             for y in range(size) for x in range(size) if modules[y][x]]
    dim = size + border * 2
    title_el = f'<title>{title}</title>' if title else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {dim} {dim}" '
            f'shape-rendering="crispEdges">{title_el}<rect width="100%" height="100%" fill="#fff"/>'
            f'<path d="{"".join(parts)}" fill="#000"/></svg>\n')


def to_png(modules, scale=10, border=4):
    """A PNG (8-bit grey) of the modules, `scale` pixels per module."""
    size = len(modules)
    dim = (size + border * 2) * scale
    rows = []
    for y in range(dim):
        my = y // scale - border
        row = bytearray([0])
        for x in range(dim):
            mx = x // scale - border
            dark = 0 <= mx < size and 0 <= my < size and modules[my][mx]
            row.append(0 if dark else 255)
        rows.append(bytes(row))

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', dim, dim, 8, 0, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b''.join(rows), 9)) + chunk(b'IEND', b''))
