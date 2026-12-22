"""Draws every picture of the profile README. Run: pip install uharfbuzz && python3 studio/build.py

Text is converted to outlines, so the pictures need no font on the reader's side.
All motion is CSS and stops under prefers-reduced-motion.
"""
import base64, math, pathlib
import uharfbuzz as hb

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
FONTS = {w: hb.Font(hb.Face((HERE / f"familjen-{w}.ttf").read_bytes())) for w in (500, 700)}
INK, WHITE, RED, GREEN, SUIT = "#0f1b2a", "#f6f9fc", "#d8432f", "#2f9e6a", "#22354d"


def shape(s, w=700):
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(FONTS[w], buf)
    return buf


def t(x, y, s, size=20, fill=INK, w=500, anchor="start"):
    font, buf = FONTS[w], shape(s, w)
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
# Rooms are (top, bottom); tickets travel in the ducts between them.
L, R, WEST, EAST, STREET = 584, 1046, 520, 1180, 664
DUCT = [111, 243, 375, 507, 639]
ROOM = [(122, 232), (254, 364), (386, 496), (518, 628)]
SEATS = [618 + 88 * i for i in range(5)]
CHUTE = [x + 38 for x in SEATS]
OFFICE = (.68, 44, 87.4)
SCREEN = (322, 466)
T = 32.0


def journey(i, seat, bounced, n):
    """One ticket: out of Walid's screen, down the building floor by floor, and back to him."""
    x = CHUTE[seat]
    pm, orch, test, rev = 790, 990, 636, 876
    go = [(orch, DUCT[2]), (x, DUCT[2]), (x, 462)]
    out = [(x, DUCT[3]), (test, DUCT[3]), (test, 566)]
    legs = [[SCREEN, (WEST, DUCT[0]), (pm, DUCT[0]), (pm, 168)], [(pm, DUCT[1]), (orch, DUCT[1]), (orch, 300)], go, out]
    if bounced:
        legs += [out[-2::-1] + [go[-1]], out]
    legs += [[(test, DUCT[4]), (rev, DUCT[4]), (rev, 570)], [(rev, DUCT[4]), (WEST, DUCT[4]), SCREEN]]
    speed, now, at = 330, .4, SCREEN
    pts, marks = [(0, at), (now, at)], []
    for k, leg in enumerate(legs):
        for q in leg:
            now += math.dist(at, q) / speed
            pts.append((now, q)); at = q
        marks.append(now)
        now += (2.4 if k == 2 or (bounced and k == 4) else 1.1) if k < len(legs) - 1 else .3
        pts.append((now, at))
    assert now + .4 < T, (i, now)
    pc = lambda v: f"{100 * v / T:.2f}%"
    css = f"@keyframes m{i}{{" + "".join(f"{pc(v)}{{transform:translate({a:.0f}px,{b:.0f}px)}}" for v, (a, b) in pts) + f"100%{{transform:translate({at[0]}px,{at[1]}px)}}}}"
    css += f"@keyframes o{i}{{0%{{opacity:0}}{pc(.4)},{pc(now-.2)}{{opacity:1}}{pc(now)},100%{{opacity:0}}}}"
    if bounced:
        css += f"@keyframes b{i}{{0%,{pc(marks[3]+.6)}{{opacity:0}}{pc(marks[3]+.7)},{pc(marks[4]+1.8)}{{opacity:1}}{pc(marks[4]+1.9)},100%{{opacity:0}}}}"
    ok = marks[-2] + .7
    css += f"@keyframes s{i}{{0%,{pc(ok)}{{opacity:0}}{pc(ok+.1)},100%{{opacity:1}}}}"
    A = lambda k: f"animation:{k}{i} {T}s {-i * T / n:.2f}s infinite linear"
    box = lambda col: r(-15, -10, 30, 20, col, 3, f'stroke="{INK}" stroke-width="1.8"')
    k = box("#fff") + r(-15, -10, 8, 20, COLS[seat % 5], 2) + p("M-3 -3H10M-3 4H6", stroke="#8a9bad", sw=2.6)
    if bounced:
        k += g(box(RED) + p("M-5 -5L5 5M5 -5L-5 5", stroke=WHITE, sw=3.2), style=A("b") + ";opacity:0")
    k += g(box(GREEN) + p("M-6 0L-1 5L7 -5", stroke=WHITE, sw=3.2), style=A("s") + ";opacity:0")
    return g(g(k, style=A("o")), cls="ticket", style=A("m")), css


def person():
    """The boss at the desk, in a suit, seen from the side. No face on purpose: it could be anyone."""
    skin, shade, hair, suit, lit = "#d6a07a", "#bd865f", "#1a1614", "#131f30", "#2a405c"
    o = p("M62 560C52 620 56 690 72 734H168", stroke="#0b1420", sw=20) + p("M118 742V806M74 826H164M118 806L78 824M118 806L160 824", stroke="#0b1420", sw=11) + c(76, 834, 8, "#0b1420") + c(162, 834, 8, "#0b1420")
    o += p("M126 716H236L246 822", stroke="#0e1826", sw=42) + p("M230 838H284", stroke="#070d15", sw=20)
    o += p("M112 500C84 520 78 580 80 640L84 736H176C190 690 194 620 186 566C182 530 174 508 160 498Z", suit)
    o += p("M132 494L172 494L186 562L180 566Z", WHITE) + p("M166 506L176 512L190 600L180 616L172 598Z", RED) + p("M128 494L146 496L182 584L168 572L160 580Z", lit)
    h = p("M-14 28V62L20 66L22 34Z", shade) + p("M-20 50L18 62L24 56L30 74L-8 74Z", WHITE)
    h += p("M-30 -14C-34 -54 30 -60 35 -22L36 -6L43 9L37 14L37 24C38 44 22 50 6 48C-14 46 -26 24 -30 -14Z", skin)
    h += p("M-32 12C-48 -36 -24 -66 8 -65C32 -64 44 -46 37 -24C24 -34 8 -34 0 -24L-4 -4L-12 0L-12 22C-22 26 -29 22 -32 12Z", hair)
    h += p("M-14 6L-5 6C-2 22 8 30 20 30C28 29 34 27 38 26C40 46 24 53 8 50C-8 46 -17 28 -14 6Z", hair) + c(-9, 5, 7, skin)
    o += g(g(h, cls="nod"), "translate(150 428) scale(1.08)")
    o += r(196, 652, 226, 14, "#2c3e52", 4) + p("M214 666V846M404 666V846", stroke="#22303f", sw=10)
    o += r(250, 644, 82, 8, "#dfe7ee", 3) + r(338, 646, 60, 6, "#0b1420", 3) + r(372, 612, 12, 36, "#0b1420")
    o += p("M356 494L404 480V626L356 616Z", "#0b1420") + p("M356 494L364 498V612L356 616Z", "#c9f4ff")
    o += r(206, 630, 24, 22, WHITE, 4) + p("M206 636C196 634 196 648 206 646", stroke=WHITE, sw=4)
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
    y = floor - 15
    o = robot(x, y, col, delay, typing=True, s=.8) + r(x - 30, y - 6, 84, 7, "#5b7891", 2) + r(x - 26, y, 4, 15, "#5b7891") + r(x + 46, y, 4, 15, "#5b7891")
    return o + r(x - 17, y - 26, 34, 20, INK, 3) + c(x, y - 16, 3, col, f'class="led" style="animation-delay:-{delay}s"')


def tree(x, y, k, col):
    return g(r(-4, -40, 8, 40, "#5a4636") + c(0, -66, 30, col) + c(-18, -48, 20, col) + c(18, -48, 20, col), f"translate({x} {y}) scale({k})")


def hero(night):
    if night:
        sky, low, far, win1, txt, sub = "#0a1524", "#2f5478", "#1b3350", "#3f668c", WHITE, "#b9cfe4"
        wall, trim, dark, lit, street, soil, leaf = "#5a748f", "#7f99b3", "#24384d", "#ffd98a", "#1d2b3a", "#101a26", "#1f4d45"
    else:
        sky, low, far, win1, txt, sub = "#8dbbe0", "#eef4f8", "#b4cde1", "#cfe0ed", INK, "#223a53"
        wall, trim, dark, lit, street, soil, leaf = "#c8d3de", "#f2f6fa", "#7d97b0", "#5f9bc9", "#77889a", "#5b4a3e", "#4f9a6b"
    grad = lambda n, a, b, d='x2="0" y2="1"': f'<linearGradient id="{n}" {d}>{a}{b}</linearGradient>'
    st = lambda col, at=0, op=1: f'<stop offset="{at}" stop-color="{col}" stop-opacity="{op}"/>'
    o = "<defs>" + grad("s", st(sky), st(low, 1)) + grad("w", st("#4d7398"), st("#a9c6de", 1)) + grad("bm", st("#c9f4ff", 0, .95), st("#7fdcff", 1, .2), 'x2="1"')
    o += '<clipPath id="f"><rect width="1200" height="870" rx="18"/></clipPath></defs><g clip-path="url(#f)">' + r(0, 0, 1200, 870, "url(#s)")
    if night:
        for i in range(34):
            x, y = (i * 263) % 1190 + 5, (i * 67) % 300 + 10
            if not (x < 480 and y < 280):
                o += c(x, y, 1 + i % 3 * .5, WHITE, f'class="led" style="animation-duration:{3+i%5}s;animation-delay:-{i%7}s" opacity=".7"')
    o += skyline(far, win1, ((-10, 430, 74), (330, 400, 66), (404, 470, 84), (470, 350, 60), (1170, 300, 60)), 1)
    o += t(44, 96, "El Walid", 74, txt, 700) + t(44, 168, "Kadura", 74, txt, 700) + t(46, 211, "Senior Tech Lead", 32, "#ffc861" if night else "#a8321f", 700)
    o += r(302, 184, 74, 34, "#ffc861" if night else "#a8321f", 17) + t(339, 210, "10x", 26, INK if night else WHITE, 700, "middle")
    for i, line in enumerate(("I run engineering like a company.", "One engineer, the output of ten.")):
        o += t(46, 246 + i * 29, line, 24, sub, 500)

    # ground and basement
    o += r(0, STREET, 1200, 300, soil) + r(0, STREET, 1200, 14, street) + p(f"M0 {STREET+7}H1200", stroke="#ffffff40", sw=2, extra='stroke-dasharray="18 16"')
    # his office
    k, dx, dy = OFFICE
    room = r(16, 306, 424, 542, dark, 6) + r(6, 296, 444, 20, trim, 4) + r(34, 330, 388, 508, "url(#w)", 3)
    for x, h in ((44, 150), (92, 210), (196, 250), (250, 170), (300, 280), (352, 220)):
        room += r(x, 838 - h, 42, h, "#ffffff2b")
    room += p("M160 330V838M296 330V838", stroke="#ffffff50", sw=5) + r(34, 828, 388, 10, "#0f1b2a40")
    o += g(room, f"translate({dx} {dy}) scale({k})")

    # the tower: facade, roof, sign, door
    o += r(WEST, 88, EAST - WEST, STREET - 88, wall)
    for x0 in (WEST + 8, 1116):
        for n in range(4):
            top = ROOM[n][0]
            for q in range(2):
                for m in range(2):
                    if n == 3 and x0 < 600 and m == 1:
                        continue
                    on = (n * 3 + q * 2 + m + (x0 > 600)) % 4
                    o += r(x0 + q * 26, top + 8 + m * 50, 20, 38, lit if on else dark, 2, f'class="led" style="animation-duration:{9+n*2+q}s;animation-delay:-{n*3+m*2}s"' if on == 1 and night else "")
            o += r(WEST if x0 < 600 else 1110, ROOM[n][1] + 5, 64 if x0 < 600 else 70, 8, trim)
    o += r(WEST - 12, 76, EAST - WEST + 24, 16, trim, 3) + r(WEST + 20, 64, EAST - WEST - 40, 14, dark, 2)
    o += r(1112, 40, 44, 24, dark, 2) + p("M1118 46H1150M1118 52H1150M1118 58H1150", stroke=trim, sw=2) + p("M1086 64V8", stroke=dark, sw=5) + c(1086, 8, 5, RED, 'class="led"')
    o += p("M640 64V52M720 64V52M800 64V52M880 64V52M960 64V52", stroke=dark, sw=5) + t(800, 52, "KADURA HQ", 50, "#ffc861" if night else "#a8321f", 700, "middle")
    o += r(WEST + 6, 574, 50, STREET - 574, dark, 2) + r(WEST + 10, 580, 20, STREET - 580, lit, 1) + r(WEST + 32, 580, 20, STREET - 580, lit, 1) + p(f"M{WEST-14} 572H{WEST+60}L{WEST+54} 556H{WEST-4}Z", RED)
    # cutaway
    o += r(L - 6, 96, 526, STREET - 96, "#33485e")
    for n, (y0, y1) in enumerate(ROOM):
        o += r(L, y0, R - L, y1 - y0, ["#e3ebf3", "#dce9ee", "#ebf1f6", "#e3ebf3"][n]) + r(L, y1 - 5, R - L, 5, "#0f1b2a2c")
    o += r(811, ROOM[3][0], 10, 110, "#33485e")
    tube = lambda d, w=20, fill="#bccfdf": p(d, stroke="#8fa9be", sw=w + 3) + p(d, stroke=fill, sw=w)
    ch = "".join(f"M{x} {DUCT[2]}V{DUCT[3]}" for x in CHUTE) + f"M790 {DUCT[0]}V{DUCT[1]}M990 {DUCT[1]}V{DUCT[2]}M636 {DUCT[3]}V{DUCT[4]}M876 {DUCT[4]}V570"
    o += tube(ch, 18, "#d3dfe9") + tube("".join(f"M{L} {y}H{R-2}" for y in DUCT))
    lab = lambda n, x, s2: t(x, ROOM[n][0] + 21, s2, 19, INK, 700)

    # product managers
    o += r(598, 152, 116, 70, WHITE, 4) + p("M636.500 156V218M675 156V218", stroke="#d3dde6", sw=2)
    for i, (x, y) in enumerate(((602, 158), (602, 175), (602, 192), (641, 158), (641, 192), (680, 175))):
        o += r(x, y, 29, 13, COLS[i % 5], 2, f'class="note" style="animation-delay:-{i*1.7:.1f}s"' if i < 5 else "")
    o += robot(756, 228, COLS[0], 1.1, arm="point", s=.82)
    for x, col, dl in ((850, COLS[3], 2.3), (934, COLS[2], .8)):
        o += robot(x, 218, col, dl, typing=True, s=.82) + r(x - 30, 212, 60, 7, "#5b7891", 2) + p(f"M{x-24} 219V230M{x+24} 219V230", stroke="#5b7891", sw=4) + r(x - 17, 192, 34, 20, INK, 3) + c(x, 202, 3, col, 'class="led"')
    o += walker(1022, 230, -18, 4, COLS[4], 3) + lab(0, 596, "Product managers")
    # orchestrators: the live graph of who does what
    o += r(598, 284, 176, 74, INK, 6)
    nodes = ((618, 321), (662, 300), (662, 342), (708, 300), (708, 342), (754, 321))
    for i, (m, n) in enumerate(((0, 1), (0, 2), (1, 3), (2, 4), (1, 4), (3, 5), (4, 5))):
        o += p(f"M{nodes[m][0]} {nodes[m][1]}L{nodes[n][0]} {nodes[n][1]}", stroke="#3f5f7d", sw=3) + p(f"M{nodes[m][0]} {nodes[m][1]}L{nodes[n][0]} {nodes[n][1]}", stroke="#9be7ff", sw=3, extra=f'class="pk" pathLength="100" stroke-dasharray="22 78" style="animation-delay:-{i*.5}s"')
    o += "".join(c(x, y, 8, COLS[i % 5]) for i, (x, y) in enumerate(nodes))
    for i, x in enumerate((818, 878, 938)):
        o += robot(x, 350, COLS[(i + 1) % 5], i * .9 + .3, typing=True, s=.82)
    o += r(790, 342, 176, 8, "#5b7891", 2) + p("M800 350V362M956 350V362", stroke="#5b7891", sw=5) + "".join(r(x - 17, 322, 34, 20, INK, 3) + c(x, 332, 3, "#7be0a8", 'class="led"') for x in (818, 878, 938))
    o += lab(1, 596, "Orchestrators")
    # coders
    o += "".join(desk(x, 496, COLS[i], i * 1.3 + .2) for i, x in enumerate(SEATS)) + lab(2, 596, "Coders")
    # testers
    o += r(598, 564, 78, 62, "#3b526a", 5) + r(606, 574, 62, 28, INK, 4) + p("M610 588H622L627 579L634 597L639 588H664", stroke="#7be0a8", sw=3, extra='class="pulse" pathLength="100" stroke-dasharray="60 40"')
    o += robot(728, 624, COLS[4], 2.2, arm="lens", s=.78) + robot(782, 624, COLS[2], .6, typing=True, s=.78) + r(770, 596, 24, 32, INK, 4) + r(773, 600, 18, 22, GREEN, 2, 'class="led" style="animation-duration:2.4s"')
    o += lab(3, 596, "Testers")
    # reviewers
    o += r(830, 550, 92, 60, INK, 5) + r(834, 554, 84, 52, WHITE, 2) + r(856, 610, 40, 16, "#3b526a", 2)
    for i, (w, col) in enumerate(((44, "#b7c4d0"), (64, "#e79a8d"), (58, "#7cc9a3"), (36, "#7cc9a3"), (50, "#b7c4d0"))):
        o += r(842, 560 + i * 9, w, 4, col, 2)
    o += r(834, 554, 84, 7, "#4fb3e866", 0, 'class="scan"') + robot(968, 624, COLS[3], 1.6, arm="point", s=.78) + robot(1018, 624, COLS[0], .3, typing=True, s=.78) + r(1002, 605, 32, 19, INK, 3)
    o += lab(3, 828, "Reviewers")
    # lift
    o += r(1054, 122, 50, 506, "#101d2c") + p("M1079 122V628", stroke="#33475c", sw=3)
    o += g(r(1057, 532, 44, 94, "#dbe6f0", 4) + robot(1079, 600, COLS[1], 1.2, arm="carry", s=.64, legs=True) + r(1057, 532, 44, 6, "#e2982b", 2), cls="lift")

    # server hall under everything
    o += r(24, 700, 1152, 146, "#33485e", 6) + r(32, 708, 1136, 130, "#132a42", 3)
    o += t(50, 740, "Memory and context", 23, WHITE, 700) + t(50, 764, "docs, code, rules, lessons", 17, "#b9cfe4") + t(50, 786, "powers every floor", 17, "#b9cfe4")
    for n in range(16):
        x = 312 + n * 53
        if n in (7, 8):
            continue
        o += r(x, 718, 47, 116, "#0a1826", 4)
        for j in range(7):
            o += r(x + 5, 724 + j * 15, 37, 11, "#22425f", 2) + r(x + 8, 728 + j * 15, 8 + (n * 5 + j * 7) % 20, 4, ["#4fb3e8", "#7be0a8", "#e2982b"][(n + j) % 3], 2, f'class="led" style="animation-delay:-{(n*3+j*5)%8*.3:.1f}s;animation-duration:{1.4+(n+j)%4*.6:.1f}s"')
    o += r(685, 716, 98, 84, "#0a1826", 7) + p("M702 728H695V788H702M766 728H773V788H766", stroke="#9be7ff", sw=4) + r(724, 800, 20, 36, "#0a1826")
    o += "".join(r(708, 776 - i * 11, 52, 7, COLS[i], 2, f'class="fill" style="animation-delay:{i*.6-6:.1f}s"') for i in range(5))
    o += p("M978 714V836M1002 714V836" + "".join(f"M978 {y}H1002" for y in range(728, 836, 15)), stroke="#c98f3a", sw=4) + g(robot(990, 812, COLS[1], .8, arm="reach", s=.62), cls="climb")
    o += walker(330, 836, 330, 13, COLS[0], 2) + walker(1040, 836, 100, 7, COLS[3], 1) + walker(815, 836, 130, 8, COLS[4], 5) + robot(664, 835, COLS[2], 1.4, arm="reach", s=.7)
    # power lines: from the servers to every floor and to the desk
    feed = lambda d: p(d, stroke="#0b2236", sw=8) + p(d, stroke="#6fe3ff", sw=4, extra='class="feed" stroke-dasharray="3 13"')
    o += feed("M1050 708V112") + feed("M581 708V112") + feed("M330 708V672H250V660")

    # the screen projects the building
    o += p(f"M319 415L{WEST} 80V{STREET}L319 512Z", "url(#bm)", extra='class="beam"')
    for i in range(12):
        o += r(-4, -4, 8 + i % 3 * 3, 8 + i % 3 * 3, ["#ffffff", "#9be7ff", "#ffc861"][i % 3], 1, f'class="bit" style="--y:{100 + (i * 311) % 540}px;animation-delay:-{i*.33:.2f}s"')
    o += tree(448, STREET, .8, leaf) + tree(24, STREET, .7, leaf) + tree(492, STREET, .55, leaf)
    o += g(person(), f"translate({dx} {dy}) scale({k})")
    trips = ((1, False), (3, True), (0, False), (4, False), (2, False), (1, False), (3, False))
    tickets, css = zip(*(journey(i, *q, len(trips)) for i, q in enumerate(trips)))
    o += "".join(tickets) + "</g>"
    lift = "".join(f"{max(i*20-5,0)}%,{min(i*20+5,100)}%{{transform:translateY({-132*q}px)}}" for i, q in enumerate((0, 2, 1, 3, 1, 0)))
    svg(f"hq-{'night' if night else 'day'}.svg", 1200, 870, o, "El Walid Kadura, Senior Tech Lead. 10x engineer. I run engineering like a company, with AI agents as the staff",
        "Someone in a suit works at a computer. The screen projects an office building, KADURA HQ, cut open to show AI agents at work: product managers, orchestrators, coders, testers and reviewers. Under the street, a server hall of memory and context powers every floor. Tickets leave the screen, cross the building and come back approved.",
        "".join(css) + "@keyframes lift{" + lift + "}" + """
.lift{animation:lift 24s infinite ease-in-out}
.nod{animation:nod 3.4s infinite alternate ease-in-out}@keyframes nod{0%,40%{transform:none}100%{transform:translateY(-4px)}}
.eyes{animation:eyes 6s infinite}@keyframes eyes{0%,30%{transform:none}35%,55%{transform:translateX(-5px)}60%,85%{transform:translateX(5px)}90%{transform:none}}
.work{animation:work 1.8s infinite alternate ease-in-out}@keyframes work{from{transform:rotate(-14deg)}to{transform:rotate(20deg)}}
.walk{animation:walk 10s infinite alternate linear}@keyframes walk{0%,6%{transform:none}94%,100%{transform:translateX(var(--d))}}
.leg{animation:leg .45s infinite alternate ease-in-out}.alt{animation-direction:alternate-reverse}@keyframes leg{from{transform:rotate(-20deg)}to{transform:rotate(20deg)}}
.climb{animation:climb 7s infinite alternate ease-in-out}@keyframes climb{0%,15%{transform:none}85%,100%{transform:translateY(-44px)}}
.note{animation:note 9s infinite}@keyframes note{0%,60%{transform:none}70%,92%{transform:translateX(39px)}100%{transform:none}}
.fill{animation:fill 6s infinite}@keyframes fill{0%{opacity:0;transform:translateY(-14px)}8%,85%{opacity:1;transform:none}92%,100%{opacity:0}}
.scan{animation:scan 2.6s infinite alternate ease-in-out}@keyframes scan{to{transform:translateY(45px)}}
.pulse{animation:pulse 1.4s infinite linear}@keyframes pulse{to{stroke-dashoffset:-100}}
.pk{animation:pk 2.4s infinite linear}@keyframes pk{from{stroke-dashoffset:22}to{stroke-dashoffset:-78}}
.feed{animation:feed .8s infinite linear}@keyframes feed{to{stroke-dashoffset:-16}}
.beam{animation:beam 2.2s infinite alternate ease-in-out}@keyframes beam{from{opacity:.7}to{opacity:1}}
.bit{opacity:0;animation:bit 4s infinite ease-in}@keyframes bit{0%{transform:translate(324px,464px) scale(.5);opacity:0}12%{opacity:1}90%{opacity:1}100%{transform:translate(520px,var(--y)) scale(1.3);opacity:0}}
.key{animation:key .32s infinite alternate ease-in-out}@keyframes key{to{transform:translateY(-3px)}}""")




# ---------- cards ----------
def image(name, x, y, w, h, extra=""):
    """A real picture, embedded so the SVG stays self-contained."""
    kind = "svg+xml" if name.endswith("svg") else "webp"
    data = base64.b64encode((HERE / "images" / name).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="data:image/{kind};base64,{data}" {extra}/>'


def card(name, bg, art, title, note, lines, soft="#c6d4e2", css="", link=False):
    link_w = lambda s: round(30 + sum(q.x_advance for q in shape(s).glyph_positions) * 23 / FONTS[700].face.upem)
    o = '<defs><clipPath id="k"><rect width="640" height="440" rx="20"/></clipPath><linearGradient id="v" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".25"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></linearGradient></defs><g clip-path="url(#k)">' + r(0, 0, 640, 440, bg) + art
    o += t(32, 338, title, 40, WHITE, 700) + (t(608 - 30 * link, 338, note, 23, WHITE if link else soft, 700, "end") if note else "")
    if link:
        o += p("M588 336L602 322M590 321H603V334", stroke=WHITE, sw=3.5) + r(608 - link_w(note), 346, link_w(note), 3, WHITE, 1.5)
    for i, line in enumerate(lines):
        o += t(32, 376 + i * 31, line, 24, soft)
    svg(name, 640, 440, o + "</g>", title, " ".join(lines), css)


PK = "@keyframes pk{from{stroke-dashoffset:9}to{stroke-dashoffset:-91}}.pk{animation:pk 2.8s infinite linear}"
AVATAR = (250, 495)  # one frame of tamafit-avatar.webp, which holds ten


def cards():
    # GolfN: the app's own screens and logo
    a = image("golfn-course.webp", 0, 0, 640, 368) + r(0, 0, 640, 300, "url(#v)")
    a += g(g(image("golfn-target.webp", 0, 0, 142, 284), "translate(300 66) rotate(-7)"), cls="bob", style="animation-delay:-1.2s")
    a += g(g(image("golfn-shop.webp", 0, 0, 142, 284), "translate(486 48) rotate(7)"), cls="bob", style="animation-delay:-2.3s")
    a += g(image("golfn-gps.webp", 382, 14, 156, 313), cls="bob")
    a += image("golfn-logo.svg", 32, 92, 226, 54) + t(32, 184, "Golf is hard. Earning", 22, WHITE, 500) + t(32, 211, "from it is simple.", 22, WHITE, 500)
    card("golfn.svg", "#0c120e", a + r(0, 286, 640, 160, "#0c120e"), "GolfN", "golfn.com", link=True, lines=["The golf app that rewards your game: 3D GPS,", "scoring and stats, and points you spend on gear."])
    # Tamafit: the real 3D avatar, ten frames of its curl
    W, H, k = AVATAR[0], AVATAR[1], 276 / AVATAR[1]
    a = image("tamafit-gym.webp", 0, -60, 640, 427) + c(320, 160, 138, "#8b5cf655") + '<ellipse cx="320" cy="278" rx="120" ry="12" fill="#8b5cf6"/>'
    a += f'<clipPath id="av"><rect x="{320 - W*k/2:.1f}" y="6" width="{W*k:.1f}" height="276"/></clipPath><g clip-path="url(#av)">' + g(image("tamafit-avatar.webp", f"{320 - W*k/2:.1f}", 6, f"{W*k*10:.1f}", 276), cls="curl") + "</g>"
    a += image("tamafit-logo.webp", 34, 30, 76, 76) + t(122, 80, "Tamafit", 34, WHITE, 700) + image("tamafit-medal.webp", 482, 24, 108, 108)
    for x, y, w, txt, col, dl in ((40, 150, 168, "Biceps +15 XP", "#22c55e", 0), (462, 152, 152, "Warrior", "#facc15", 1.2), (450, 218, 164, "Streak x1.4", "#fb923c", 2.2), (62, 216, 128, "Level 8", "#c4b5fd", 3)):
        a += g(r(x, y, w, 44, "#0b0716", 14, f'stroke="{col}" stroke-width="2"') + t(x + w / 2, y + 30, txt, 21, col, 700, "middle"), cls="bob", style=f"animation-delay:-{dl}s")
    card("tamafit.svg", "#0f0a1f", a + r(0, 286, 640, 160, "#0f0a1f"), "Tamafit", "tamafit.app", link=True, lines=["A 3D avatar that trains with you and levels up", "muscle by muscle, from Rookie to Champion."], soft="#cfc3f5",
         css=f"@keyframes curl{{to{{transform:translateX({-W*k*9:.1f}px)}}}}.curl{{animation:curl .62s infinite alternate steps(10,jump-none)}}")
    # agent teams: six offices, one agent per trade, on the same bus
    a, cells = "", ("Marketing", "Customer service", "Design", "Finance", "Knowledge", "News")
    for i, n in enumerate(cells):
        x, y, col = 20 + i % 3 * 204, 14 + i // 3 * 146, COLS[i % 5]
        fl = y + 124
        a += r(x, y, 192, 126, "#dfe8f0", 8) + r(x, y, 192, 28, col, 8) + r(x, y + 16, 192, 12, col) + t(x + 96, y + 21, n, 19, WHITE, 700, "middle") + r(x, fl - 4, 192, 6, "#0f1b2a30", 2)
        bx = x + 100
        if n == "Marketing":
            a += "".join(r(bx + 8 + k * 18, fl - 8 - h, 13, h, c2, 2, f'class="grow" style="animation-delay:{k*.2}s"') for k, (h, c2) in enumerate(((20, COLS[0]), (34, COLS[1]), (48, COLS[4]), (66, GREEN))))
            a += robot(x + 66, fl - 6, col, .4, arm="point", s=.8)
        elif n == "Customer service":
            a += robot(x + 46, fl - 6, col, 1.2, typing=True, s=.8) + p(f"M{x+24} {fl-54}A24 24 0 0 1 {x+68} {fl-54}M{x+26} {fl-46}Q{x+28} {fl-36} {x+40} {fl-36}", stroke=INK, sw=4)
            a += g(r(bx - 6, y + 36, 88, 30, WHITE, 9) + p(f"M{bx} {y+58}L{bx-12} {y+68}L{bx+12} {y+65}Z", WHITE) + r(bx + 4, y + 45, 60, 5, "#9fb2c4", 2) + r(bx + 4, y + 54, 40, 5, "#9fb2c4", 2), cls="chat")
            a += g(r(bx - 6, y + 76, 88, 28, GREEN, 9) + p(f"M{bx+24} {y+90}L{bx+34} {y+98}L{bx+52} {y+82}", stroke=WHITE, sw=5), cls="chat", style="animation-delay:1s")
        elif n == "Design":
            a += r(bx, y + 38, 80, 62, WHITE, 4, f'stroke="{INK}" stroke-width="3"') + p(f"M{bx+16} {y+100}L{bx+6} {fl-4}M{bx+64} {y+100}L{bx+74} {fl-4}", stroke=INK, sw=4)
            a += c(bx + 22, y + 58, 11, COLS[1], 'class="led"') + r(bx + 42, y + 48, 26, 20, COLS[3], 4) + p(f"M{bx+10} {y+90}C{bx+28} {y+70} {bx+44} {y+100} {bx+70} {y+78}", stroke=RED, sw=5, extra='class="draw" pathLength="100" stroke-dasharray="100"')
            a += g(robot(0, 0, col, 2, arm="reach", s=.8), f"translate({x+58} {fl-6}) scale(-1 1)")
        elif n == "Finance":
            a += robot(x + 48, fl - 12, col, .8, typing=True, s=.8) + r(x + 12, fl - 18, 74, 6, "#5b7891", 2) + r(x + 16, fl - 12, 5, 9, "#5b7891") + r(x + 76, fl - 12, 5, 9, "#5b7891")
            a += r(bx, y + 38, 78, 80, WHITE, 4) + "".join(r(bx + 9, y + 48 + k * 13, 34 - k % 2 * 8, 5, "#9fb2c4", 2) + r(bx + 52, y + 48 + k * 13, 17, 5, [GREEN, RED, GREEN, GREEN, COLS[1]][k], 2, f'class="led" style="animation-delay:-{k*.4:.1f}s;animation-duration:3s"') for k in range(5))
        elif n == "Knowledge":
            a += r(bx - 4, y + 36, 88, 84, "#33485e", 3) + "".join(r(bx + 1 + k % 6 * 13, y + 42 + k // 6 * 39 + k * 7 % 6, 10, 33 - k * 7 % 6, COLS[(k * 3 + k // 6) % 5], 1) for k in range(12)) + r(bx - 4, y + 76, 88, 4, "#24384d")
            a += robot(x + 60, fl - 6, col, 1.6, arm="lens", s=.8)
        else:
            a += r(bx - 2, y + 38, 84, 58, INK, 5) + r(bx + 4, y + 44, 72, 32, "#2f6ea8", 2) + r(bx + 4, y + 79, 72, 11, RED) + p(f"M{bx+8} {y+84.5}H{bx+70}", stroke=WHITE, sw=4, extra='class="tick" stroke-dasharray="14 8"') + c(bx + 40, y + 60, 10, "#7fb7e6") + p(f"M{bx+30} {y+60}H{bx+50}M{bx+40} {y+50}V{y+70}", stroke="#2f6ea8", sw=2) + p(f"M{bx+40} {y+96}V{fl-4}", stroke=INK, sw=6)
            a += robot(x + 50, fl - 6, col, 2.6, typing=True, s=.8)
    for d, dl in (("M20 147H624", 0), ("M624 147H20", 1.4)):
        a += p(d, stroke="#9be7ff", sw=5, extra=f'class="pk" pathLength="100" stroke-dasharray="6 27.333" style="animation-delay:-{dl}s"')
    card("agents.svg", "#122842", a, "Agent teams", "beyond code", ["Marketing, support, design, finance, knowledge,", "news. Agents that run a company, not just its code."], css=PK +
         ".grow{transform-box:fill-box;transform-origin:bottom;animation:grow 2.6s infinite alternate ease-in-out}@keyframes grow{0%,20%{transform:scaleY(.35)}80%,100%{transform:none}}.chat{animation:chat 5s infinite}@keyframes chat{0%{opacity:0;transform:translateY(8px)}8%,88%{opacity:1;transform:none}96%,100%{opacity:0}}.draw{animation:draw 4s infinite}@keyframes draw{0%{stroke-dashoffset:100}60%,90%{stroke-dashoffset:0}100%{stroke-dashoffset:100}}.tick{animation:tick 1.2s infinite linear}@keyframes tick{to{stroke-dashoffset:22}}")
    # News video factory: an edit that assembles itself, then goes out
    a = r(0, 0, 640, 290, "#170d1c")
    steps = ("News", "Script", "Voice", "Images", "Edit", "Post")
    a += p("M40 40H424", stroke="#4a3352", sw=5) + p("M40 40H424", stroke="#ff8a5c", sw=5, extra='class="pk" pathLength="100" stroke-dasharray="12 88"')
    for i, n in enumerate(steps):
        x = 40 + i * 76.8
        a += c(f"{x:.1f}", 40, 15, "#2a1830", 'stroke="#ff8a5c" stroke-width="3"') + c(f"{x:.1f}", 40, 7, "#ffb347", f'class="step" style="animation-delay:{i*1.1:.1f}s"') + t(x, 80, n, 19, WHITE, 700, "middle")
    a += r(18, 98, 424, 178, "#24152b", 10)
    tracks = (("Video", 108), ("Voice", 150), ("Subtitles", 192), ("Music", 234))
    clip = lambda x, y, w, col, inner="", k=0: g(r(x, y, w, 34, col, 5) + inner, cls="drop", style=f"animation-delay:{k*.35-5:.2f}s")
    for n, y in tracks:
        a += r(112, y, 320, 34, "#170d1c", 5) + t(28, y + 23, n, 18, "#d9c3df", 700)
    k = 0
    for x, w, col in ((114, 74, "#d8573f"), (191, 58, "#e2982b"), (252, 92, "#7a6bd0"), (347, 83, "#2f8fd0")):
        a += clip(x, 108, w, col, p(f"M{x+6} 138L{x+w*.35:.0f} 120L{x+w*.55:.0f} 132L{x+w*.75:.0f} 116L{x+w-5} 138Z", "#ffffff55") + c(x + 14, 118, 4, "#ffffffaa"), k); k += 1
    wave = lambda x, y, w, f: p("".join(f"M{x+6+j*5} {y+17-abs(math.sin(j*f))*11-1.5:.1f}V{y+17+abs(math.sin(j*f))*11+1.5:.1f}" for j in range(int((w - 10) / 5))), stroke="#ffffffcc", sw=2.4)
    for x, w in ((114, 150), (268, 162)):
        a += clip(x, 150, w, "#c23b6b", wave(x, 150, w, .83), k); k += 1
    for x, w in ((114, 60), (177, 84), (264, 52), (319, 111)):
        a += clip(x, 192, w, "#f2d06b", r(x + 8, 206, w - 16, 6, "#4a3a10", 3), k); k += 1
    a += clip(114, 234, 316, "#2f9e8a", wave(114, 234, 316, .37), k)
    a += g(p("M114 102V272", stroke=WHITE, sw=3) + p("M106 98H122V106L114 113L106 106Z", WHITE), cls="head")
    # the finished short
    a += r(462, 14, 156, 268, "#08040a", 22, 'stroke="#5b4463" stroke-width="3"') + '<clipPath id="ph"><rect x="470" y="22" width="140" height="252" rx="15"/></clipPath><g clip-path="url(#ph)">' + r(470, 22, 140, 252, "#2b4f86")
    for q, (c1, c2) in enumerate((("#2b4f86", "#173157"), ("#b5502f", "#5e2214"), ("#4d3f9e", "#221a55"))):
        a += g(r(470, 22, 140, 252, c1) + (c(570, 84, 26, "#ffd98a") + p("M470 190L520 120L556 166L586 134L620 190V280H470Z", c2) if q == 0 else r(486, 96, 26, 110, c2) + r(518, 66, 34, 140, c2) + r(558, 108, 38, 98, c2) + r(470, 200, 140, 80, c2) if q == 1 else c(540, 120, 44, c2) + p("M512 104L530 92L548 100L542 116L524 122L514 116ZM548 128L566 124L574 138L558 152L546 144Z", "#a99cf0") + r(470, 200, 140, 80, c2)), cls="shot", style=f"animation-delay:{q*3-14}s")
    a += r(482, 36, 62, 24, RED, 4) + t(513, 54, "NEWS", 18, WHITE, 700, "middle")
    a += "".join(g(r(540 - w / 2, 212, w, 14, "#ffe066", 4) + r(540 - v / 2, 231, v, 14, WHITE, 4), cls="cap", style=f"animation-delay:{q*1.5-4.5}s") for q, (w, v) in enumerate(((96, 70), (72, 104), (108, 56)))) + r(470, 268, 140, 6, "#ffffff44") + r(470, 268, 140, 6, "#ff5a36", 0, 'class="prog"') + "</g>"
    a += g(r(404, 176, 128, 44, GREEN, 14, f'stroke="#170d1c" stroke-width="4"') + p("M420 198L428 206L442 190", stroke=WHITE, sw=5) + t(452, 206, "Posted", 22, WHITE, 700), cls="posted")
    card("news-videos.svg", "#170d1c", a, "News video factory", "fully automated", ["Finds the news, writes the script, adds the voice,", "images, subtitles and music, then posts by itself."], soft="#e3cfe6", css=PK +
         ".drop{animation:drop 9s infinite backwards}@keyframes drop{0%{opacity:0;transform:translateY(-16px)}5%,92%{opacity:1;transform:none}98%,100%{opacity:0}}.head{transform:translateX(300px);animation:head 9s -5s infinite linear}@keyframes head{from{transform:none}92%,100%{transform:translateX(316px)}}.shot{animation:shot 9s infinite}@keyframes shot{0%{opacity:0}2%,34%{opacity:1}36%,100%{opacity:0}}.cap{animation:cap 4.5s infinite}@keyframes cap{0%{opacity:0;transform:translateY(5px)}4%,31%{opacity:1;transform:none}33%,100%{opacity:0}}.prog{transform-origin:470px 0;animation:prog 9s -5s infinite linear}@keyframes prog{from{transform:scaleX(0)}}.posted{animation:posted 9s -5s infinite;transform-box:fill-box;transform-origin:center}@keyframes posted{0%,3%{opacity:1;transform:none}6%,72%{opacity:0;transform:scale(.5)}77%{opacity:1;transform:scale(1.12)}80%,100%{opacity:1;transform:none}}.step{animation:step 6.6s infinite}@keyframes step{0%,18%{fill:#fff}26%,100%{fill:#ffb347}}")
    # Visiperf: the back end, a mesh of services behind gateways
    a = r(0, 0, 640, 290, "#081c47") + "".join(c(x, y, 1.3, "#2c55a8") for x in range(16, 640, 26) for y in range(14, 290, 26))
    hx = lambda x, y, s: "M" + "L".join(f"{x + s * math.cos(math.radians(60*k+30)):.1f} {y + s * math.sin(math.radians(60*k+30)):.1f}" for k in range(6)) + "Z"
    big = {"products": (300, 92), "invoicing": (300, 196)}
    small = [(212, 44), (212, 144), (212, 244), (386, 40), (386, 144), (386, 246), (456, 92), (456, 196), (524, 40), (524, 144), (524, 246)]
    pts = small + list(big.values())
    links = [(0, 11), (1, 11), (1, 12), (2, 12), (11, 3), (11, 4), (12, 4), (12, 5), (3, 6), (4, 6), (4, 7), (5, 7), (6, 8), (6, 9), (7, 9), (7, 10), (11, 12), (0, 1), (1, 2)]
    path = lambda q, w: p(q, stroke="#2d62d6", sw=w)
    for i, (m, n) in enumerate(links):
        d = f"M{pts[m][0]} {pts[m][1]}L{pts[n][0]} {pts[n][1]}"
        a += path(d, 3) + p(d, stroke="#9be7ff" if i % 3 else "#ffd166", sw=5, extra=f'class="pk" pathLength="100" stroke-dasharray="9 91" style="animation-delay:-{i*.37:.2f}s"')
    for y in (44, 144, 244):
        d = f"M100 {y}H212"
        a += path(d, 3) + p(d, stroke=WHITE, sw=5, extra=f'class="pk" pathLength="100" stroke-dasharray="9 91" style="animation-delay:-{y*.013:.2f}s"')
    for x, y in ((524, 40), (524, 144), (524, 246)):
        d = f"M{x} {y}H596"
        a += path(d, 3) + p(d, stroke="#7be0a8", sw=5, extra=f'class="pk" pathLength="100" stroke-dasharray="14 86" style="animation-delay:-{y*.011:.2f}s"')
        a += p(f"M578 {y-20}V{y+20}A24 8 0 0 0 626 {y+20}V{y-20}Z", "#1f5fd0") + f'<ellipse cx="602" cy="{y-20}" rx="24" ry="8" fill="#6fa3ff"/>' + p(f"M578 {y-6}A24 8 0 0 0 626 {y-6}M578 {y+8}A24 8 0 0 0 626 {y+8}", stroke="#9dc0ff", sw=2.5)
    for i, (x, y) in enumerate(small):
        a += p(hx(x, y, 24), "#12357f", COLS[[0, 4, 1, 3, 2][i % 5]], 3) + r(x - 9, y - 8, 18, 5, "#cfe0ff", 1) + r(x - 9, y + 2, 18, 5, "#cfe0ff", 1) + c(x + 6, y - 5.5, 1.8, GREEN, f'class="led" style="animation-delay:-{i*.3:.1f}s"')
    for i, (n, (x, y)) in enumerate(big.items()):
        col = ("#38c4ff", "#ffb347")[i]
        a += c(x, y, 52, "none", f'class="ring" stroke="{col}" stroke-width="2" style="animation-delay:-{i*1.2}s"') + p(hx(x, y, 53), "#0d2a6b", col, 4) + t(x, y + 6, n.capitalize(), 19, WHITE, 700, "middle") + c(x, y - 26, 5, col, 'class="led"')
    a += r(16, 14, 98, 262, "#0d2a6b", 10, 'stroke="#f6f9fc" stroke-width="3"') + t(65, 42, "Gateway", 21, WHITE, 700, "middle")
    for i in range(7):
        a += r(28, 58 + i * 29, 74, 21, "#081c47", 4) + r(35, 66 + i * 29, 18 + i * 17 % 32, 5, "#6fa3ff", 2, f'class="led" style="animation-delay:-{i*.27:.2f}s"') + c(93, 68.5 + i * 29, 3, "#7be0a8", f'class="led" style="animation-delay:-{i*.5}s"')
    card("visiperf.svg", "#0a1f4d", a, "Visiperf", "visiperf.io", link=True, lines=["Go and gRPC microservices: the products service,", "a new invoicing service and the gateways."], soft="#c3d5fb", css=PK)
    # Master's degree
    a = c(320, 130, 210, "#ffffff14") + c(320, 130, 140, "#ffffff14") + r(0, 286, 640, 160, "#22304f")
    a += g(r(150, 96, 340, 176, "#fbf6e8", 6) + r(162, 108, 316, 152, "none", 3, 'stroke="#c9a24b" stroke-width="3"') + t(320, 168, "Computer science", 28, INK, 700, "middle") + "".join(r(320 - w / 2, 184 + i * 14, w, 5, "#b9b2a0", 2) for i, w in enumerate((210, 160))) + p("M196 236C214 214 224 250 240 232S262 236 272 230", stroke="#22354d", sw=3)
           + p("M412 232L400 286L418 274L436 286L424 232Z", RED) + c(418, 224, 25, "#f2b33d") + c(418, 224, 17, "#fbd77c") + p("M409 224L416 231L428 217", stroke="#9a6a12", sw=4), cls="bob", style="animation-duration:4s")
    a += g(p("M320 14L412 50L320 86L228 50Z", INK) + p("M272 69V96C294 112 346 112 368 96V69L320 88Z", "#22354d") + p("M320 50L396 62V96", stroke="#f2b33d", sw=4) + c(396, 100, 7, "#f2b33d"), cls="bob")
    a += "".join(r(0, 0, 9, 14, COLS[i % 5] if i % 2 else "#f2b33d", 2, f'class="conf" style="--x:{24 + i * 97 % 600}px;animation-delay:-{i*.43:.2f}s"') for i in range(20))
    card("masters-degree.svg", "#5870a6", a + r(0, 286, 640, 160, "#22304f"), "Master's degree", "utbm.fr", link=True, lines=["Computer science engineering degree from UTBM,", "University of Technology, Belfort-Montbéliard."], soft="#cbd6ee",
         css=".conf{opacity:.9;animation:conf 8s infinite linear}@keyframes conf{from{transform:translate(var(--x),-20px)}to{transform:translate(calc(var(--x) + 24px),300px) rotate(540deg)}}")


def ten():
    """One engineer, then ten agents clock in, one after the other, and the counter follows."""
    jobs = ("Feature", "Bug fix", "Tests", "Review", "Release", "Design", "Docs", "Support", "Campaign", "Video")
    D = 14
    o = '<defs><clipPath id="k"><rect width="1200" height="430" rx="18"/></clipPath></defs><g clip-path="url(#k)">' + r(0, 0, 1200, 430, "#0a1524") + r(0, 0, 420, 430, "#122842")
    css = ""
    for i in range(10):
        a, b = 100 * (.4 + i * .5) / D, 100 * (.9 + i * .5) / D
        css += f"@keyframes n{i}{{0%,{a:.2f}%{{opacity:0}}{a+.01:.2f}%" + (f",100%{{opacity:1}}}}" if i == 9 else f",{b:.2f}%{{opacity:1}}{b+.01:.2f}%,100%{{opacity:0}}}}")
        css += f"@keyframes a{i}{{0%,{a:.2f}%{{opacity:.13;transform:translateY(10px)}}{a+3:.2f}%,98%{{opacity:1;transform:none}}100%{{opacity:.13}}}}"
        o += g(t(210, 196, f"{i+1}x", 170, "#ffc861", 700, "middle"), style=f"opacity:{int(i == 9)};animation:n{i} {D}s -8s infinite")
        x, y = 512 + i % 5 * 148, 146 + i // 5 * 194
        col = COLS[i % 5]
        k = r(x - 66, y - 118, 132, 172, "#dfe8f0", 10) + r(x - 66, y - 118, 132, 34, col, 10) + r(x - 66, y - 98, 132, 14, col) + t(x, y - 93, jobs[i], 24, WHITE, 700, "middle")
        k += g(desk(0, 0, col, i * .7 + .2), f"translate({x-15} {y+48}) scale(1.28)")
        o += g(k, style=f"animation:a{i} {D}s -8s infinite")
    o += t(210, 262, "engineer", 58, WHITE, 700, "middle") + t(210, 322, "One of me. A system of", 27, "#b9cfe4", 500, "middle") + t(210, 356, "agents I built myself.", 27, "#b9cfe4", 500, "middle")
    svg("10x.svg", 1200, 430, o + "</g>", "10x engineer", "A counter climbs from 1x to 10x while ten AI agents start work side by side: " + ", ".join(jobs).lower() + ".", css)


OUT.mkdir(exist_ok=True)
for old in OUT.glob("*.svg"):
    old.unlink()
hero(True); hero(False); ten(); cards()
