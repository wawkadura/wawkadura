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


def robot(x, y, col, delay=0.0, look=0, typing=False, extra="", s=.92):
    """An agent in a suit, seen from the front; (x, y) is the middle of its waist."""
    b = p("M-25 0V-22C-25 -34 -17 -38 -8 -39H8C17 -38 25 -34 25 -22V0Z", SUIT) + p("M-9 -39L0 -14L9 -39Z", WHITE)
    b += p("M-3 -36H3L2 -31L4 -17L0 -11L-4 -17L-2 -31Z", col) + p("M9 -39L0 -14L14 -25Z M-9 -39L0 -14L-14 -25Z", "#34506f")
    b += r(-5, -45, 10, 8, "#8296ab")
    head = r(-25, -82, 50, 39, "#e9eff5", 13) + p("M12 -82a13 13 0 0 1 13 13v13a13 13 0 0 1 -13 13z", "#0f1b2a1f")
    head += r(-19, -73, 38, 21, INK, 9) + r(-29, -69, 5, 14, col, 2) + r(24, -69, 5, 14, col, 2)
    head += g(c(-8 + look, -62.5, 3.8, "#9be7ff") + c(8 + look, -62.5, 3.8, "#9be7ff"), cls="blink", style=f"animation-delay:{delay}s")
    arms = ""
    if typing:
        for sgn, dl in ((-1, 0), (1, .25)):
            arms += g(p(f"M{sgn*22} -24C{sgn*35} -18 {sgn*31} -4 {sgn*17} -3", stroke=SUIT, sw=10), cls="type", style=f"animation-delay:{-delay-dl}s")
    return g(b + g(head, cls="bob", style=f"animation-delay:{-delay}s") + arms + extra, f"translate({x} {y}) scale({s})")


# ---------- hero ----------
CODERS = [558, 684, 810, 936, 1062]
COLS = ["#2f8fd0", "#e2982b", "#d8573f", "#7a6bd0", "#2f9e8a"]
APPS = {"golfn": (118, 520), "tamafit": (330, 610)}


def journey(i, desk, bounced, app, T=30.0):
    """Keyframes for one ticket's trip through the building."""
    down = [(desk, 520), (desk, 612), (594, 612), (594, 648)]
    legs = [[(738, 262), (738, 338), (966, 338), (966, 466), (desk, 466), (desk, 520)], down]
    if bounced:
        legs += [down[::-1], down]
    legs.append([(594, 648), (594, 690), (900, 690), (900, 662)])
    legs.append([(900, 662), (900, 722), (440, 722)])
    speed, now = 270, .8
    pts, marks = [(0, legs[0][0]), (.8, legs[0][0])], []
    for leg in legs:
        for a, b in zip(leg, leg[1:]):
            now += math.dist(a, b) / speed
            pts.append((now, b))
        marks.append(now)
        now += 1.7 if leg is not legs[-1] else 0
        pts.append((now, leg[-1]))
    end = now + 1.5
    pts.append((end, APPS[app]))
    assert end + .4 < T, (i, end)
    pc = lambda s: f"{100 * s / T:.2f}%"
    ex, ey = APPS[app]
    css = f"@keyframes m{i}{{" + "".join(f"{pc(s)}{{transform:translate({x}px,{y}px)}}" for s, (x, y) in pts) + f"100%{{transform:translate({ex}px,{ey}px)}}}}"
    css += f"@keyframes o{i}{{0%{{opacity:0}}{pc(.5)}{{opacity:1}}{pc(end-.2)}{{opacity:1}}{pc(end+.2)},100%{{opacity:0}}}}"
    if bounced:
        css += f"@keyframes b{i}{{0%,{pc(marks[1]+.9)}{{opacity:0}}{pc(marks[1]+1)},{pc(marks[2]+1.1)}{{opacity:1}}{pc(marks[2]+1.2)},100%{{opacity:0}}}}"
    ok = marks[-2] + .9
    css += f"@keyframes s{i}{{0%,{pc(ok)}{{opacity:0}}{pc(ok+.1)},100%{{opacity:1}}}}"
    A = lambda n: f"animation:{n}{i} {T}s {-i * T / 4}s infinite linear"
    face = lambda col, mark: r(-18, -12, 36, 24, col, 4, f'stroke="{INK}" stroke-width="2"') + p(mark, stroke=WHITE, sw=4)
    k = r(-18, -12, 36, 24, "#fff", 4, f'stroke="{INK}" stroke-width="2"') + r(-18, -12, 9, 24, COLS[CODERS.index(desk)], 3) + p("M-3 -4H12M-3 4H7", stroke="#8a9bad", sw=3)
    if bounced:
        k += g(face(RED, "M-6 -6L6 6M6 -6L-6 6"), style=A("b") + ";opacity:0")
    k += g(face(GREEN, "M-7 0L-2 5L8 -6"), style=A("s") + ";opacity:0")
    return g(g(k, style=A("o")), cls="ticket", style=A("m")), css


def walid():
    """Walid in a suit, hands on the console. Origin: middle of the desk edge."""
    skin, shade, hair, suit, lapel = "#d6a07a", "#b9805b", "#1a1614", "#121d2c", "#22354d"
    o = p("M-60 4L-66 -56C-66 -78 -46 -86 -20 -93H20C46 -86 66 -78 66 -56L60 4Z", suit)
    o += p("M-17 -96L0 -34L17 -96Z", WHITE) + p("M-6 -86H6L3.5 -77L8 -44L0 -32L-8 -44L-3.5 -77Z", RED)
    o += p("M-19 -95L-34 -74L-24 -66L-29 -58L0 -20V-34Z M19 -95L34 -74L24 -66L29 -58L0 -20V-34Z", lapel)
    o += p("M34 -52L46 -55L47 -47L36 -45Z", WHITE)
    o += p("M-13 -116V-95L0 -80L13 -95V-116Z", shade) + p("M-18 -98L-13 -101L0 -80L-10 -74ZM18 -98L13 -101L0 -80L10 -74Z", WHITE)
    # head
    o += c(-27, -137, 6, shade) + c(27, -137, 6, shade)
    o += p("M-26 -150C-26 -172 26 -172 26 -150V-132C26 -112 13 -102 0 -102C-13 -102 -26 -112 -26 -132Z", skin)
    o += p("M-27 -138C-32 -166 -22 -180 2 -180C26 -180 32 -164 27 -138L24 -150C22 -158 18 -161 10 -161C0 -160 -12 -163 -18 -158C-22 -155 -24 -150 -24 -146Z", hair)
    o += p("M-26 -139V-131C-26 -111 -13 -100 0 -100C13 -100 26 -111 26 -131V-139C24 -130 21 -124 15 -123C8 -127 -8 -127 -15 -123C-21 -124 -24 -130 -26 -139Z", hair)
    o += p("M-9 -119C-4 -116 4 -116 9 -119C7 -112 -7 -112 -9 -119Z", "#c98370")
    o += p("M0 -140L-3 -130H3", stroke=shade, sw=2.4)
    o += p("M-19 -150H-7M7 -150H19", stroke=hair, sw=3.6)
    o += g(c(-12, -141, 2.6, INK) + c(12, -141, 2.6, INK), cls="blink")
    o += c(-12, -141, 9, "#ffffff2e", f'stroke="{INK}" stroke-width="2.4"') + c(12, -141, 9, "#ffffff2e", f'stroke="{INK}" stroke-width="2.4"') + p("M-3 -142C-1 -144 1 -144 3 -142M-21 -142L-26 -144M21 -142L26 -144", stroke=INK, sw=2.4)
    # arms
    for k in (-1, 1):
        o += p(f"M{k*57} -58C{k*76} -30 {k*74} -8 {k*46} -5", stroke=suit, sw=23) + p(f"M{k*47} -8V-1", stroke=WHITE, sw=15) + p(f"M{k*36} -4H{k*24}", stroke=skin, sw=13)
    return o


def screen(x, y, w, h, inner=""):
    return r(x, y, w, h, INK, 6) + r(x + 4, y + 4, w - 8, h - 8, "#17324a", 3) + inner


def skyline(col, win, items, seed):
    o = ""
    for n, (x, top, w) in enumerate(items):
        o += r(x, top, w, 900 - top, col)
        for j, wy in enumerate(range(top + 16, 850, 22)):
            for k, wx in enumerate(range(x + 10, x + w - 12, 18)):
                if (n * 7 + j * 5 + k * 3 + seed) % 4 == 0:
                    o += r(wx, wy, 9, 11, win)
    return o


def hero(night):
    if night:
        sky, low, far, near, win1, win2, ground, txt, sub = "#0a1524", "#2f5478", "#1c3654", "#13263c", "#3f668c", "#f3cf7a", "#0b1625", WHITE, "#b9cfe4"
    else:
        sky, low, far, near, win1, win2, ground, txt, sub = "#8dbbe0", "#eef4f8", "#b4cde1", "#7d9dba", "#cfe0ed", "#d9e8f3", "#4f6b85", INK, "#294059"
    o = f'<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{low}"/></linearGradient><linearGradient id="w" x2="0" y2="1"><stop stop-color="#4d7398"/><stop offset="1" stop-color="#a9c6de"/></linearGradient><linearGradient id="q" x2="1"><stop stop-color="#45617d"/><stop offset="1" stop-color="#2c435b"/></linearGradient><clipPath id="f"><rect width="1200" height="900" rx="18"/></clipPath></defs><g clip-path="url(#f)">' + r(0, 0, 1200, 900, "url(#s)")
    if night:
        for i in range(34):
            x, y = (i * 263) % 1190 + 5, (i * 67) % 330 + 10
            if not (x < 440 and y < 260):
                o += c(x, y, 1 + i % 3 * .5, WHITE, f'class="led" style="animation-duration:{3+i%5}s;animation-delay:-{i%7}s" opacity=".7"')
    o += skyline(far, win1, ((-10, 470, 90), (92, 400, 70), (176, 440, 84), (270, 360, 74), (352, 420, 92), (1120, 380, 90)), 1)
    o += skyline(near, win2, ((24, 600, 188), (232, 690, 200), (1160, 560, 60)), 2)
    o += r(0, 850, 1200, 50, ground)
    o += t(52, 104, "El Walid", 78, txt, 700) + t(52, 180, "Kadura", 78, txt, 700)
    for i, s in enumerate(("I run engineering like a company.", "The staff are AI agents.")):
        o += t(54, 230 + i * 33, s, 26, sub, 500)

    # billboards: where approved work ships
    for (x, y, w, h, bg, name), art in (((24, 450, 188, 140, "#101512", "GolfN"), "g"), ((232, 540, 196, 140, "#6d3fe0", "Tamafit"), "t")):
        o += r(x + 30, y + h, 8, 14, INK) + r(x + w - 38, y + h, 8, 14, INK) + r(x, y, w, h, INK, 6) + r(x + 5, y + 5, w - 10, h - 10, bg, 3)
        o += t(x + 18, y + 40, name, 28, WHITE, 700)
        if art == "g":
            o += p(f"M{x+5} {y+112}C{x+60} {y+86} {x+130} {y+98} {x+w-5} {y+84}V{y+h-5}H{x+5}Z", "#2f9e6a") + p(f"M{x+142} {y+106}V{y+48}", stroke=WHITE, sw=4) + p(f"M{x+142} {y+48}L{x+172} {y+59}L{x+142} {y+70}Z", RED) + c(x + 96, y + 112, 7, WHITE)
        else:
            o += p(f"M{x+62} {y+94}H{x+136}", stroke=WHITE, sw=9)
            for q, hh in ((52, 46), (38, 30), (144, 46), (158, 30)):
                o += r(x + q - 6, y + 94 - hh / 2, 12, hh, WHITE, 4)

    # tower
    o += p("M470 850V70H1150V850Z", "url(#q)") + r(458, 58, 704, 16, "#1c2e42", 3) + r(560, 36, 500, 22, "#2c435b", 3)
    o += p("M1090 36V-4", stroke="#1c2e42", sw=5) + c(1090, 8, 5, RED, 'class="led"')
    rooms = ((490, 92, 632, 200, "url(#w)"), (490, 308, 304, 128, "#d5e1ec"), (806, 308, 316, 128, "#bccfdf"), (490, 452, 632, 134, "#e8eff5"),
             (490, 598, 304, 112, "#d5e1ec"), (806, 598, 316, 112, "#c9d9e6"), (490, 738, 632, 104, "#152a40"))
    for x, y, w, h, f in rooms:
        o += r(x, y, w, h, f) + r(x, y + h - 6, w, 6, "#0f1b2a30")
    # control room
    for x, h in ((640, 60), (676, 92), (716, 70), (890, 84), (926, 54), (958, 76)):
        o += r(x, 262 - h, 30, h + 30, "#ffffff30")
    o += p("M620 92V292M1000 92V292", stroke="#ffffff55", sw=4)
    o += screen(502, 122, 126, 76) + screen(502, 206, 126, 56) + screen(984, 122, 126, 76) + screen(984, 206, 126, 56)
    for i, w in enumerate((84, 58, 96)):
        o += r(514, 136 + i * 18, 102, 8, "#2b4a66", 4) + r(514, 136 + i * 18, w, 8, COLS[i], 4)
    for i in range(5):
        o += c(522 + i * 21, 234, 7, GREEN if i != 3 else "#e2982b", f'class="led" style="animation-delay:-{i*.3}s;animation-duration:{2+i*.4}s"')
    o += p("M996 182L1016 168L1034 174L1056 150L1076 158L1098 136", stroke="#9be7ff", sw=4)
    for i, h in enumerate((14, 24, 18, 32, 26)):
        o += r(998 + i * 21, 252 - h, 13, h, "#4fb3e8", 2)
    # tubes
    tube = lambda d: p(d, stroke="#5b7891", sw=32) + p(d, stroke="#f3f8fc", sw=27)
    r1 = "M738 262V338H966V466M558 466H1062" + "".join(f"M{x} 466V500" for x in CODERS)
    r2 = "".join(f"M{x} 570V612" for x in CODERS) + "M1062 612H558M594 612V646"
    o += f'<g opacity=".8">{tube(r1)}{tube(r2)}{tube("M594 690H900V662M900 690V722H452")}</g>'
    tickets, css = zip(*(journey(i, CODERS[d], b, a) for i, (d, b, a) in enumerate(((1, False, "golfn"), (3, True, "tamafit"), (0, False, "tamafit"), (4, False, "golfn")))))
    o += "".join(tickets)
    # Walid and his console
    o += g(walid(), "translate(810 268)")
    o += p("M664 268H956L980 292H640Z", "#1c2e42") + r(656, 262, 308, 9, "#0f1b2a", 3)
    for i in range(9):
        o += r(700 + i * 25, 276, 15, 7, [COLS[0], "#4a6580", GREEN][i % 3], 2, f'class="led" style="animation-delay:-{i*.41}s;animation-duration:{2+i%3}s"')
    o += t(502, 113, "Control room", 17, WHITE, 700)
    # PM
    o += r(502, 336, 130, 88, "#fff", 4) + p("M545 342V418M589 342V418", stroke="#d3dde6", sw=2)
    for x, y, k in ((507, 344, 0), (507, 362, 1), (507, 380, 2), (551, 344, 3), (551, 362, 4), (595, 344, 0), (595, 362, 3), (595, 380, 1)):
        o += r(x, y, 32, 13, COLS[k], 2)
    o += robot(682, 432, COLS[0], 1.1, -3, extra=p("M-22 -26C-38 -28 -44 -36 -50 -44", stroke=SUIT, sw=10))
    o += t(502, 328, "Project manager", 17, INK, 700)
    # dispatch
    o += r(908, 366, 204, 64, INK, 6)
    for i in range(5):
        o += r(915 + i * 39, 374, 34, 48, "#22354d", 3) + r(920 + i * 39, 381, 24, 5, "#4a6580", 2) + r(920 + i * 39, 391, 24, 5, "#4a6580", 2) + c(925 + i * 39, 410, 5, COLS[i], f'class="led" style="animation-delay:-{i*.37}s"')
    o += robot(832, 432, COLS[1], .4, 4, s=.84) + robot(881, 432, COLS[2], 1.9, 4, s=.84)
    o += t(1112, 328, "Dispatchers", 17, INK, 700, "end") + t(1112, 350, "five tickets at once", 15, INK, 500, "end")
    # coders
    for i, x in enumerate(CODERS):
        o += robot(x, 572, COLS[i], i * .7, typing=True) + r(x - 46, 564, 92, 7, "#5b7891", 2) + r(x - 40, 571, 5, 11, "#5b7891") + r(x + 35, 571, 5, 11, "#5b7891")
        o += r(x - 20, 540, 40, 24, INK, 3) + c(x, 552, 3.5, COLS[i], f'class="led" style="animation-delay:-{i*.5}s"')
    o += t(1112, 470, "Coders", 17, INK, 700, "end")
    # testers
    o += r(550, 644, 88, 62, "#3b526a", 5) + r(562, 658, 64, 28, INK, 4) + p("M568 672H580L585 664L592 680L597 672H620", stroke="#7be0a8", sw=3)
    lens = p("M-22 -26C-36 -24 -42 -32 -46 -40", stroke=SUIT, sw=10) + p("M-46 -40L-52 -52", stroke=INK, sw=6) + c(-57, -64, 13, "#ffffff77", f'stroke="{INK}" stroke-width="5"')
    o += robot(706, 706, COLS[4], 2.2, -4, extra=lens) + robot(764, 706, COLS[1], .6, -4)
    o += t(502, 640, "Testers", 17, INK, 700)
    # reviewers
    o += robot(1006, 706, COLS[3], 1.6, -4, extra=p("M-22 -26C-36 -22 -44 -22 -54 -26", stroke=SUIT, sw=10)) + robot(1078, 706, COLS[0], .3, -4)
    o += r(858, 650, 88, 48, INK, 5) + r(862, 654, 80, 40, "#fff", 2) + r(882, 698, 40, 8, "#3b526a", 2)
    for i, (w, col) in enumerate(((44, "#b7c4d0"), (60, "#e79a8d"), (54, "#7cc9a3"), (36, "#7cc9a3"))):
        o += r(870, 660 + i * 8, w, 4, col, 2)
    o += t(818, 644, "Reviewers", 17, INK, 700)
    # memory
    o += t(502, 764, "Memory", 17, WHITE, 700) + t(502, 784, "every agent", 15, "#b9cfe4") + t(502, 802, "reads and writes", 15, "#b9cfe4")
    for n in range(8):
        x = 634 + n * 60
        o += r(x, 750, 52, 86, "#0d1c2d", 4)
        for j in range(5):
            o += r(x + 6, 757 + j * 15, 40, 10, "#24425f", 2) + r(x + 9, 760 + j * 15, 10 + (n * 5 + j * 7) % 20, 4, ["#4fb3e8", "#7be0a8", "#e2982b"][(n + j) % 3], 2, f'class="led" style="animation-delay:-{(n*3+j*5)%8*.3}s;animation-duration:{2+(n+j)%4}s"')
    o += p("M1136 790V180", stroke="#9be7ff", sw=4, extra='class="feed" stroke-dasharray="2 14"') + p("M1122 790H1136M1122 660H1136M1122 520H1136M1122 390H1136M1122 180H1136", stroke="#9be7ff", sw=4)
    o += p("M432 722H470", stroke="none")
    o += "</g>"
    svg(f"hq-{'night' if night else 'day'}.svg", 1200, 900, o, "El Walid Kadura: I run engineering like a company, and the staff are AI agents",
        "Cutaway of an office tower. Walid, in a suit, runs the control room on the top floor. Tickets go to a project manager agent, a dispatcher, five coders, a tester that can send work back, and a reviewer, then ship to the GolfN and Tamafit apps. A memory floor feeds every agent.",
        "".join(css) + ".feed{animation:feed 1s infinite linear}@keyframes feed{to{stroke-dashoffset:-16}}")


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
    a += p(cable, stroke="#8e2a1c", sw=6) + p(cable, stroke="#fff3c4", sw=5, extra='class="fib" stroke-dasharray="26 154"') + r(0, 286, 640, 160, "#13263c") + p("M40 262H120M200 270H330M400 260H470M540 272H600", stroke="#ffffff66", sw=3)
    card("the-spider.svg", "#f0a368", a, "The Spider", "San Francisco", ["Full-stack engineer. Built HexMAP features to", "plan fibre networks across the United States."], css="@keyframes fib{to{stroke-dashoffset:-180}}.fib{animation:fib 2.4s infinite linear}")
    # Visiperf: services exchanging messages
    boxes = ((42, 52, "Products", COLS[0]), (42, 186, "Invoicing", COLS[1]), (258, 119, "Gateway", WHITE), (474, 52, "App", COLS[4]), (474, 186, "App", COLS[4]))
    wires = ("M166 87C220 87 210 154 258 154", "M166 221C220 221 210 154 258 154", "M382 154C430 154 420 87 474 87", "M382 154C430 154 420 221 474 221")
    a = "".join(p(w, stroke="#5d8df0", sw=6) + p(w, stroke=WHITE, sw=7, extra=f'class="pk" pathLength="100" stroke-dasharray="7 93" style="animation-delay:-{i*.7}s"') for i, w in enumerate(wires))
    for x, y, n, col in boxes:
        a += r(x, y, 124, 70, "#0a2a66", 12, f'stroke="{col}" stroke-width="3"') + c(x + 16, y + 14, 4.5, col, 'class="led"') + t(x + 62, y + 47, n, 23, WHITE, 700, "middle")
    a += r(0, 286, 640, 160, "#0a2150")
    card("visiperf.svg", "#1450c8", a, "Visiperf", "2020 to 2023", ["Full-stack developer. Built the products service,", "a new invoicing service and the gateways."], soft="#c3d5fb", css="@keyframes pk{from{stroke-dashoffset:7}to{stroke-dashoffset:-93}}.pk{animation:pk 2.8s infinite linear}")
    # G-SCOP: a robot arm and its reward curve
    a = r(330, 40, 270, 206, "#0c2b2b", 12) + "".join(p(f"M350 {y}H580", stroke="#1f4a48", sw=2) for y in (84, 128, 172)) + p("M352 222H582M352 222V60", stroke="#6fa8a2", sw=3)
    a += p("M356 214L376 206L390 212L410 188L426 196L446 150L462 160L484 112L502 118L526 86L546 90L578 74", stroke="#7be0a8", sw=5, extra='class="lrn" pathLength="100" stroke-dasharray="100"') + t(364, 72, "reward", 19, "#a9d3cd")
    a += r(60, 262, 230, 24, "#0c2b2b", 4) + p("M96 262L104 226H156L164 262Z", "#e2982b")
    arm = p("M130 228L122 142", stroke="#f2b33d", sw=24) + c(130, 228, 15, INK) + c(122, 142, 14, INK) + g(p("M122 142L208 112", stroke="#f2b33d", sw=19) + c(208, 112, 10, INK) + p("M208 112V142M194 158V142H222V158", stroke="#dfe9ea", sw=7), cls="arm")
    a += arm + r(192, 236, 32, 26, COLS[2], 4) + r(236, 236, 32, 26, COLS[0], 4) + r(0, 286, 640, 160, "#0f3a3a")
    card("g-scop.svg", "#1c5c5a", a, "G-SCOP lab", "Summer 2020", ["AI developer. Trained reinforcement learning", "models for industry, in TensorFlow."], soft="#bfe0d8", css="@keyframes lrn{0%{stroke-dashoffset:100}70%,100%{stroke-dashoffset:0}}.lrn{animation:lrn 6s infinite}@keyframes arm{to{transform:rotate(17deg)}}.arm{transform-origin:122px 142px;animation:arm 2.2s infinite alternate ease-in-out}")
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
