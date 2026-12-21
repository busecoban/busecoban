"""Shared pixel-art helpers: two bitmap fonts and a grid that serialises to SVG."""

BIG = {
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "111 010 010 010 010 010 111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "U": "10001 10001 10001 10001 10001 10001 01110", "S": "01111 10000 10000 01110 00001 00001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", ",": "00 00 00 00 00 01 10",
    "'": "1 1 0 0 0 0 0", " ": "00 00 00 00 00 00 00",
    "0": "01110 10001 10001 10001 10001 10001 01110", "1": "010 110 010 010 010 010 111",
    "2": "01110 10001 00001 00110 01000 10000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "10010 10010 10010 11111 00010 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "01110 10000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 00100 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00001 01110",
}
SMALL = {
    "A": "010 101 111 101 101", "B": "110 101 110 101 110", "C": "011 100 100 100 011", "D": "110 101 101 101 110",
    "E": "111 100 110 100 111", "F": "111 100 110 100 100", "G": "011 100 101 101 011", "H": "101 101 111 101 101",
    "I": "111 010 010 010 111", "J": "001 001 001 101 010", "K": "101 101 110 101 101", "L": "100 100 100 100 111",
    "M": "10001 11011 10101 10001 10001", "N": "1001 1101 1011 1001 1001", "O": "010 101 101 101 010",
    "P": "110 101 110 100 100", "Q": "0110 1001 1001 1011 0111", "R": "110 101 110 101 101", "S": "011 100 010 001 110",
    "T": "111 010 010 010 010", "U": "101 101 101 101 111", "V": "101 101 101 101 010", "W": "10001 10001 10101 10101 01010",
    "X": "101 101 010 101 101", "Y": "101 101 010 010 010", "Z": "111 001 010 100 111",
    "0": "111 101 101 101 111", "1": "010 110 010 010 111", "2": "110 001 010 100 111", "3": "110 001 010 001 110",
    "4": "101 101 111 001 001", "5": "111 100 110 001 110", "6": "011 100 111 101 111", "7": "111 001 010 010 010",
    "8": "111 101 111 101 111", "9": "111 101 111 001 110", "-": "000 000 111 000 000", ",": "00 00 00 01 10",
    " ": "00 00 00 00 00",
}


def text_width(s, font, scale=1):
    return (sum(len(font[ch].split()[0]) + 1 for ch in s) - 1) * scale


class Layer:
    """A sparse pixel grid that serialises to one <path> per colour."""

    def __init__(self):
        self.px = {}

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px[i, j] = c

    def art(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.px[x + i, y + j] = colors[ch]

    def text(self, x, y, s, c, font, scale=1):
        for ch in s:
            rows = font[ch].split()
            for j, row in enumerate(rows):
                for i, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + i * scale, y + j * scale, scale, scale, c)
            x += (len(rows[0]) + 1) * scale

    def centered(self, cx, y, s, c, font, scale=1):
        self.text(cx - text_width(s, font, scale) // 2, y, s, c, font, scale)

    def svg(self):
        runs = {}
        for (x, y), c in sorted(self.px.items(), key=lambda p: (p[0][1], p[0][0])):
            row = runs.setdefault(c, [])
            if row and row[-1][1] == y and row[-1][0] + row[-1][2] == x:
                row[-1][2] += 1
            else:
                row.append([x, y, 1])
        return "".join(
            f'<path fill="{c}" d="{"".join(f"M{x} {y}h{n}v1h-{n}z" for x, y, n in r)}"/>' for c, r in runs.items())


def group(cls, *layers):
    return f'<g class="{cls}">{"".join(l if isinstance(l, str) else l.svg() for l in layers)}</g>'
