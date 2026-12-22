"""Draws every picture of the profile README. Run: pip install uharfbuzz && python3 studio/build.py

Text is converted to outlines, so the pictures need no font on the reader's side.
All motion is CSS and stops under prefers-reduced-motion.
"""
import math, pathlib
import uharfbuzz as hb

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
FONTS = {w: hb.Font(hb.Face((HERE / f"familjen-{w}.ttf").read_bytes())) for w in (500, 700)}
INK, WHITE, RED, GREEN, SUIT = "#0f1b2a", "#f6f9fc", "#d8432f", "#2f9e6a", "#22354d"


def t(x, y, s, size=20, fill=INK, w=500, anchor="start"):
    font = FONTS[w]
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(font, buf)
    k = size / font.face.upem
    width = sum(p.x_advance for p in buf.glyph_positions) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    d, cx = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = hb.DrawFuncs()
        P = lambda a, b: f"{x + (cx + pos.x_offset + a) * k:.1f} {y - (pos.y_offset + b) * k:.1f}"
        pen.set_move_to_func(lambda a, b, _: d.append("M" + P(a, b)))
        pen.set_line_to_func(lambda a, b, _: d.append("L" + P(a, b)))
        pen.set_quadratic_to_func(lambda a, b, c, e, _: d.append("Q" + P(a, b) + " " + P(c, e)))
        pen.set_cubic_to_func(lambda a, b, c, e, f, g, _: d.append("C" + P(a, b) + " " + P(c, e) + " " + P(f, g)))
        pen.set_close_path_func(lambda _: d.append("Z"))
        font.draw_glyph(info.codepoint, pen, None)
        cx += pos.x_advance
    return f'<path fill="{fill}" d="{"".join(d)}"/>'


def r(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'


def c(x, y, rad, fill, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" {extra}/>'


def p(d, fill="none", stroke="none", sw=0, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def g(inner, tr="", cls="", style=""):
    return f'<g{f" transform={chr(34)}{tr}{chr(34)}" if tr else ""}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{f" style={chr(34)}{style}{chr(34)}" if style else ""}>{inner}</g>'


BASE_CSS = """
.blink{animation:blink 5s infinite;transform-box:fill-box;transform-origin:center}
.type{animation:type .5s infinite alternate ease-in-out}
.bob{animation:bob 3s infinite alternate ease-in-out}
.led{animation:led 1.6s infinite steps(2,jump-none)}
.ring{animation:ring 2.4s infinite ease-out;transform-box:fill-box;transform-origin:center}
@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
@keyframes type{to{transform:translateY(-4px)}}
@keyframes bob{to{transform:translateY(-5px)}}
@keyframes led{from{opacity:1}to{opacity:.25}}
@keyframes ring{from{transform:scale(.6);opacity:.9}to{transform:scale(1.5);opacity:0}}
"""
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.ticket{display:none}}"


def svg(name, w, h, body, title, desc, css=""):
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="a b">'
        f'<title id="a">{title}</title><desc id="b">{desc}</desc><style>{BASE_CSS}{css}{STILL}</style>{body}</svg>\n')


COLS = ["#2f8fd0", "#e2982b", "#d8573f", "#7a6bd0", "#2f9e8a"]


def robot(x, y, col, delay=0.0, typing=False, arm="", s=.72, legs=False):
    """An agent in a suit; (x, y) is the middle of its waist. arm: point, lens, reach or carry."""
    b = p("M-25 0V-22C-25 -34 -17 -38 -8 -39H8C17 -38 25 -34 25 -22V0Z", SUIT) + p("M-9 -39L0 -14L9 -39Z", WHITE)
    b += p("M-3 -36H3L4 -17L0 -11L-4 -17Z", col) + r(-5, -45, 10, 8, "#8296ab")
    head = r(-25, -82, 50, 39, "#e9eff5", 13) + r(-19, -73, 38, 21, INK, 9) + r(-29, -69, 5, 14, col, 2) + r(24, -69, 5, 14, col, 2)
    head += g(g(c(-8, -62.5, 3.8, "#9be7ff") + c(8, -62.5, 3.8, "#9be7ff"), cls="blink", style=f"animation-delay:-{delay}s"), cls="eyes", style=f"animation-delay:-{delay*1.7:.1f}s")
    out = ""
    if legs:
        for k in (-1, 1):
            out += g(p(f"M{k*9} -2V28", stroke="#17263a", sw=13) + p(f"M{k*9} 32H{k*9+6}", stroke=INK, sw=9), cls="leg" + ("" if k < 0 else " alt"), style=f"transform-origin:{k*9}px -2px")
    out += b + g(head, cls="nod", style=f"animation-delay:-{delay}s")
    d = f"animation-delay:-{delay}s"
    if typing:
        for k, dl in ((-1, 0), (1, .2)):
            out += g(p(f"M{k*22} -24C{k*35} -18 {k*31} -4 {k*17} -3", stroke=SUIT, sw=10), cls="type", style=f"animation-delay:-{delay+dl:.2f}s")
    if arm == "carry":
        out += r(-20, -26, 40, 26, "#f3d18a", 3) + r(-20, -30, 17, 7, "#f3d18a", 2) + r(-13, -19, 26, 4, "#b98d3c", 2) + p("M-25 -22L-18 -8M25 -22L18 -8", stroke="#34506f", sw=9)
    elif arm:
        tool = {"point": "", "reach": c(-50, -46, 6, "#8296ab"),
                "lens": p("M-46 -40L-52 -54", stroke=INK, sw=6) + c(-57, -66, 13, "#ffffff88", f'stroke="{INK}" stroke-width="5"')}[arm]
        out += g(p("M-22 -26C-36 -24 -42 -32 -48 -42", stroke=SUIT, sw=10) + tool, cls="work", style=d + ";transform-origin:-22px -26px")
    return g(out, f"translate({x} {y}) scale({s})")


def walker(x, floor, dist, dur, col, delay, arm="carry", s=.68):
    return g(robot(x, floor - 24 * s * 1.45, col, delay, arm=arm, s=s, legs=True), cls="walk", style=f"--d:{dist}px;animation-duration:{dur}s;animation-delay:-{delay}s")


# ---------- hero ----------
# Floors are (top, bottom); tickets travel in the ducts between them.
L, R = 520, 1096
DUCT = [52, 184, 312, 440, 572, 704]
ROOM = [(64, 172), (196, 300), (324, 428), (452, 560), (584, 692), (716, 832)]
SEATS = [548 + 68 * i for i in range(8)]
CHUTE = [x + 33 for x in SEATS]
SCREEN = (392, 556)
T = 34.0


def journey(i, row, seat, bounced, n):
    """One ticket: out of Walid's screen, through the building, and back to him."""
    x = CHUTE[seat]
    pm, disp, test, rev = 733, 1010, 606, 880
    if row == 0:
        go = [(disp, DUCT[1]), (x, DUCT[1]), (x, 268)]
        out = [(x, DUCT[2]), (510, DUCT[2]), (510, DUCT[3])]
    else:
        go = [(disp, DUCT[1]), (1084, DUCT[1]), (1084, DUCT[2]), (x, DUCT[2]), (x, 396)]
        out = [(x, DUCT[3])]
    out += [(test, DUCT[3]), (test, 500)]
    legs = [[SCREEN, (500, DUCT[0]), (pm, DUCT[0]), (pm, 98)], [(pm, DUCT[0]), (disp, DUCT[0]), (disp, 98)], go, out]
    if bounced:
        legs += [out[-2::-1] + [go[-1]], out]
    legs += [[(test, DUCT[4]), (rev, DUCT[4]), (rev, 520)], [(rev, DUCT[4]), (500, DUCT[4]), SCREEN]]
    speed, now, at = 400, .4, SCREEN
    pts, marks = [(0, at), (now, at)], []
    for k, leg in enumerate(legs):
        for q in leg:
            now += math.dist(at, q) / speed
            pts.append((now, q)); at = q
        marks.append(now)
        now += (2.2 if k in (2, 4 if bounced else 2) else 1) if k < len(legs) - 1 else .3
        pts.append((now, at))
    assert now + .4 < T, (i, now)
    pc = lambda v: f"{100 * v / T:.2f}%"
    css = f"@keyframes m{i}{{" + "".join(f"{pc(v)}{{transform:translate({a:.0f}px,{b:.0f}px)}}" for v, (a, b) in pts) + f"100%{{transform:translate({at[0]}px,{at[1]}px)}}}}"
    css += f"@keyframes o{i}{{0%{{opacity:0}}{pc(.4)},{pc(now-.2)}{{opacity:1}}{pc(now)},100%{{opacity:0}}}}"
    if bounced:
        css += f"@keyframes b{i}{{0%,{pc(marks[3]+.6)}{{opacity:0}}{pc(marks[3]+.7)},{pc(marks[4]+1.6)}{{opacity:1}}{pc(marks[4]+1.7)},100%{{opacity:0}}}}"
    ok = marks[-2] + .6
    css += f"@keyframes s{i}{{0%,{pc(ok)}{{opacity:0}}{pc(ok+.1)},100%{{opacity:1}}}}"
    A = lambda k: f"animation:{k}{i} {T}s {-i * T / n:.2f}s infinite linear"
    box = lambda col: r(-14, -9, 28, 18, col, 3, f'stroke="{INK}" stroke-width="1.6"')
    k = box("#fff") + r(-14, -9, 7, 18, COLS[seat % 5], 2) + p("M-3 -3H9M-3 3H5", stroke="#8a9bad", sw=2.4)
    if bounced:
        k += g(box(RED) + p("M-4 -4L4 4M4 -4L-4 4", stroke=WHITE, sw=3), style=A("b") + ";opacity:0")
    k += g(box(GREEN) + p("M-5 0L-1 4L6 -4", stroke=WHITE, sw=3), style=A("s") + ";opacity:0")
    return g(g(k, style=A("o")), cls="ticket", style=A("m")), css


def walid():
    """Walid at his desk, in a suit, seen from the side."""
    skin, shade, hair, suit, lit = "#d6a07a", "#b9805b", "#1a1614", "#131f30", "#2a405c"
    # chair and legs
    o = p("M62 560C52 620 56 690 72 734H168", stroke="#0b1420", sw=20) + p("M118 742V806M74 826H164M118 806L78 824M118 806L160 824", stroke="#0b1420", sw=11) + c(76, 834, 8, "#0b1420") + c(162, 834, 8, "#0b1420")
    o += p("M126 716H236L246 822", stroke="#0e1826", sw=42) + p("M230 838H284", stroke="#070d15", sw=20)
    # torso
    o += p("M112 500C84 520 78 580 80 640L84 736H176C190 690 194 620 186 566C182 530 174 508 160 498Z", suit)
    o += p("M132 494L172 494L186 562L180 566Z", WHITE) + p("M166 506L176 512L190 600L180 616L172 598Z", RED) + p("M128 494L146 496L182 584L168 572L160 580Z", lit)
    # head
    h = p("M-14 28V62L20 66L22 34Z", shade) + p("M-20 50L18 62L24 56L30 74L-8 74Z", WHITE)
    h += p("M-30 -14C-34 -54 30 -60 35 -22L36 -8L45 9L37 14L37 24C38 44 22 50 6 48C-14 46 -26 24 -30 -14Z", skin)
    h += p("M-32 12C-48 -36 -24 -66 8 -65C32 -64 44 -46 37 -24C24 -34 8 -34 0 -24L-4 -4L-12 0L-12 22C-22 26 -29 22 -32 12Z", hair)
    h += p("M-14 4L-3 2C-1 16 6 23 17 21C25 15 35 15 39 20L37 26L40 32C40 50 24 58 8 54C-10 50 -18 30 -14 4Z", hair) + p("M26 28L38 27", stroke="#c98370", sw=3.4)
    h += c(-9, 5, 7, skin) + p("M-11 3C-8 1 -5 4 -8 8", stroke=shade, sw=2)
    h += p("M14 -17L33 -17", stroke=hair, sw=4) + g(c(27, -2, 3, INK), cls="blink")
    h += c(24, -2, 11, "#ffffff30", f'stroke="{INK}" stroke-width="2.8"') + p("M13 -3L-8 -1M36 -6C41 -6 42 0 38 5", stroke=INK, sw=2.8)
    o += g(g(h, cls="nod"), "translate(150 428) scale(1.08)")
    # desk, keyboard, screen
    o += r(196, 652, 226, 14, "#2c3e52", 4) + p("M214 666V846M404 666V846", stroke="#22303f", sw=10)
    o += r(250, 644, 82, 8, "#dfe7ee", 3) + r(338, 646, 60, 6, "#0b1420", 3) + r(372, 612, 12, 36, "#0b1420")
    o += p("M356 494L404 480V626L356 616Z", "#0b1420") + p("M356 494L364 498V612L356 616Z", "#c9f4ff")
    o += r(206, 630, 24, 22, WHITE, 4) + p("M206 636C196 634 196 648 206 646", stroke=WHITE, sw=4)
    o += g(p("M202 626C196 616 206 612 200 602M216 626C210 616 220 612 214 602", stroke="#ffffff99", sw=3), cls="steam")
    # arm in front
    arm = p("M130 538C126 590 146 632 184 634L254 634", stroke=lit, sw=37) + p("M130 538C126 590 146 632 184 634L254 634", stroke=suit, sw=32)
    arm += p("M264 634H270", stroke=WHITE, sw=24) + p("M284 636H300", stroke=skin, sw=17)
    return o + g(arm, cls="key")


def skyline(col, win, items, seed):
    o = ""
    for n, (x, top, w) in enumerate(items):
        o += r(x, top, w, 900 - top, col)
        for j, wy in enumerate(range(top + 16, 850, 22)):
            for k, wx in enumerate(range(x + 10, x + w - 12, 18)):
                if (n * 7 + j * 5 + k * 3 + seed) % 4 == 0:
                    o += r(wx, wy, 9, 11, win)
    return o


def desk(x, floor, col, delay):
    """A coder at a desk, code scrolling on the wall screen above the laptop."""
    y = floor - 14
    o = robot(x, y, col, delay, typing=True) + r(x - 25, y - 6, 74, 6, "#5b7891", 2) + r(x - 21, y, 4, 14, "#5b7891") + r(x + 41, y, 4, 14, "#5b7891")
    return o + r(x - 15, y - 24, 30, 18, INK, 3) + c(x, y - 15, 2.8, col, f'class="led" style="animation-delay:-{delay}s"')


def hero(night):
    if night:
        sky, low, far, win1, ground, txt, sub = "#0a1524", "#2f5478", "#1c3654", "#3f668c", "#0b1625", WHITE, "#b9cfe4"
    else:
        sky, low, far, win1, ground, txt, sub = "#8dbbe0", "#eef4f8", "#b4cde1", "#cfe0ed", "#4f6b85", INK, "#223a53"
    grad = lambda n, a, b, d='x2="0" y2="1"': f'<linearGradient id="{n}" {d}>{a}{b}</linearGradient>'
    st = lambda col, at=0, op=1: f'<stop offset="{at}" stop-color="{col}" stop-opacity="{op}"/>'
    o = "<defs>" + grad("s", st(sky), st(low, 1)) + grad("w", st("#4d7398"), st("#a9c6de", 1)) + grad("q", st("#45617d"), st("#2c435b", 1), 'x2="1"')
    o += grad("bm", st("#c9f4ff", 0, .95), st("#7fdcff", 1, .28), 'x2="1"') + '<clipPath id="f"><rect width="1200" height="900" rx="18"/></clipPath><clipPath id="belt"><rect x="640" y="600" width="336" height="80"/></clipPath></defs><g clip-path="url(#f)">' + r(0, 0, 1200, 900, "url(#s)")
    if night:
        for i in range(30):
            x, y = (i * 263) % 1190 + 5, (i * 67) % 300 + 10
            if not (x < 470 and y < 290):
                o += c(x, y, 1 + i % 3 * .5, WHITE, f'class="led" style="animation-duration:{3+i%5}s;animation-delay:-{i%7}s" opacity=".7"')
    o += skyline(far, win1, ((-10, 420, 90), (92, 400, 70), (352, 380, 92), (452, 470, 60), (1150, 380, 60)), 1)
    o += r(0, 848, 1200, 52, ground)
    o += t(36, 100, "El Walid", 76, txt, 700) + t(36, 174, "Kadura", 76, txt, 700) + t(38, 218, "Senior Tech Lead", 32, "#ffc861" if night else "#a8321f", 700)
    for i, line in enumerate(("I run engineering like a company.", "The staff are AI agents.")):
        o += t(38, 256 + i * 30, line, 25, sub, 500)
    # his office
    o += r(24, 316, 408, 532, "#1c2e42", 10) + r(34, 326, 388, 512, "url(#w)", 4)
    for x, h in ((44, 150), (92, 210), (196, 250), (250, 170), (300, 280), (352, 220)):
        o += r(x, 838 - h, 42, h, "#ffffff2b")
    o += p("M160 326V838M296 326V838", stroke="#ffffff50", sw=4) + r(34, 828, 388, 10, "#0f1b2a40")

    # tower
    o += r(500, 28, 672, 820, "url(#q)") + r(490, 20, 692, 12, "#1c2e42", 3) + p("M1130 20V-6", stroke="#1c2e42", sw=5) + c(1130, 6, 5, RED, 'class="led"')
    tint = ["#dbe6f0", "#e8eff5", "#e8eff5", "#dbe6f0", "#f4e8cf", "#152a40"]
    for (y0, y1), col in zip(ROOM, tint):
        o += r(L, y0, R - L, y1 - y0, col) + r(L, y1 - 5, R - L, 5, "#0f1b2a2c")
    for k in (0, 3):
        o += r(802, ROOM[k][0], 12, ROOM[k][1] - ROOM[k][0], "#3b556f")
    # ducts, risers and chutes
    tube = lambda d, w=22, fill="#bccfdf": p(d, stroke="#8fa9be", sw=w + 3) + p(d, stroke=fill, sw=w)
    ch = "".join(f"M{x} {DUCT[1]}V{DUCT[2]}M{x} {DUCT[2]}V{DUCT[3]}" for x in CHUTE)
    ch += f"M733 52V98M1010 52V{DUCT[1]}M606 440V572M880 572V520M1084 {DUCT[1]}V{DUCT[2]}"
    o += tube(ch, 16, "#d3dfe9") + tube("".join(f"M{L} {y}H{R-8}" for y in DUCT[:5]) + f"M510 {DUCT[2]}V{DUCT[3]}")
    lab = lambda k, x, s2, col=INK: t(x, ROOM[k][0] + 20, s2, 18, col, 700)

    # project managers: notes slide across the board
    o += r(530, 92, 92, 66, WHITE, 4) + p("M560.500 96V154M591 96V154", stroke="#d3dde6", sw=2)
    for i, (x, y) in enumerate(((534, 98), (534, 113), (534, 128), (565, 98), (565, 128), (596, 113))):
        o += r(x, y, 22, 11, COLS[i % 5], 2, f'class="note" style="animation-delay:-{i*1.7:.1f}s"' if i < 5 else "")
    o += robot(690, 168, COLS[0], 1.1, arm="point") + robot(774, 168, COLS[3], 2.3, typing=True) + r(759, 150, 30, 18, INK, 3)
    o += lab(0, 530, "Project managers")
    # dispatchers: live board
    o += r(1030, 88, 58, 72, INK, 5)
    for i in range(12):
        o += c(1041 + i % 3 * 18, 100 + i // 3 * 16, 5, COLS[i % 5], f'class="led" style="animation-delay:-{i*.37:.1f}s;animation-duration:{1.2+i%4*.5}s"')
    for i, x in enumerate((844, 900, 956)):
        o += robot(x, 164, COLS[(i + 1) % 5], i * .9 + .3, typing=True)
    o += r(822, 156, 160, 7, "#5b7891", 2) + "".join(r(x - 15, 140, 30, 17, INK, 3) + c(x, 148, 2.8, "#7be0a8", 'class="led"') for x in (844, 900, 956))
    o += lab(0, 824, "Dispatchers")
    # coders, two floors
    o += walker(570, 420, 440, 15, COLS[1], 4, s=.6)
    for k in (0, 1):
        for i, x in enumerate(SEATS):
            o += desk(x, ROOM[k + 1][1], COLS[(i + k * 2) % 5], (i * 1.3 + k * .7) % 5)
    o += lab(1, 525, "Coders") + lab(2, 525, "Coders")
    # testers
    o += r(546, 498, 76, 60, "#3b526a", 5) + r(554, 508, 60, 26, INK, 4) + p("M558 521H570L575 513L582 529L587 521H610", stroke="#7be0a8", sw=3, extra='class="pulse" pathLength="100" stroke-dasharray="60 40"')
    o += robot(676, 556, COLS[4], 2.2, arm="lens") + robot(728, 556, COLS[1], .6, typing=True) + robot(776, 556, COLS[2], 1.7, typing=True)
    o += r(717, 530, 22, 30, INK, 4) + r(720, 534, 16, 20, GREEN, 2, 'class="led" style="animation-duration:2.2s"') + r(765, 530, 22, 30, INK, 4) + r(768, 534, 16, 20, RED, 2, 'class="led" style="animation-duration:3s"')
    o += lab(3, 530, "Testers")
    # reviewers: a line sweeps down the diff
    o += r(836, 484, 88, 58, INK, 5) + r(840, 488, 80, 50, WHITE, 2) + r(860, 542, 40, 14, "#3b526a", 2)
    for i, (w, col) in enumerate(((44, "#b7c4d0"), (62, "#e79a8d"), (56, "#7cc9a3"), (36, "#7cc9a3"), (50, "#b7c4d0"))):
        o += r(847, 493 + i * 9, w, 4, col, 2)
    o += r(840, 488, 80, 7, "#4fb3e866", 0, 'class="scan"')
    o += robot(972, 556, COLS[3], 1.6, arm="point") + robot(1022, 556, COLS[0], .3, typing=True) + r(1007, 538, 30, 18, INK, 3) + robot(1070, 556, COLS[4], 3.1, typing=True) + r(1055, 538, 30, 18, INK, 3)
    o += lab(3, 824, "Reviewers")
    # context: what goes into the window, sorted on a belt
    o += lab(4, 530, "Context") + t(530, 623, "docs, code, rules", 14, "#5a4a26")
    o += robot(700, 662, COLS[0], .5, arm="reach") + robot(796, 662, COLS[2], 1.6, arm="reach") + robot(892, 662, COLS[3], 2.7, arm="reach")
    o += r(640, 664, 336, 11, "#3b526a", 5) + p("M640 669.500H976", stroke="#8ea3b8", sw=3, extra='class="belt" stroke-dasharray="6 14"') + "".join(p(f"M{x} 675V690", stroke="#3b526a", sw=6) for x in (660, 808, 956))
    items = ""
    for i in range(-2, 8):
        x, k = 650 + i * 56, i % 4
        items += r(x, 640, 32, 24, WHITE, 3, f'stroke="{INK}" stroke-width="1.6"')
        items += (p(f"M{x+7} 647H{x+25}M{x+7} 652H{x+25}M{x+7} 657H{x+18}", stroke="#8a9bad", sw=2.4), p(f"M{x+12} 646L{x+7} 652L{x+12} 658M{x+20} 646L{x+25} 652L{x+20} 658", stroke=COLS[0], sw=2.8), p(f"M{x+8} 652L{x+13} 657L{x+24} 646", stroke=GREEN, sw=3), c(x + 16, 652, 7, "none", f'stroke="{COLS[1]}" stroke-width="2.6"') + p(f"M{x+16} 648V652H{x+19}", stroke=COLS[1], sw=2.4))[k]
    o += '<g clip-path="url(#belt)">' + g(items, cls="flow") + "</g>"
    o += r(984, 604, 100, 82, INK, 7) + p("M1002 616H995V674H1002M1066 616H1073V674H1066", stroke="#9be7ff", sw=4)
    for i in range(5):
        o += r(1008, 662 - i * 11, 52, 7, COLS[i], 2, f'class="fill" style="animation-delay:{i*.6-6:.1f}s"')
    # memory: the archive
    for n in range(9):
        x = 634 + n * 51
        o += r(x, 728, 46, 102, "#0d1c2d", 4)
        for j in range(6):
            o += r(x + 5, 734 + j * 16, 36, 11, "#24425f", 2) + r(x + 8, 738 + j * 16, 8 + (n * 5 + j * 7) % 20, 4, ["#4fb3e8", "#7be0a8", "#e2982b"][(n + j) % 3], 2, f'class="led" style="animation-delay:-{(n*3+j*5)%8*.3:.1f}s;animation-duration:{2+(n+j)%4}s"')
    o += lab(5, 530, "Memory", WHITE) + t(530, 755, "nothing learned", 14, "#b9cfe4") + t(530, 771, "is lost", 14, "#b9cfe4")
    o += p("M776 724V830M800 724V830" + "".join(f"M776 {y}H800" for y in range(738, 830, 15)), stroke="#c98f3a", sw=4)
    o += g(robot(788, 806, COLS[1], .8, arm="reach", s=.6), cls="climb") + walker(656, 830, 90, 6, COLS[0], 2) + walker(850, 830, 200, 11, COLS[4], 6) + robot(1066, 829, COLS[3], 1.4, arm="reach")
    # lift
    o += r(1108, 64, 52, 768, "#101d2c") + p("M1134 64V832", stroke="#33475c", sw=3)
    o += g(r(1111, 734, 46, 96, "#dbe6f0", 4) + robot(1134, 804, COLS[2], 1.2, arm="carry", s=.66, legs=True) + r(1111, 734, 46, 6, "#e2982b", 2), cls="lift")
    o += p("M1166 800V70", stroke="#9be7ff", sw=4, extra='class="feed" stroke-dasharray="2 14"')

    # the screen projects the whole building
    o += p("M404 482L500 30V846L404 624Z", "url(#bm)", extra='class="beam"')
    for i in range(12):
        ty = 70 + (i * 311) % 740
        o += r(-4, -4, 8 + i % 3 * 3, 8 + i % 3 * 3, ["#ffffff", "#9be7ff", "#ffc861"][i % 3], 1, f'class="bit" style="--y:{ty}px;animation-delay:-{i*.33:.2f}s"')
    o += walid()
    trips = ((0, 1, False), (1, 5, False), (0, 6, True), (1, 2, False), (0, 4, False), (1, 0, True), (0, 7, False), (1, 7, False), (0, 2, False))
    tickets, css = zip(*(journey(i, *q, len(trips)) for i, q in enumerate(trips)))
    o += "".join(tickets) + "</g>"
    stops = [0, -140, -272, -400, -532, -660]
    order, lift = [0, 3, 1, 5, 2, 4, 0], ""
    for i, k in enumerate(order):
        a0 = i * 100 / 6
        lift += f"{max(a0-5,0):.1f}%,{min(a0+5,100):.1f}%{{transform:translateY({stops[k]}px)}}"
    svg(f"hq-{'night' if night else 'day'}.svg", 1200, 900, o, "El Walid Kadura, Senior Tech Lead. I run engineering like a company, and the staff are AI agents",
        "Walid, in a suit, works at his computer. The screen projects an office tower full of AI agents: project managers, dispatchers, two floors of coders, testers, reviewers, a context floor and a memory archive. Tickets leave his screen, cross the building and come back approved.",
        "".join(css) + "@keyframes lift{" + lift + "}" + """
.lift{animation:lift 26s infinite ease-in-out}
.nod{animation:nod 3.4s infinite alternate ease-in-out}@keyframes nod{0%,40%{transform:none}100%{transform:translateY(-4px)}}
.eyes{animation:eyes 6s infinite}@keyframes eyes{0%,30%{transform:none}35%,55%{transform:translateX(-5px)}60%,85%{transform:translateX(5px)}90%{transform:none}}
.work{animation:work 1.8s infinite alternate ease-in-out}@keyframes work{from{transform:rotate(-14deg)}to{transform:rotate(20deg)}}
.walk{animation:walk 10s infinite alternate linear}@keyframes walk{0%,6%{transform:none}94%,100%{transform:translateX(var(--d))}}
.leg{animation:leg .45s infinite alternate ease-in-out}.alt{animation-direction:alternate-reverse}@keyframes leg{from{transform:rotate(-20deg)}to{transform:rotate(20deg)}}
.climb{animation:climb 7s infinite alternate ease-in-out}@keyframes climb{0%,15%{transform:none}85%,100%{transform:translateY(-34px)}}
.note{animation:note 9s infinite}@keyframes note{0%,60%{transform:none}70%,92%{transform:translateX(31px)}100%{transform:none}}
.flow{animation:flow 6s infinite linear}@keyframes flow{to{transform:translateX(224px)}}
.belt{animation:belt .54s infinite linear}@keyframes belt{to{stroke-dashoffset:-20}}
.fill{animation:fill 6s infinite}@keyframes fill{0%{opacity:0;transform:translateY(-14px)}8%,85%{opacity:1;transform:none}92%,100%{opacity:0}}
.scan{animation:scan 2.6s infinite alternate ease-in-out}@keyframes scan{to{transform:translateY(43px)}}
.pulse{animation:pulse 1.4s infinite linear}@keyframes pulse{to{stroke-dashoffset:-100}}
.feed{animation:feed 1s infinite linear}@keyframes feed{to{stroke-dashoffset:-16}}
.beam{animation:beam 2.2s infinite alternate ease-in-out}@keyframes beam{from{opacity:.7}to{opacity:1}}
.bit{opacity:0;animation:bit 4s infinite ease-in}@keyframes bit{0%{transform:translate(406px,553px) scale(.5);opacity:0}12%{opacity:1}90%{opacity:1}100%{transform:translate(500px,var(--y)) scale(1.3);opacity:0}}
.key{animation:key .32s infinite alternate ease-in-out}@keyframes key{to{transform:translateY(-3px)}}
.steam{animation:steam 3s infinite}@keyframes steam{0%{opacity:0;transform:translateY(6px)}50%{opacity:1}100%{opacity:0;transform:translateY(-8px)}}""")


# ---------- cards ----------
def card(name, bg, art, title, when, lines, fg=WHITE, soft="#c6d4e2", css=""):
    o = f'<defs><clipPath id="k"><rect width="640" height="440" rx="20"/></clipPath></defs><g clip-path="url(#k)">' + r(0, 0, 640, 440, bg) + art
    o += t(32, 338, title, 40, fg, 700) + t(608, 338, when, 23, soft, 500, "end")
    for i, line in enumerate(lines):
        o += t(32, 376 + i * 31, line, 24, soft)
    svg(name, 640, 440, o + "</g>", title, " ".join(lines), css)


def cards():
    # GolfN: a hole seen on a phone, the shot lands, points go up
    a = p("M0 220C160 150 320 210 640 130V290H0Z", "#14532d") + p("M0 262C200 200 420 262 640 196V290H0Z", "#1f7a3f")
    a += r(236, 26, 168, 290, "#050807", 24, 'stroke="#3a463f" stroke-width="3"') + f'<clipPath id="ph"><rect x="245" y="35" width="150" height="272" rx="16"/></clipPath>'
    a += '<g clip-path="url(#ph)">' + r(245, 35, 150, 272, "#1b5e33") + p("M290 310C250 230 350 190 318 90", stroke="#4fb56a", sw=58) + p("M262 170a20 14 0 1 0 1 0z", "#e8d9a0") + p("M356 214a22 15 0 1 0 1 0z", "#58b7e0") + c(318, 98, 25, "#7fd694") + "</g>"
    a += p("M300 262C250 190 270 130 318 100", stroke=WHITE, sw=3, extra='stroke-dasharray="3 9"') + p("M322 98V54", stroke=WHITE, sw=4) + p("M322 54L348 64L322 74Z", RED)
    a += g(c(0, 0, 6, WHITE), cls="ball")
    a += r(426, 78, 168, 66, WHITE, 14) + c(458, 111, 17, "#f2b33d") + t(458, 119, "N", 21, INK, 700, "middle") + t(486, 119, "+ points", 25, INK, 700)
    a += r(46, 96, 168, 66, "#0b100dcc", 14) + t(130, 138, "142 yd", 30, WHITE, 700, "middle")
    a += r(0, 286, 640, 160, "#101512")
    card("golfn.svg", "#0c2a1a", a, "GolfN", "iOS, Android", ["The golf app that rewards your game: 3D GPS,", "scoring and stats, and points you spend on gear."], css=
         "@keyframes ball{0%,12%{transform:translate(300px,262px)}30%{transform:translate(266px,190px)}48%,86%{transform:translate(318px,100px)}87%,90%{opacity:0;transform:translate(318px,100px)}91%{opacity:0;transform:translate(300px,262px)}100%{opacity:1;transform:translate(300px,262px)}}.ball{transform:translate(318px,100px);animation:ball 5s infinite ease-in-out}")
    # Tamafit: the avatar curls, muscles earn XP
    skin, hair = "#e9b98f", "#b04be0"
    a = c(320, 170, 150, "#8b5cf633") + c(320, 170, 112, "#8b5cf644") + r(0, 286, 640, 160, "#0f0a1f") + r(196, 280, 248, 10, "#8b5cf6", 5)
    a += p("M302 212L294 272M338 212L346 272", stroke=skin, sw=20) + p("M286 278H304M336 278H354", stroke=INK, sw=15) + p("M290 190H350L354 236H324L320 224L316 236H286Z", "#1d1530")
    a += p("M284 128C300 118 340 118 356 128L350 196H290Z", "#0b0716") + r(311, 104, 18, 22, skin, 6) + p("M292 74C292 54 348 54 348 74V88C348 104 334 112 320 112C306 112 292 104 292 88Z", skin)
    a += p("M284 84C276 62 284 52 280 40L298 48L304 28L320 42L338 26L342 46L362 40L354 60C360 68 358 76 354 86L344 66L332 74L322 64L310 74L298 66Z", hair)
    a += p("M302 78L313 82M338 78L327 82", stroke=INK, sw=3.5) + c(309, 88, 3, INK) + c(331, 88, 3, INK) + p("M313 100H327", stroke=INK, sw=2.5)
    for k in (-1, 1):
        x = 320 + k * 38
        bell = p(f"M{x+k*14-20} 208H{x+k*14+20}", stroke="#d8dbe8", sw=6) + r(x + k * 14 - 28, 193, 11, 30, "#6b7088", 3) + r(x + k * 14 + 17, 193, 11, 30, "#6b7088", 3)
        a += p(f"M{x} 134L{x+k*12} 170", stroke=skin, sw=17) + g(p(f"M{x+k*12} 170L{x+k*14} 206", stroke=skin, sw=15) + bell, cls="curl", style=f"transform-origin:{x+k*12}px 170px")
    for x, y, w, txt, col, dl in ((52, 74, 160, "Biceps +15 XP", "#22c55e", 0), (440, 64, 152, "Level 8", "#fb923c", 1.2), (440, 186, 164, "Streak x1.4", "#facc15", 2.2), (52, 190, 128, "10 kg", "#c4b5fd", 3)):
        a += g(r(x, y, w, 44, "#0b0716", 14, f'stroke="{col}" stroke-width="2"') + t(x + w / 2, y + 30, txt, 21, col, 700, "middle"), cls="bob", style=f"animation-delay:-{dl}s")
    card("tamafit.svg", "#22124d", a, "Tamafit", "iOS, Android", ["A 3D avatar that trains with you and levels up", "muscle by muscle, from Rookie to Champion."], soft="#cfc3f5", css="@keyframes curl{0%,15%{transform:scaleY(1)}55%,70%{transform:scaleY(-.75)}100%{transform:scaleY(1)}}.curl{animation:curl 2.6s infinite ease-in-out}")
    # The Spider: Golden Gate, its cables carrying light like fibre
    a = c(470, 150, 62, "#ffd9a0") + p("M0 220C90 150 170 200 250 178C360 146 470 204 640 160V300H0Z", "#c4694f")
    cable = "M-20 120C30 190 90 190 150 66C230 226 410 226 490 66C550 190 610 190 660 120"
    for x in range(10, 640, 20):
        a += p(f"M{x} 236V{ 236-34 if not (120<x<180 or 460<x<520) else 236-70}", stroke="#8e2a1c", sw=2)
    a += r(0, 232, 640, 13, "#b8371f")
    for x in (150, 490):
        a += r(x - 15, 56, 10, 230, "#b8371f") + r(x + 5, 56, 10, 230, "#b8371f") + "".join(r(x - 15, y, 30, 9, "#b8371f") for y in (62, 104, 146, 188))
    a += p(cable, stroke="#8e2a1c", sw=6)
    win = lambda x, y, w, h, bar, inside, dl: g(r(x, y, w, h, WHITE, 10, f'stroke="{INK}" stroke-width="3"') + p(f"M{x} {y+22}V{y+10}a10 10 0 0 1 10 -10H{x+w-10}a10 10 0 0 1 10 10V{y+22}Z", bar) + "".join(c(x + 14 + i * 12, y + 11, 3.5, WHITE) for i in range(3)) + inside, cls="bob", style=f"animation-delay:-{dl}s")
    a += win(44, 98, 214, 150, INK, r(46, 120, 210, 126, "#cfe6d2", 6) + p("M60 226L104 176L150 206L200 146L246 170", stroke="#ffffff", sw=9) + p("M60 226L104 176L150 206L200 146L246 170", stroke=COLS[0], sw=4, extra='class="fib" stroke-dasharray="16 10"') + "".join(c(x, y, 7, RED) for x, y in ((104, 176), (200, 146))), 0)
    a += win(386, 84, 214, 150, "#7a6bd0", "".join(r(406 + i * 34, 218 - h, 22, h, COLS[i], 3) for i, h in enumerate((40, 66, 52, 88, 74))), 1.4)
    a += g(r(276, 66, 92, 176, INK, 16) + r(283, 74, 78, 160, "#fff4e0", 9) + r(291, 86, 62, 44, "#e2982b", 5) + "".join(r(291, 140 + i * 18, 62 - i * 9, 8, "#c9b99a", 4) for i in range(3)) + r(291, 204, 62, 20, GREEN, 6), cls="bob", style="animation-delay:-2.2s")
    a += r(0, 286, 640, 160, "#13263c")
    card("the-spider.svg", "#f0a368", a, "The Spider", "San Francisco", ["Full-stack engineer. Built multiple apps for", "clients, like HexMAP for fibre network maps."], css="@keyframes fib{to{stroke-dashoffset:-26}}.fib{animation:fib 1s infinite linear}")
    # Visiperf: services exchanging messages
    boxes = ((42, 52, "Products", COLS[0]), (42, 186, "Invoicing", COLS[1]), (258, 119, "Gateway", WHITE), (474, 52, "App", COLS[4]), (474, 186, "App", COLS[4]))
    wires = ("M166 87C220 87 210 154 258 154", "M166 221C220 221 210 154 258 154", "M382 154C430 154 420 87 474 87", "M382 154C430 154 420 221 474 221")
    a = "".join(p(w, stroke="#5d8df0", sw=6) + p(w, stroke=WHITE, sw=7, extra=f'class="pk" pathLength="100" stroke-dasharray="7 93" style="animation-delay:-{i*.7}s"') for i, w in enumerate(wires))
    for x, y, n, col in boxes:
        a += r(x, y, 124, 70, "#0a2a66", 12, f'stroke="{col}" stroke-width="3"') + c(x + 16, y + 14, 4.5, col, 'class="led"') + t(x + 62, y + 47, n, 23, WHITE, 700, "middle")
    a += r(0, 286, 640, 160, "#0a2150")
    card("visiperf.svg", "#1450c8", a, "Visiperf", "2020 to 2023", ["Full-stack developer. Built the products service,", "a new invoicing service and the gateways."], soft="#c3d5fb", css="@keyframes pk{from{stroke-dashoffset:7}to{stroke-dashoffset:-93}}.pk{animation:pk 2.8s infinite linear}")
    # UTBM: degree
    a = p("M0 236C130 170 250 214 360 190C480 164 560 200 640 176V300H0Z", "#5b6f9c")
    a += r(120, 150, 400, 136, "#e6ebf3") + p("M286 150L320 122L354 150Z", "#c9d3e2") + r(108, 142, 424, 12, "#c9d3e2", 3)
    for i in range(8):
        a += "" if i in (3, 4) else r(140 + i * 46, 174, 28, 34, "#4d7398", 2) + r(140 + i * 46, 224, 28, 34, "#4d7398", 2)
    a += r(280, 196, 80, 90, "#33476b") + p("M320 196V286", stroke="#e6ebf3", sw=3)
    a += g(p("M320 20L404 54L320 88L236 54Z", INK) + p("M274 72V100C294 116 346 116 366 100V72L320 90Z", "#22354d") + p("M320 54L392 66V100", stroke="#f2b33d", sw=4) + c(392, 104, 7, "#f2b33d"), cls="bob")
    a += r(0, 286, 640, 160, "#22304f")
    card("utbm.svg", "#8ea4cf", a, "UTBM", "2020 to 2023", ["Engineering degree, a master's in computer", "science. Before that, a two-year degree at IUT2."], soft="#cbd6ee")


OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
hero(True); hero(False); cards()
