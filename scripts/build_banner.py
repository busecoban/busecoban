"""Draws the profile banner as two animated pixel-art SVGs (day and night).

Usage: python3 scripts/build_banner.py
Writes assets/banner-day.svg and assets/banner-night.svg. No dependencies.
"""
from pathlib import Path

from pixels import Layer, group

W, H = 212, 88
HORIZON = 50
DECK = 66  # y of the boat's deck
CROSSING = 48  # seconds the boat needs from edge to edge

THEMES = {
    "day": dict(
        sky=["#86d0f0", "#9fdcf4", "#bbe7f6", "#d8f2f6"], orb="#ffd54a", orb2="#ffeb9a", cloud="#ffffff",
        far="#9dbdd8", far2="#86a9c9", snow="#f7fbff", hill="#7fb069", hill2="#6a9c58",
        sea="#5cc6d6", waves=["#3fb2cc", "#2b9bc0", "#1f83ae", "#186c98"], foam="#d9f6f7", glitter="#fff6c9",
        house="#ffffff", shade="#d5e3ec", door="#2f7fc4", stone="#e6cf9f", stone2="#c7ab78", window="#2f7fc4",
        leaf="#4f9f45", leaf2="#3d8437", trunk="#7a4e2d", ink="#1f2a44",
        hull="#9a5a33", hull2="#7d4526", trim="#fff3dc", sail="#fffdf5", sail2="#e6e4d8", fur="#f2a65a", skin="#f0bd94", stripe="#2f5f9e", trousers="#e9dcc0", gull="#ffffff"),
    "night": dict(
        sky=["#0d1117", "#111831", "#18204a", "#252a5e"], orb="#f4f1de", orb2="#cfcbb4", cloud="#2f3670",
        far="#2f3670", far2="#282e62", snow="#6f79b8", hill="#1f3f4a", hill2="#19343f",
        sea="#1f4478", waves=["#1a3a69", "#15305a", "#11274b", "#0d1e3c"], foam="#5f8ccb", glitter="#f4f1de",
        house="#a9b3d6", shade="#7f89b3", door="#33417c", stone="#8a7f94", stone2="#6b6179", window="#ffd66b",
        leaf="#2f6b4a", leaf2="#23523a", trunk="#4a3548", ink="#0a0d18",
        hull="#7a4a3a", hull2="#5c352c", trim="#e8dcc8", sail="#dfe3f7", sail2="#b3badd", fur="#d9924f", skin="#d9a583", stripe="#3b5fa8", trousers="#9a93b8", gull="#a9b4e8"),
}
RED, ORANGE, PINK, PINK2 = "#e4572e", "#f28c28", "#ff5fa2", "#d93f86"


def ridge(points, x):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            return round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return HORIZON


def draw_sky(t, night):
    g = Layer()
    for y in range(HORIZON):
        band = min(3, y * 4 // HORIZON)
        g.rect(0, y, W, 1, t["sky"][band])
        if min(3, (y + 1) * 4 // HORIZON) != band:  # dither where two bands meet
            for x in range(0, W, 2):
                g.px[x, y] = t["sky"][band + 1]
    twinkle = Layer()
    if night:
        for i, (x, y) in enumerate([(5, 5), (28, 3), (70, 4), (104, 29), (118, 5), (129, 24), (140, 3), (156, 6), (162, 20),
                                    (171, 12), (150, 29), (200, 5), (206, 18), (199, 28), (98, 3), (164, 3),
                                    (14, 18), (24, 11), (38, 21), (47, 9), (58, 16), (66, 25), (79, 13), (88, 22), (110, 17), (52, 28), (8, 27)]):
            (g if i % 2 else twinkle).px[x, y] = "#f4f1de"
    orb = Layer()
    orb.art(182, 8, ["...######...", ".##########.", ".##########.", *["############"] * 6, ".##########.", ".##########.",
                     "...######..."], {"#": t["orb"]})
    marks = [(185, 11, 2, 2), (190, 14, 2, 2), (186, 16, 1, 1)] if night else [(185, 10, 4, 2), (184, 12, 2, 3)]
    for x, y, w, h in marks:
        orb.rect(x, y, w, h, t["orb2"])
    clouds = Layer()
    for x, y in [(152, 23), (200, 25), (108, 27), (-30, 24), (14, 12), (62, 20), (98, 7), (-24, 6)]:
        clouds.art(x, y, ["....####.....", "..########...", ".###########.", "#############"], {"#": t["cloud"]})
    return g.svg() + group("blink", twinkle) + orb.svg() + group("clouds", clouds)


def draw_coast(t):
    """Snowy mountains, a village of white houses, a windmill and a castle by the water."""
    g = Layer()
    peaks = [(0, 40), (22, 35), (44, 42), (74, 35), (96, 41), (122, 34), (148, 43), (176, 36), (196, 41), (212, 37)]
    for x in range(W):
        top = ridge(peaks, x)
        g.rect(x, top, 1, HORIZON - top, t["far"])
        g.rect(x, min(HORIZON - 1, top + 5 + x % 2), 1, max(1, HORIZON - top - 5 - x % 2), t["far2"])
        if top < 38:
            g.rect(x, top, 1, 1 + x % 2, t["snow"])
    hills = [[(0, 38), (20, 37), (52, 42), (74, 43), (98, HORIZON)], [(134, HORIZON), (150, 46), (190, 45), (212, 47)]]
    for points in hills:
        for x in range(points[0][0], min(W, points[-1][0])):
            top = ridge(points, x)
            g.rect(x, top, 1, HORIZON - top, t["hill"])
            g.rect(x, HORIZON - 1, 1, 1, t["hill2"])

    def house(x, y, w, h, door=True):
        g.rect(x, y, w, h, t["house"])
        g.rect(x + w - 1, y, 1, h, t["shade"])
        g.rect(x + 1, y + 2, 2, 2, t["window"])
        if door:
            g.rect(x + w - 4, y + h - 3, 2, 3, t["door"])

    def tree(x, y):
        g.rect(x + 3, y + 5, 1, 3, t["trunk"])
        g.art(x, y, [".#####.", "##o####", "####o##", "#o####%", ".%##o%.", "..%%%.."],
              {"#": t["leaf"], "%": t["leaf2"], "o": ORANGE})

    def bougainvillea(x, y):
        g.art(x, y, [".pp.", "pPpp", "ppPp", ".pp."], {"p": PINK, "P": PINK2})

    house(17, 34, 8, 6, door=False)
    house(33, 37, 9, 6)
    house(2, 36, 9, 6)
    house(9, 42, 11, 8)
    house(27, 43, 10, 7)
    house(45, 42, 11, 8)
    house(65, 44, 9, 6)
    tree(20, 42)
    tree(38, 42)
    tree(76, 42)
    tree(-2, 42)
    for x, y in [(56, 45), (8, 40), (42, 39), (61, 46)]:
        bougainvillea(x, y)
    # windmill on the headland; its blades are animated separately
    g.art(143, 37, ["..rrr..", ".rrrrr.", ".wwwws.", ".wwwws.", ".wwwws.", ".wwwws.", "wwwwwws", "wwdwwws", "wwdwwws"],
          {"r": RED, "w": t["house"], "s": t["shade"], "d": t["door"]})
    # castle
    for x, y, w in [(160, 41, 46), (163, 35, 10), (180, 32, 9), (196, 36, 9)]:
        g.rect(x, y, w, HORIZON - y, t["stone"])
        g.rect(x + w - 2, y, 2, HORIZON - y, t["stone2"])
        for i in range(x, x + w, 3):
            g.rect(i, y - 1, 2, 1, t["stone"])
    for x, y in [(167, 38), (184, 35), (184, 40), (200, 39)]:
        g.rect(x, y, 1, 2, t["window"])
    for i in range(162, 204, 5):
        g.rect(i, 44 + i % 3, 2, 1, t["stone2"])
    g.rect(184, 26, 1, 6, t["ink"])
    blades = []
    for shape in (["#...#", ".#.#.", "..#..", ".#.#.", "#...#"], ["..#..", "..#..", "#####", "..#..", "..#.."]):
        b = Layer()
        b.art(144, 37, shape, {"#": t["ink"]})
        blades.append(b)
    flag = Layer()
    flag.rect(185, 26, 5, 3, RED)
    return g.svg() + group("flap-a slow", blades[0]) + group("flap-b slow", blades[1]) + group("wave-flag", flag)


def draw_sea(t):
    """Returns the water behind the boat and the water in front of it."""
    base = Layer()
    base.rect(0, HORIZON, W, H - HORIZON, t["sea"])
    for x in range(0, W, 9):
        base.rect(x + x % 4, HORIZON, 5, 1, t["foam"])
    glitter = [Layer(), Layer()]
    for i, (dx, y) in enumerate([(3, 52), (7, 53), (1, 55), (9, 56), (5, 58), (0, 59), (8, 61), (3, 62)]):
        glitter[i % 2].rect(181 + dx, y, 4, 1, t["glitter"])
    layers = []
    crest = "0012333221000000"  # pixels the crest rises, one 16px tile
    for i, (y, color) in enumerate(zip((57, 65, 73, 80), t["waves"])):
        g = Layer()
        for x in range(-16, W + 16):
            k = (x + i * 5) % 16
            top = y - int(crest[k])
            g.rect(x, top, 1, H - top, color)
            if crest[k] == "3" or (crest[k] in "12" and k < 5):
                g.px[x, top] = t["foam"]
        layers.append(group(f"sea w{i}", g))
    sparkle = group("blink", glitter[0]) + group("blink late", glitter[1])
    return base.svg() + layers[0] + layers[1] + sparkle, layers[2] + layers[3]


def draw_boat(t):
    """A small wooden sailing boat with a captain at the wheel and a cat on the bow."""
    ink = t["ink"]
    g = Layer()
    # mast, rigging and sails
    g.rect(31, DECK - 33, 1, 33, t["hull2"])
    for i in range(24):
        w = 2 + i * 15 // 24
        g.rect(33, DECK - 31 + i, w, 1, t["sail"])
        g.px[33 + w - 1, DECK - 31 + i] = t["sail2"]
    for i in range(18):
        w = 1 + i * 8 // 18
        g.rect(30 - w, DECK - 28 + i, w, 1, t["sail2"])
    g.rect(22, DECK - 9, 9, 1, t["hull2"])
    g.rect(33, DECK - 7, 18, 1, t["hull2"])
    # hull
    for i in range(10):
        left, right = i // 2, 60 - i * 3 // 2
        g.rect(left, DECK + i, right - left, 1, t["trim"] if i == 1 else t["hull2"] if i > 6 else t["hull"])
    g.rect(58, DECK - 1, 7, 1, t["hull2"])
    for x in (12, 22, 32, 42):
        g.rect(x, DECK + 4, 2, 2, t["window"])
    # the captain, one hand on the wheel
    g.art(8, DECK - 17, [
        "...wwwww...", "..wwwwwww..", "..nnnnnnnn.", "..hhsssss..", "..hhsssss..", "..hhsssss..", "...hssss...", "..rrrrrr...",
        ".bbbbbbbb..", ".wwwwwwww..", ".bbbbbbssss", ".wwwwwwww..", ".bbbbbbbb..", "..pppppp...", "..pp..pp...", "..pp..pp...",
        "..kk..kkk.."],
          {"w": t["house"], "n": t["ink"], "h": "#5b3a29", "s": t["skin"], "r": RED, "b": t["stripe"], "p": t["trousers"], "k": t["ink"]})
    eyes, scarf = Layer(), Layer()
    eyes.rect(14, DECK - 13, 1, 2, ink)
    scarf.art(6, DECK - 10, ["rrrr", "rr.."], {"r": RED})
    # wheel
    g.art(18, DECK - 7, ["..#..", "#.#.#", ".###.", "#.#.#", "..#..", "..#..", "..#.."], {"#": t["hull2"]})
    # cat
    g.art(49, DECK - 9, ["......#...#", "......#####", "......#o#o#", "......#####", ".....#####.", "....#####..", "...######..",
                         "...######..", "...######.."], {"#": t["fur"], "o": ink})
    pennant, tails = Layer(), []
    pennant.rect(32, DECK - 33, 4, 2, RED)
    for shape in (["#..", "#..", ".#.", "..#"], [".#.", "#..", "#..", ".##"]):
        tail = Layer()
        tail.art(49, DECK - 5, shape, {"#": t["fur"]})
        tails.append(tail)
    wake = Layer()
    for x, y, w in [(-9, DECK + 6, 6), (-3, DECK + 5, 5), (-17, DECK + 7, 5), (51, DECK + 5, 4), (54, DECK + 4, 3)]:
        wake.rect(x, y, w, 1, t["foam"])
    return group("sail", group("bob", g, group("eyes", eyes), group("wave-flag", pennant, scarf), group("flap-a", tails[0]),
                               group("flap-b", tails[1])), group("blink", wake))


def draw_wildlife(t):
    frames = []
    for shape in (["#...#", ".#.#.", "..#.."], [".....", "##.##", "..#.."]):
        gull = Layer()
        for x, y in [(0, 0), (9, 5), (-8, 7)]:
            gull.art(x, y, shape, {"#": t["gull"]})
        frames.append(gull)
    return group("gulls", group("flap-a", frames[0]), group("flap-b", frames[1]))


def draw_dolphin(t):
    g = Layer()
    g.art(0, 0, ["......#.......", "....######....", "..##########..", ".####wwww##o##", "###ww....wwwww", "##............", "#.#..........."],
          {"#": "#5f7fa8", "w": "#dbe7f0", "o": t["ink"]})
    return group("dolphin", g)


CSS = (
    ".blink{animation:blink 1.6s steps(1) infinite}.late{animation-delay:-.8s}@keyframes blink{50%{opacity:0}}"
    ".flap-a{animation:blink .9s steps(1) infinite}.flap-b{opacity:0;animation:show .9s steps(1) infinite}@keyframes show{0%{opacity:0}50%{opacity:1}}.slow{animation-duration:1.4s}"
    ".wave-flag{animation:flag 1s steps(1) infinite}@keyframes flag{50%{transform:translate(0,1px)}}"
    ".clouds{animation:clouds 70s steps(120) infinite alternate}@keyframes clouds{to{transform:translate(40px,0)}}"
    ".sea{animation:sea 5s steps(16) infinite}@keyframes sea{to{transform:translate(-16px,0)}}"
    ".w0{animation-duration:9s}.w1{animation-duration:7s}.w3{animation-duration:3.6s}"
    f".sail{{transform:translate(70px,0);animation:sail {CROSSING}s steps(300) -{CROSSING * .36:.1f}s infinite}}"
    "@keyframes sail{from{transform:translate(-70px,0)}to{transform:translate(230px,0)}}"
    ".bob{animation:bob 2.8s steps(1) infinite}"
    "@keyframes bob{0%{transform:none}25%{transform:translate(0,1px)}50%{transform:translate(0,2px)}75%{transform:translate(0,1px)}}"
    ".eyes{animation:eyes 4s steps(1) infinite}@keyframes eyes{94%{opacity:0}}"
    ".gulls{transform:translate(150px,12px);animation:gulls 24s steps(50) infinite alternate}"
    "@keyframes gulls{from{transform:translate(168px,8px)}to{transform:translate(132px,15px)}}"
    ".dolphin{opacity:0;animation:dolphin 12s infinite}"
)


def dolphin_keyframes():
    """One leap, sampled so that it moves in whole pixels."""
    frames = ["0%{opacity:0;transform:translate(150px,80px);animation-timing-function:steps(1)}"]
    n = 14
    for i in range(n + 1):
        x, y = 150 + i * 2, 76 - round(17 * (1 - (2 * i / n - 1) ** 2))
        angle = round(-32 + 64 * i / n)
        frames.append(f"{30 + i:.0f}%{{opacity:1;transform:translate({x}px,{y}px) rotate({angle}deg);animation-timing-function:steps(1)}}")
    frames.append("45%,100%{opacity:0;transform:translate(180px,80px)}")
    return f"@keyframes dolphin{{{''.join(frames)}}}"


def build(name):
    t = THEMES[name]
    behind, front = draw_sea(t)
    css = CSS + dolphin_keyframes() + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 4}" height="{H * 4}" '
        f'shape-rendering="crispEdges" role="img"><title>A captain and a cat sailing along the coast</title>'
        f"<style>{css}</style>{draw_sky(t, name == 'night')}{draw_coast(t)}{draw_wildlife(t)}"
        f"{behind}{draw_dolphin(t)}{draw_boat(t)}{front}</svg>\n")
    out = Path(__file__).resolve().parent.parent / "assets" / f"banner-{name}.svg"
    out.parent.mkdir(exist_ok=True)
    out.write_text(svg)
    print(out.name, f"{len(svg) / 1024:.0f} KB")


if __name__ == "__main__":
    for theme in THEMES:
        build(theme)
