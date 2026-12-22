"""Draws every picture of the profile README. Run: pip install uharfbuzz && python3 studio/build.py

Text is converted to outlines, so the pictures need no font on the reader's side.
All motion is CSS and stops under prefers-reduced-motion.
"""
import math, pathlib
import uharfbuzz as hb

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
FONTS = {w: hb.Font(hb.Face((HERE / f"familjen-{w}.ttf").read_bytes())) for w in (500, 700)}
INK, CREAM, BRICK, MUSTARD, TEAL, PINK, PALE = "#1b2430", "#fff4e0", "#d2492f", "#f2b33d", "#2b8c88", "#f3a9a0", "#bfe0d8"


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


def robot(x, y, col, hat="", delay=0.0, look=0, typing=True):
    """A robot seen from the front; (x, y) is the middle of its waist."""
    shade = "#1b243026"
    b = r(-21, -36, 42, 40, col, 10) + p("M8 -36h3a10 10 0 0 1 10 10v20a10 10 0 0 1 -10 10h-3z", shade)
    b += r(-6, -42, 12, 8, "#56616d")
    head = r(-25, -80, 50, 40, col, 13) + p("M12 -80a13 13 0 0 1 13 13v14a13 13 0 0 1 -13 13z", shade)
    head += r(-18, -71, 36, 21, INK, 9)
    head += g(c(-8 + look, -60.5, 4, CREAM) + c(8 + look, -60.5, 4, CREAM), cls="blink", style=f"animation-delay:{delay}s")
    if hat == "headset":
        head += p("M-27 -60C-29 -96 29 -96 27 -60", stroke=INK, sw=5) + r(-32, -68, 9, 18, INK, 4) + r(23, -68, 9, 18, INK, 4) + p("M-27 -52C-26 -42 -16 -40 -10 -42", stroke=INK, sw=3)
    elif hat == "visor":
        head += p("M-27 -74C-22 -92 22 -92 27 -74L38 -70H-27Z", BRICK)
    elif hat == "lens":
        head += p("M0 -80V-92", stroke="#56616d", sw=4) + c(0, -95, 5, BRICK)
    else:
        head += p(f"M0 -80V-90", stroke="#56616d", sw=3) + c(0, -92, 4, MUSTARD)
    arms = ""
    if typing:
        for sgn, dl in ((-1, 0), (1, .25)):
            arms += g(p(f"M{sgn*21} -26C{sgn*36} -20 {sgn*32} -4 {sgn*16} -3", stroke=col, sw=9), cls="type", style=f"animation-delay:{-delay-dl}s")
    return g(b + g(head, cls="bob", style=f"animation-delay:{-delay}s") + arms, f"translate({x} {y})")


# ---------- hero ----------
CODERS = [562, 681, 800, 919, 1038]
COLS = [TEAL, MUSTARD, "#e8765c", "#6f9fb8", "#8fb573"]


def journey(i, desk, bounced, T=27.0):
    """Keyframes for one ticket's trip through the building."""
    legs = [[(764, 140), (764, 262), (980, 262), (980, 402), (desk, 402), (desk, 446)]]
    down = [(desk, 446), (desk, 560), (668, 560), (668, 612)]
    legs.append(down)
    if bounced:
        legs += [down[::-1], down]
    legs.append([(668, 612), (668, 640), (412, 640)])
    pts, now = [(0, legs[0][0])], .8
    marks, speed = [], 235
    pts.append((now, legs[0][0]))
    for leg in legs:
        for a, b in zip(leg, leg[1:]):
            now += math.dist(a, b) / speed
            pts.append((now, b))
        marks.append(now)
        now += 2.0
        pts.append((now, leg[-1]))
    fly = now
    pts += [(fly + .9, (430, 470)), (fly + 2.6, (-60, 330))]
    assert pts[-1][0] < T, (i, pts[-1])
    pc = lambda s: f"{100 * s / T:.2f}%"
    css = f"@keyframes m{i}{{" + "".join(f"{pc(s)}{{transform:translate({x}px,{y}px)}}" for s, (x, y) in pts) + f"100%{{transform:translate(-60px,330px)}}}}"
    css += f"@keyframes o{i}{{0%{{opacity:0}}{pc(.5)}{{opacity:1}}{pc(fly+2.3)}{{opacity:1}}{pc(fly+2.6)},100%{{opacity:0}}}}"
    if bounced:
        css += f"@keyframes b{i}{{0%,{pc(marks[1]+1)}{{opacity:0}}{pc(marks[1]+1.1)},{pc(marks[2]+1.4)}{{opacity:1}}{pc(marks[2]+1.5)},100%{{opacity:0}}}}"
    css += f"@keyframes s{i}{{0%,{pc(fly-1)}{{opacity:0}}{pc(fly-.9)},100%{{opacity:1}}}}"
    delay = -i * T / 3
    A = lambda n, e="linear": f"animation:{n}{i} {T}s {delay}s infinite {e}"
    card = r(-19, -13, 38, 26, "#fffdf7", 4, f'stroke="{INK}" stroke-width="2"') + r(-19, -13, 9, 26, COLS[CODERS.index(desk)], 3) + p("M-4 -4H12M-4 4H7", stroke="#8a94a0", sw=3)
    if bounced:
        card += g(r(-19, -13, 38, 26, BRICK, 4, f'stroke="{INK}" stroke-width="2"') + p("M-6 -6L6 6M6 -6L-6 6", stroke=CREAM, sw=4), style=A("b") + ";opacity:0")
    card += g(r(-19, -13, 38, 26, "#3f9c6d", 4, f'stroke="{INK}" stroke-width="2"') + p("M-7 0L-2 5L8 -6", stroke=CREAM, sw=4), style=A("s") + ";opacity:0")
    return g(g(card, style=A("o")), cls="ticket", style=A("m")), css


def person():
    """Walid in a deckchair, phone in hand. Origin: seat of the chair."""
    skin, dark = "#d9a077", "#a86f4b"
    o = p("M-88 48L22 -20M-40 48L-84 -58M36 48L-28 6", stroke="#8a4b2a", sw=8)
    o += p("M-88 -66C-60 -20 -40 0 0 0L44 -12L48 0C20 16 -36 22 -60 0C-78 -18 -92 -44 -98 -62Z", MUSTARD)
    o += p("M4 -10C40 -30 60 -20 74 8L92 44", stroke="#34506e", sw=20) + p("M84 48H112", stroke=CREAM, sw=13)
    o += p("M-70 -62C-46 -84 -22 -70 -12 -42L8 -16C4 4 -26 8 -42 -4Z", INK)
    o += p("M-52 -80L-46 -62", stroke=dark, sw=16)
    o += p("M-76 -116C-78 -88 -62 -76 -48 -76C-32 -76 -24 -90 -26 -114Z", skin)
    o += p("M-46 -76C-32 -76 -26 -84 -26 -96L-34 -88L-44 -88Z", INK)
    o += p("M-42 -95H-28", stroke=INK, sw=4)
    o += p("M-79 -108C-82 -140 -28 -146 -24 -112Z", BRICK) + p("M-77 -112L-94 -104", stroke=BRICK, sw=9)
    o += p("M-78 -102V-86M-71 -100V-82", stroke=INK, sw=6)
    o += c(-46, -105, 8, "#ffffff66", f'stroke="{INK}" stroke-width="3"') + c(-29, -105, 6.5, "#ffffff66", f'stroke="{INK}" stroke-width="3"')
    o += p("M-46 -48C-34 -22 -10 -26 14 -46", stroke=INK, sw=14) + c(18, -50, 8, skin)
    o += g(r(14, -78, 20, 36, INK, 4) + r(17, -74, 14, 28, PALE, 2), "rotate(14 24 -60)")
    return o


def tree(x, y, s, leaf, dark):
    return g(p("M-7 0L-4 -90H5L9 0Z", "#7a4528") + c(0, -120, 52, leaf) + c(-36, -88, 34, leaf) + c(38, -90, 36, leaf) + p("M52 -120A52 52 0 0 1 8 -69A36 36 0 0 0 74 -90A36 36 0 0 0 52 -122Z", dark), f"translate({x} {y}) scale({s})")


def hero(night):
    if night:
        sky, low, h1, h2, ground, path, txt, sub, leaf, leafd = "#0f3440", "#2c6f70", "#1f5a5e", "#17474d", "#123a3c", "#1d5150", CREAM, "#bfe0d8", "#236458", "#18493f"
    else:
        sky, low, h1, h2, ground, path, txt, sub, leaf, leafd = "#a9dcd8", "#fbe9c6", "#93c9b8", "#6fb49f", "#4f9a80", "#7dbb9f", INK, "#2f4a55", "#3f9271", "#2f7459"
    o = f'<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="f"><rect width="1200" height="780" rx="18"/></clipPath></defs><g clip-path="url(#f)">' + r(0, 0, 1200, 780, "url(#s)")
    if night:
        for i in range(46):
            if (i * 263) % 1190 < 420 and (i * 97) % 400 < 270:
                continue
            o += c((i * 263) % 1190 + 5, (i * 97) % 400 + 12, 1 + i % 3 * .6, CREAM, f'class="led" style="animation-duration:{3+i%5}s;animation-delay:-{i%7}s" opacity=".8"')
        o += c(560, 112, 44, "#fbe9c6") + c(578, 100, 38, sky)
    else:
        o += c(560, 112, 46, "#f6b73c")
        for cx, cy, s in ((1080, 96, 1), (420, 330, .8)):
            o += g(g(p("M-60 14C-60 -8 -34 -12 -28 -8C-20 -34 20 -34 26 -10C52 -16 62 4 58 14Z", "#ffffffcc"), cls="bob"), f"translate({cx} {cy}) scale({s})")
    o += p("M0 560C140 470 300 500 420 560S800 480 1200 540V780H0Z", h1) + p("M0 630C200 560 340 600 520 640S960 600 1200 620V780H0Z", h2) + r(0, 706, 1200, 74, ground)
    o += tree(92, 712, 1.35, leaf, leafd) + tree(1176, 712, .9, leaf, leafd)
    o += t(56, 102, "El Walid", 76, txt, 700) + t(56, 176, "Kadura", 76, txt, 700)
    for i, s in enumerate(("I run a software studio", "where the staff are agents.")):
        o += t(58, 226 + i * 34, s, 28, sub, 500)

    # building
    wall, wall2, slab = BRICK, "#a93522", "#7f2718"
    o += p("M484 706L484 214H648V74H1012V214H1152V706Z", wall) + p("M1128 214H1152V706H1128Z", wall2) + p("M990 74H1012V214H990Z", wall2)
    o += r(636, 64, 388, 16, slab, 3) + r(474, 206, 176, 16, slab, 3) + r(1010, 206, 152, 16, slab, 3)
    o += p("M940 64V20M924 34H956M930 24H950", stroke=slab, sw=5) + c(940, 18, 5, MUSTARD, 'class="led"')
    # rooms
    o += r(664, 92, 332, 112, PINK) + r(500, 230, 312, 128, "#f8dca0") + r(824, 230, 312, 128, PALE)
    o += r(500, 374, 636, 144, CREAM) + r(500, 534, 404, 172, "#cfe3ea") + r(916, 534, 220, 172, "#f2c08d")
    for x, y, w in ((664, 196, 332), (500, 350, 312), (824, 350, 312), (500, 510, 636), (500, 698, 404), (916, 698, 220)):
        o += r(x, y, w, 8, "#1b243030")
    # V, top floor
    o += r(690, 112, 40, 52, "#ffffff55", 3) + p("M710 112V164M690 138H730", stroke="#ffffffaa", sw=3)
    for i in range(3):
        o += c(834, 128, 24 + i * 3, "none", f'stroke="{BRICK}" stroke-width="3" class="ring" style="animation-delay:-{i*.8}s"')
    o += robot(834, 186, CREAM, "headset", .3, typing=False) + r(792, 172, 90, 8, "#8a4b2a", 2) + r(798, 180, 7, 18, "#8a4b2a") + r(870, 180, 7, 18, "#8a4b2a")
    o += t(984, 118, "V", 24, INK, 700, "end") + t(984, 138, "takes the brief", 15, INK, 500, "end")
    # PM
    o += r(514, 262, 132, 84, "#fffdf7", 4) + p("M558 268V340M602 268V340", stroke="#d8d2c2", sw=2)
    for i, (x, y, k) in enumerate(((520, 272, 0), (520, 290, 1), (520, 308, 2), (564, 272, 3), (564, 290, 4), (608, 272, 0), (608, 290, 3), (608, 308, 1))):
        o += r(x, y, 32, 13, COLS[k], 2)
    o += robot(702, 352, "#6f9fb8", "visor", 1.1, -3, typing=False) + p("M684 324C670 322 660 314 652 306", stroke="#6f9fb8", sw=9)
    o += t(514, 252, "The PM", 18, INK, 700) + t(580, 252, "writes tickets", 15)
    # tubes
    tube = lambda d: p(d, stroke="#5d7f8a", sw=36) + p(d, stroke="#eef6f4", sw=31)
    routes = "M764 140V262H980V300M980 340V402M562 402H1038" + "".join(f"M{x} 402V440" for x in CODERS)
    routes2 = "".join(f"M{x} 500V560" for x in CODERS) + "M1038 560H562M668 560V600"
    o += f'<g opacity=".72">{tube(routes)}{tube(routes2)}{tube("M640 640H452")}</g>'
    tickets, css = zip(*(journey(i, CODERS[d], b) for i, (d, b) in enumerate(((1, False), (3, True), (4, False)))))
    o += "".join(tickets)
    # server
    o += r(910, 290, 208, 58, INK, 6)
    for i in range(5):
        o += r(922 + i * 38, 298, 32, 42, "#33404e", 3) + r(927 + i * 38, 304, 22, 4, "#5c6b7a", 2) + r(927 + i * 38, 312, 22, 4, "#5c6b7a", 2)
        o += c(931 + i * 38, 330, 4, COLS[i], f'class="led" style="animation-delay:-{i*.37}s"')
    o += t(1126, 252, "Dispatch", 18, INK, 700, "end") + t(836, 346, "5 at once", 15)
    # coders
    for i, x in enumerate(CODERS):
        o += robot(x, 502, COLS[i], "", i * .7) + r(x - 48, 494, 96, 8, "#8a4b2a", 2) + r(x - 42, 502, 6, 10, "#8a4b2a") + r(x + 36, 502, 6, 10, "#8a4b2a")
        o += r(x - 21, 468, 42, 26, INK, 4) + c(x, 481, 4, COLS[i], f'class="led" style="animation-delay:-{i*.5}s"')
    o += t(1128, 396, "Coders", 18, INK, 700, "end")
    # tester
    o += robot(780, 690, "#8fb573", "lens", 2.2, -4, typing=False) + p("M760 664C742 662 734 652 722 640", stroke="#8fb573", sw=9)
    o += r(620, 626, 98, 72, "#56616d", 6) + r(700, 626, 18, 72, "#1b243033", 6) + r(634, 658, 62, 28, INK, 4) + p("M642 672H652L657 664L664 680L669 672H688", stroke="#8fdc9d", sw=3)
    o += p("M724 622L714 634", stroke=INK, sw=6) + c(734, 610, 15, "#ffffff77", f'stroke="{INK}" stroke-width="5"')
    o += t(892, 600, "The tester", 18, INK, 700, "end") + t(892, 620, "can say no", 15, INK, 500, "end")
    # memory
    for row, y in enumerate((612, 654)):
        o += r(930, y + 34, 192, 6, "#8a4b2a")
        x = 934
        for i in range(12):
            w, h = 9 + (i * 5 + row * 3) % 8, 22 + (i * 7 + row * 5) % 12
            if x + w < 1120:
                o += r(x, y + 34 - h, w, h, [TEAL, BRICK, CREAM, "#34506e", MUSTARD][(i + row * 2) % 5], 1.5)
            x += w + 3
    o += t(930, 596, "Memory", 18, INK, 700)
    # garden
    o += p("M430 706C360 720 250 716 150 780H560C520 750 500 730 500 706Z", path)
    o += g(person(), "translate(330 672) scale(1.08)")
    o += t(300, 756, "Me: I have the last word.", 20, txt, 700, "middle")
    o += "</g>"
    svg(f"studio-{'night' if night else 'day'}.svg", 1200, 780, o, "El Walid Kadura: a software studio where the staff are agents",
        "Cutaway of a brick building. A ticket goes from V, the voice assistant, to the PM, to a dispatch server, to one of five coder robots, to a tester that can send it back, and out to Walid in a deckchair, who has the last word.", "".join(css))


# ---------- project cards ----------
def card(name, bg, ink, title, lines, art, alt, css=""):
    o = f'<defs><clipPath id="f"><rect width="640" height="420" rx="18"/></clipPath></defs><g clip-path="url(#f)">{r(0,0,640,420,bg)}{art}'
    o += t(32, 66, title, 42, ink, 700)
    for i, s in enumerate(lines):
        o += t(33, 104 + i * 29, s, 23, ink)
    svg(name, 640, 420, o + "</g>", title, alt, css)


def cards():
    a = c(520, 250, 190, "#e8765c")
    for i in range(3):
        a += c(520, 236, 74, "none", f'stroke="{CREAM}" stroke-width="5" class="ring" style="animation-delay:-{i*.8}s"')
    a += g(r(-82, -165, 164, 330, INK, 24) + r(-72, -153, 144, 306, "#fbe3cf", 16) + g(robot(0, 18, CREAM, "headset", 0, typing=False), "scale(1.15)") + t(0, 62, "V is calling", 22, INK, 700, "middle")
           + c(-34, 110, 22, BRICK) + p("M-43 101L-25 119M-25 101L-43 119", stroke=CREAM, sw=5) + c(34, 110, 22, "#3f9c6d") + p("M25 110L32 117L44 103", stroke=CREAM, sw=5), "translate(520 236) rotate(6)")
    card("v.svg", BRICK, CREAM, "V", ["My voice assistant.", "I talk, it briefs the PM.", "When something needs", "me, it calls my phone."], a, "Phone showing an incoming call from the assistant V")

    a = p("M0 300H640V420H0Z", "#e29d22")
    for i, (n, k) in enumerate((("To do", 3), ("Coding", 2), ("Testing", 1), ("Me", 1))):
        x = 34 + i * 146
        a += r(x, 176, 134, 212, "#fff4e0", 8) + t(x + 12, 202, n, 19, INK, 700)
        for j in range(k):
            a += r(x + 10, 214 + j * 54, 114, 46, "#ffffff", 5, 'stroke="#1b243022" stroke-width="2"') + r(x + 10, 214 + j * 54, 8, 46, COLS[(i * 2 + j) % 5], 3) + p(f"M{x+28} {229+j*54}h74m-74 14h44", stroke="#a9b0b8", sw=5)
    a += g(r(0, 0, 114, 46, "#fff", 5, f'stroke="{INK}" stroke-width="3"') + r(0, 0, 8, 46, BRICK, 3) + p("M18 15h74m-74 14h44", stroke="#a9b0b8", sw=5), style="animation:mv 7s infinite ease-in-out")
    card("edub-dev.svg", MUSTARD, INK, "Edub Dev", ["The control room. One ticket, one agent", "session, then an automatic tester."], a, "Ticket board with columns To do, Coding, Testing and Me",
         "@keyframes mv{0%,12%{transform:translate(190px,322px)}38%,50%{transform:translate(336px,268px)}76%,92%{transform:translate(482px,268px)}100%{transform:translate(482px,268px);opacity:0}}")

    a = c(470, 420, 230, "#37a19c") + g(r(-112, -150, 224, 330, INK, 22) + r(-102, -140, 204, 330, "#fffdf7", 14), "translate(480 236)")
    for i, (k, w) in enumerate(((0, 120), (0, 150), (-1, 130), (1, 160), (1, 110), (0, 90), (1, 140))):
        y = 122 + i * 27
        a += r(378, y, 204, 25, {0: "#fffdf7", -1: "#f8cfc5", 1: "#cfead3"}[k]) + p(f"M396 {y+13}h{w}", stroke={0: "#b7bec6", -1: BRICK, 1: "#3f9c6d"}[k], sw=6)
    a += r(392, 322, 82, 34, "#f8cfc5", 17) + t(433, 345, "Redo", 18, BRICK, 700, "middle") + r(484, 322, 86, 34, "#3f9c6d", 17) + t(527, 345, "Merge", 18, CREAM, 700, "middle")
    a += g(p("M0 0h118a10 10 0 0 1 10 10v26a10 10 0 0 1 -10 10h-86l-16 16v-16h-16a10 10 0 0 1 -10 -10v-26a10 10 0 0 1 10 -10z", MUSTARD) + t(59, 30, "Why this?", 20, INK, 700, "middle"), "translate(316 206)", "")
    card("code-review.svg", TEAL, CREAM, "Code review", ["Agents push branches.", "I read the diff on my", "phone, comment a", "line, and the agent", "gets the message."], a, "Phone showing a code diff with Redo and Merge buttons")

    a = r(270, 182, 420, 300, "#fffdf7", 12) + r(270, 182, 420, 34, "#f0d3cb", 12) + c(292, 199, 6, BRICK) + c(312, 199, 6, MUSTARD) + c(332, 199, 6, TEAL)
    a += r(296, 240, 130, 150, PALE, 8) + c(361, 300, 34, TEAL) + p("M446 252h150M446 278h110", stroke="#c9ced4", sw=10) + r(446, 314, 120, 44, BRICK, 22) + r(438, 306, 136, 60, "none", 8, f'stroke="{INK}" stroke-width="3" stroke-dasharray="8 7"')
    a += g(p("M0 0C-22 -22 -26 -34 -26 -44A26 26 0 0 1 26 -44C26 -34 22 -22 0 0Z", INK) + p("M-10 -44L-3 -37L11 -52", stroke=CREAM, sw=5), "translate(574 312)", "") + g(robot(140, 392, "#6f9fb8", "visor", .4, 4, typing=False) + p("M160 366C186 362 210 350 236 340", stroke="#6f9fb8", sw=10) + p("M232 342L262 326", stroke=INK, sw=7), "translate(28 0)")
    card("edub-design.svg", PINK, INK, "Edub Design", ["Agents draw the screens. I pin a comment on", "a button, and one of them goes and fixes it."], a, "App screen with a comment pinned on a button and a robot holding a pencil")

    a = p("M340 420V250L640 200V420Z", "#28405a") + r(380, 236, 210, 170, "#dfe9ef", 6) + r(556, 236, 34, 170, "#1b243022", 6) + r(364, 218, 242, 26, "#f7fbfd", 6) + r(436, 226, 98, 9, INK, 4)
    a += g(p("M-38 -62H38V6H-38Z", CREAM) + p("M-38 -62L0 -26L38 -62", stroke="#c9b897", sw=4) + r(-38, 6, 76, 0, INK), "translate(485 222)", "")
    a += r(436, 230, 98, 14, "#f7fbfd") + r(364, 230, 242, 16, "#f7fbfd", 4)
    for i, h in enumerate((44, 70, 56, 92)):
        a += r(412 + i * 32, 386 - h, 22, h, [BRICK, MUSTARD, TEAL, "#34506e"][i], 2)
    card("election-2027.svg", "#34506e", CREAM, "Présidentielle 2027", ["Neutral facts on the French election,", "every one sourced and dated.", "61 documents, a website,", "open data, and an MCP", "server with 11 tools", "for any AI to query."], a, "Ballot box with a bar chart on its side")

    a = p("M0 330C160 280 420 300 640 250V420H0Z", "#a6d2c7")
    a += p("M462 150L474 90H546L558 150ZM462 330L474 396H546L558 330Z", "#34506e") + c(510, 240, 104, INK) + c(510, 240, 90, "#fffdf7")
    for i, (w, on) in enumerate(((74, 1), (88, 1), (60, 0))):
        y = 206 + i * 36
        a += r(452, y - 11, 22, 22, "#3f9c6d" if on else "none", 6, 'stroke="#3f9c6d" stroke-width="3"') + (p(f"M457 {y}l5 5l8 -9", stroke=CREAM, sw=4) if on else "") + p(f"M486 {y}h{w*.75}", stroke="#a9b0b8", sw=7)
    a += r(610, 226, 12, 28, "#56616d", 4)
    card("daily-apps.svg", PALE, INK, "Daily apps", ["To-dos, notes, TV, travels", "and games in one monorepo,", "on the web and on my wrist.", "Same stack everywhere, so", "agents move fast in it."], a, "Smartwatch showing a to-do list")


OUT.mkdir(exist_ok=True)
hero(True); hero(False); cards()
