# Génère les SVG des icônes de focus du mod "Le Grand Monarque" (v2).
# Usage : python make_icons.py <dossier_de_sortie>
# Toile 376x344 (4x la taille finale 94x86), centre (188,172).
import math, os, sys, itertools

OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "svg"

INK = "#1a120a"
_ids = itertools.count()

def lin(i, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'

def rad(i, stops, cy=0.38, r=0.65):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<radialGradient id="{i}" cx="0.5" cy="{cy}" r="{r}">{s}</radialGradient>'

# Palette métallique sombre, proche des icônes du jeu (bandes de reflets comme du métal poli)
DEFS = "".join([
    lin("bronze", [(0, "#f1d6a0"), (0.18, "#c19050"), (0.5, "#7d5126"), (0.75, "#a97a40"), (1, "#3a2210")]),
    lin("bronze2", [(0, "#d6b07a"), (0.5, "#7b5228"), (1, "#3c2512")], 1, 1),
    lin("gold", [(0, "#fff1bd"), (0.3, "#e2b54c"), (0.6, "#9c6e1c"), (0.8, "#c99a38"), (1, "#5a3c0b")]),
    lin("silver", [(0, "#ffffff"), (0.3, "#d2d5d8"), (0.6, "#858a90"), (0.8, "#b3b7bc"), (1, "#3b3f44")]),
    lin("red", [(0, "#c0503f"), (0.6, "#7a1d14"), (1, "#3e0c08")]),
    lin("blue", [(0, "#7c9cc0"), (0.6, "#2c4a72"), (1, "#14233a")]),
    lin("green", [(0, "#9ccc6c"), (0.6, "#3e7426"), (1, "#1c3a10")]),
    lin("cloth", [(0, "#efe4c4"), (1, "#a89670")]),
    '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#bcd8ff" stop-opacity="0"/><stop offset="0.5" stop-color="#ffffff"/><stop offset="1" stop-color="#bcd8ff" stop-opacity="0"/></linearGradient>',
    '<linearGradient id="sheen" gradientUnits="userSpaceOnUse" x1="0" y1="-120" x2="0" y2="20"><stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>',
    rad("inner", [(0, "#5e4f3b"), (1, "#17110a")]),
    rad("innerred", [(0, "#6e271f"), (1, "#1c0806")]),
    rad("innerblue", [(0, "#3a4e66"), (1, "#0b1118")]),
    rad("innergreen", [(0, "#3e5a34"), (1, "#0c140a")]),
    '<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#fffbe0"/><stop offset="0.5" stop-color="#ffe07a" stop-opacity="0.55"/><stop offset="1" stop-color="#ffd040" stop-opacity="0"/></radialGradient>',
    '<radialGradient id="redstar" cx="0.45" cy="0.4" r="0.6"><stop offset="0" stop-color="#fff0c0"/><stop offset="0.35" stop-color="#f0803a"/><stop offset="1" stop-color="#7a160a"/></radialGradient>',
])

def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="376" height="344" viewBox="0 0 376 344"><defs>{DEFS}</defs>{body}</svg>'

def g(content, x=0, y=0, s=1.0, r=0, shine=True):
    """Groupe transformé ; ajoute un reflet clair sur le haut du symbole (découpé à sa forme)."""
    extra = ""
    if shine and "<g" not in content:
        cid = f"c{next(_ids)}"
        extra = (f'<clipPath id="{cid}">{content}</clipPath>'
                 f'<g clip-path="url(#{cid})"><rect x="-200" y="-200" width="400" height="400" fill="url(#sheen)"/></g>')
    return f'<g transform="translate({x},{y}) rotate({r}) scale({s})">{content}{extra}</g>'

S = f'stroke="{INK}" stroke-width="3" stroke-linejoin="round"'

# ---------------------------------------------------------------- éléments de cadre
def rivets(r, n=12, cx=188, cy=172, size=5, off=0):
    return "".join(f'<circle cx="{cx + r * math.cos(2 * math.pi * i / n + off):.1f}" cy="{cy + r * math.sin(2 * math.pi * i / n + off):.1f}" r="{size}" fill="url(#gold)" stroke="{INK}" stroke-width="2"/>' for i in range(n))

def frame_ring(inner="inner"):
    teeth = []
    n = 44
    for i in range(n * 2):
        a = math.pi * 2 * i / (n * 2)
        rr = 146 if i % 2 == 0 else 137
        teeth.append(f"{188 + rr * math.cos(a):.1f},{172 + rr * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(teeth)}" fill="url(#bronze)" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="188" cy="172" r="126" fill="url(#bronze2)" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="188" cy="172" r="126" fill="none" stroke="#f2d9a8" stroke-width="2" opacity="0.5" stroke-dasharray="120 280"/>'
            + rivets(119, 16, size=4)
            + f'<circle cx="188" cy="172" r="110" fill="url(#{inner})" stroke="{INK}" stroke-width="3"/>')

def laurel_branch(side):
    out = []
    for i in range(11):
        t = i / 10
        a = math.radians(100 + 135 * t) if side < 0 else math.radians(80 - 135 * t)
        cx, cy = 188 + 140 * math.cos(a), 178 + 134 * math.sin(a)
        ang = math.degrees(a) + (90 if side < 0 else -90)
        for off in (-1, 1):
            lx = cx + off * 13 * math.cos(a)
            ly = cy + off * 13 * math.sin(a)
            tilt = ang + off * 35 * (-side)
            out.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="9" ry="22" transform="rotate({tilt:.1f} {lx:.1f} {ly:.1f})" fill="url(#bronze)" stroke="{INK}" stroke-width="2.5"/>')
            out.append(f'<line x1="{lx:.1f}" y1="{ly - 14:.1f}" x2="{lx:.1f}" y2="{ly + 14:.1f}" transform="rotate({tilt:.1f} {lx:.1f} {ly:.1f})" stroke="#4a2e14" stroke-width="1.5"/>')
    return "".join(out)

def ribbon(color="red"):
    return (f'<path d="M60,262 L104,250 L96,290 L60,300 L74,280 Z" fill="url(#{color})" {S}/>'
            f'<path d="M316,262 L272,250 L280,290 L316,300 L302,280 Z" fill="url(#{color})" {S}/>'
            f'<path d="M96,248 Q188,282 280,248 L286,286 Q188,320 90,286 Z" fill="url(#{color})" {S}/>'
            f'<path d="M100,262 Q188,294 276,262" fill="none" stroke="#f0d9a0" stroke-width="2" opacity="0.6"/>')

def frame_laurel(disc="inner", rib=None, back=""):
    out = (laurel_branch(-1) + laurel_branch(1) + back +
           f'<circle cx="188" cy="172" r="110" fill="url(#bronze)" stroke="{INK}" stroke-width="3"/>'
           + rivets(102, 12, size=3.5)
           + f'<circle cx="188" cy="172" r="94" fill="url(#{disc})" stroke="{INK}" stroke-width="3"/>')
    return out + (ribbon(rib) if rib else "")

SHIELD = "M84,56 Q118,30 152,46 Q188,22 224,46 Q258,30 292,56 V160 C292,246 234,292 188,318 C142,292 84,246 84,160 Z"
SHIELD_IN = "M102,70 Q128,52 154,64 Q188,44 222,64 Q248,52 274,70 V160 C274,234 226,274 188,296 C150,274 102,234 102,160 Z"
def frame_shield(inner="innerred"):
    return (f'<path d="{SHIELD}" fill="url(#bronze)" stroke="{INK}" stroke-width="3"/>'
            f'<path d="{SHIELD_IN}" fill="url(#{inner})" stroke="{INK}" stroke-width="3"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="url(#gold)" stroke="{INK}" stroke-width="2"/>' for x, y in ((93, 70), (283, 70), (93, 160), (283, 160), (188, 306)))
            + f'<path d="M110,78 Q132,64 156,74" fill="none" stroke="#f2d9a8" stroke-width="2" opacity="0.5"/>')

def frame_sun(inner="inner"):
    rays = []
    n = 16
    for i in range(n):
        a = math.pi * 2 * i / n
        L = 164 if i % 2 == 0 else 146
        a1, a2 = a - 0.11, a + 0.11
        p = [(188 + 116 * math.cos(a1), 172 + 116 * math.sin(a1)),
             (188 + L * math.cos(a), 172 + L * 0.97 * math.sin(a)),
             (188 + 116 * math.cos(a2), 172 + 116 * math.sin(a2))]
        rays.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in p)}" fill="url(#gold)" stroke="{INK}" stroke-width="2.5"/>')
    return ("".join(rays) +
            f'<circle cx="188" cy="172" r="120" fill="url(#bronze)" stroke="{INK}" stroke-width="3"/>'
            + rivets(113, 16, size=3.5)
            + f'<circle cx="188" cy="172" r="104" fill="url(#{inner})" stroke="{INK}" stroke-width="3"/>')

def back_swords():
    """Deux épées croisées DERRIÈRE le cadre, qui dépassent (comme les icônes militaires du jeu)."""
    return sword(188, 176, -42, 1.7) + sword(188, 176, 42, 1.7)

def back_rifles():
    return rifle(188, 178, -40, 1.6) + rifle(188, 178, 40, 1.6)

# ---------------------------------------------------------------- symboles
def sword(x, y, r, s=1.0):
    return g(f'<path d="M-8,-118 L0,-138 L8,-118 L8,40 L-8,40 Z" fill="url(#silver)" {S}/>'
             f'<line x1="0" y1="-120" x2="0" y2="36" stroke="#6b7076" stroke-width="2"/>'
             f'<path d="M-40,38 Q0,30 40,38 L40,50 Q0,44 -40,50 Z" fill="url(#gold)" {S}/>'
             f'<rect x="-7" y="50" width="14" height="38" fill="url(#bronze2)" {S}/>'
             f'<circle cx="0" cy="94" r="10" fill="url(#gold)" {S}/>', x, y, s, r)

def rifle(x, y, r, s=1.0):
    return g(f'<path d="M-9,-100 H9 V40 L16,96 H-16 L-9,40 Z" fill="url(#bronze2)" {S}/>'
             f'<rect x="-4" y="-150" width="8" height="54" fill="url(#silver)" {S}/>'
             f'<rect x="-11" y="-30" width="22" height="10" fill="url(#silver)" {S}/>', x, y, s, r)

def dove(x, y, s=1.0, fill="silver", branch=True):
    wing_back = f'<path d="M-30,-8 C-58,-46 -50,-92 -18,-112 C-22,-84 -10,-44 -4,-8 Z" fill="url(#{fill})" {S}/>'
    wing = (f'<path d="M-22,-6 C-30,-62 6,-104 70,-116 C58,-100 64,-90 52,-80 C70,-82 76,-72 70,-64 '
            f'C56,-64 52,-52 56,-44 C40,-40 30,-22 26,-4 Z" fill="url(#{fill})" {S}/>'
            f'<path d="M0,-30 C10,-60 30,-80 54,-92 M10,-16 C24,-40 40,-54 58,-60" fill="none" stroke="#5c6066" stroke-width="2"/>')
    body = (f'<path d="M-74,8 C-62,-8 -30,-14 2,-10 C34,-6 54,-2 72,-16 L100,-28 L88,0 L104,6 L76,18 '
            f'C52,36 2,42 -36,32 C-58,28 -74,20 -74,8 Z" fill="url(#{fill})" {S}/>')
    head = (f'<circle cx="-70" cy="2" r="17" fill="url(#{fill})" {S}/>'
            f'<path d="M-85,-2 L-106,7 L-85,12 Z" fill="url(#gold)" {S}/>'
            f'<circle cx="-74" cy="-2" r="3.5" fill="{INK}"/>')
    out = wing_back + body + wing + head
    if branch:
        out += f'<path d="M-96,10 C-104,28 -92,48 -76,56" fill="none" stroke="#3a2a12" stroke-width="5"/>'
        out += "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="6" ry="13" transform="rotate({rot} {cx} {cy})" fill="url(#green)" {S}/>'
                       for cx, cy, rot in ((-110, 22, -40), (-96, 36, 40), (-104, 46, -60), (-84, 54, 70)))
    return g(out, x, y, s, shine=False)

def globe(x, y, r, fill="blue"):
    land = (f'<path d="M{x - r * 0.55},{y - r * 0.55} q{r * 0.3},{-r * 0.15} {r * 0.45},{r * 0.1} q{-r * 0.05},{r * 0.3} {r * 0.25},{r * 0.4} q{-r * 0.3},{r * 0.25} {-r * 0.5},{r * 0.05} q{-r * 0.2},{-r * 0.3} {-r * 0.2},{-r * 0.55} Z" fill="url(#green)" opacity="0.85"/>'
            f'<path d="M{x + r * 0.15},{y + r * 0.1} q{r * 0.35},{-r * 0.1} {r * 0.5},{r * 0.15} q{-r * 0.05},{r * 0.35} {-r * 0.25},{r * 0.5} q{-r * 0.2},{-r * 0.25} {-r * 0.25},{-r * 0.65} Z" fill="url(#green)" opacity="0.85"/>')
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{fill})" {S}/>' + land +
            f'<ellipse cx="{x}" cy="{y}" rx="{r * 0.45}" ry="{r}" fill="none" stroke="#e8dcc0" stroke-width="2.5" opacity="0.8"/>'
            f'<line x1="{x - r}" y1="{y}" x2="{x + r}" y2="{y}" stroke="#e8dcc0" stroke-width="2.5" opacity="0.8"/>'
            f'<path d="M{x - r * 0.9},{y - r * 0.45} Q{x},{y - r * 0.6} {x + r * 0.9},{y - r * 0.45}" fill="none" stroke="#e8dcc0" stroke-width="2.5" opacity="0.8"/>'
            f'<path d="M{x - r * 0.9},{y + r * 0.45} Q{x},{y + r * 0.6} {x + r * 0.9},{y + r * 0.45}" fill="none" stroke="#e8dcc0" stroke-width="2.5" opacity="0.8"/>'
            f'<ellipse cx="{x - r * 0.35}" cy="{y - r * 0.45}" rx="{r * 0.35}" ry="{r * 0.2}" fill="#ffffff" opacity="0.25"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" {S}/>')

def star(x, y, r, n=5, fill="gold", inner=0.45, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + 180 * i / n)
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="url(#{fill})" {S}/>'

def crown(x, y, s=1.0):
    c = (f'<path d="M-70,30 L-82,-40 L-40,-5 L-20,-58 L0,-15 L20,-58 L40,-5 L82,-40 L70,30 Z" fill="url(#gold)" {S}/>'
         f'<rect x="-76" y="26" width="152" height="26" rx="5" fill="url(#gold)" {S}/>'
         + "".join(f'<circle cx="{px}" cy="39" r="7" fill="url(#red)" {S}/>' for px in (-48, 0, 48))
         + "".join(f'<circle cx="{px}" cy="39" r="4" fill="url(#blue)" {S}/>' for px in (-24, 24))
         + "".join(f'<circle cx="{px}" cy="{py}" r="8" fill="url(#gold)" {S}/>' for px, py in ((-82, -42), (-20, -60), (20, -60), (82, -42))))
    return g(c, x, y, s)

def saucer(x, y, s=1.0, beam=False):
    b = '<path d="M-40,22 L-100,124 L100,124 L40,22 Z" fill="url(#beam)" opacity="0.85"/>' if beam else ""
    c = (f'<ellipse cx="0" cy="-2" rx="42" ry="36" fill="url(#silver)" {S}/>'
         f'<ellipse cx="-12" cy="-14" rx="14" ry="9" fill="#ffffff" opacity="0.6"/>'
         f'<ellipse cx="0" cy="14" rx="110" ry="28" fill="url(#gold)" {S}/>'
         f'<ellipse cx="0" cy="8" rx="76" ry="9" fill="#fff6c8" opacity="0.6"/>'
         + "".join(f'<circle cx="{px}" cy="24" r="5.5" fill="#fff6c0" {S}/>' for px in (-74, -37, 0, 37, 74)))
    return (g(b, x, y, s, shine=False) if beam else "") + g(c, x, y, s, shine=False)

def scroll(x, y, text, s=1.0):
    c = (f'<rect x="-74" y="-62" width="148" height="124" fill="url(#cloth)" {S}/>'
         + "".join(f'<line x1="-56" y1="{y0}" x2="56" y2="{y0}" stroke="#a08860" stroke-width="2"/>' for y0 in (44, 52))
         + f'<rect x="-86" y="-76" width="172" height="24" rx="12" fill="url(#bronze)" {S}/>'
         f'<rect x="-86" y="52" width="172" height="24" rx="12" fill="url(#bronze)" {S}/>'
         f'<text x="0" y="26" text-anchor="middle" font-family="Merriweather, serif" font-weight="bold" font-size="80" fill="#6a1a12">{text}</text>'
         f'<circle cx="54" cy="-30" r="14" fill="url(#red)" {S}/>')
    return g(c, x, y, s)

def tower(x, y, w, h, fill="silver"):
    merl = "".join(f'<rect x="{x - w / 2 + i * w / 5}" y="{y - h - 14}" width="{w / 5 * 0.6}" height="16" fill="url(#{fill})" {S}/>' for i in range(5))
    win = f'<rect x="{x - 5}" y="{y - h + 18}" width="10" height="18" rx="5" fill="#14100a"/>' if h > 60 else ""
    return f'<rect x="{x - w / 2}" y="{y - h}" width="{w}" height="{h}" fill="url(#{fill})" {S}/>' + merl + win

def flute(x, y, s=1.0):
    """Flûte de pan en roseau : tubes à nœuds, liens de corde, embouchures sombres."""
    tubes = ""
    for i in range(7):
        tx = -84 + i * 24
        h = 160 - i * 15
        tubes += (f'<rect x="{tx}" y="-80" width="21" height="{h}" rx="5" fill="url(#gold)" {S}/>'
                  f'<ellipse cx="{tx + 10.5}" cy="-78" rx="8" ry="4" fill="#2a1a08" {S}/>'
                  f'<line x1="{tx + 2}" y1="{-80 + h * 0.62}" x2="{tx + 19}" y2="{-80 + h * 0.62}" stroke="#6b4a14" stroke-width="3"/>')
    cords = "".join(f'<path d="M-90,{yy} Q0,{yy + 8} 88,{yy}" fill="none" stroke="#6b1a12" stroke-width="7"/>' for yy in (-50, -26))
    return g(tubes + cords, x, y, s, r=-12)

def note(x, y, s=1.0):
    return g(f'<ellipse cx="0" cy="0" rx="13" ry="10" transform="rotate(-20)" fill="url(#gold)" {S}/><rect x="9" y="-54" width="6" height="54" fill="url(#gold)" {S}/><path d="M15,-54 Q36,-42 32,-18" fill="none" stroke="#d6a640" stroke-width="6"/>', x, y, s, shine=False)

def hand4(x, y, s=1.0):
    fingers = "".join(f'<rect x="{-50 + i * 26}" y="{-96 + abs(i - 1.5) * 12}" width="23" height="96" rx="11" fill="url(#gold)" {S}/>' for i in range(4))
    joints = "".join(f'<line x1="{-46 + i * 26}" y1="{-52 + abs(i - 1.5) * 10}" x2="{-31 + i * 26}" y2="{-52 + abs(i - 1.5) * 10}" stroke="#7a5414" stroke-width="2"/>' for i in range(4))
    return g(fingers + joints + f'<path d="M-54,-10 H54 V40 C54,74 -54,74 -54,40 Z" fill="url(#gold)" {S}/>'
             f'<circle cx="0" cy="26" r="16" fill="url(#blue)" {S}/><circle cx="-5" cy="21" r="5" fill="#ffffff" opacity="0.5"/>', x, y, s)

HELMET_CROSS = f'<path d="M-17,-46 H-3 V-32 H10 V-18 H-3 V8 H-17 V-18 H-30 V-32 H-17 Z" fill="url(#gold)" {S}/>'
HELMET_PLAIN = f'<path d="M-24,-4 L-24,-28 Q-10,-38 4,-28 L4,-4 Q-10,4 -24,-4 Z" fill="url(#gold)" {S}/><circle cx="-10" cy="-16" r="5" fill="url(#red)" stroke="{INK}" stroke-width="2"/>'

def helmet(x, y, s=1.0, badge=None):
    """Casque Adrian de profil, bleu horizon : bombe, cimier, visière et couvre-nuque, insigne doré."""
    if badge is not None:
        return g(f'<path d="M-104,34 Q-92,22 -74,22 C-70,-36 -20,-58 18,-54 C56,-50 76,-22 78,16 Q100,18 112,30 Q60,40 0,38 Q-56,38 -104,34 Z" fill="url(#blue)" {S}/>'
                 f'<path d="M-52,-30 Q4,-78 62,-28" fill="none" stroke="{INK}" stroke-width="15"/>'
                 f'<path d="M-52,-30 Q4,-78 62,-28" fill="none" stroke="url(#blue)" stroke-width="9"/>'
                 f'<path d="M-74,22 Q0,10 78,16" fill="none" stroke="#14233a" stroke-width="4"/>' + badge, x, y, s)
    return g(f'<path d="M-104,34 Q-92,22 -74,22 C-70,-36 -20,-58 18,-54 C56,-50 76,-22 78,16 Q100,18 112,30 Q60,40 0,38 Q-56,38 -104,34 Z" fill="url(#blue)" {S}/>'
             f'<path d="M-52,-30 Q4,-78 62,-28" fill="none" stroke="{INK}" stroke-width="15"/>'
             f'<path d="M-52,-30 Q4,-78 62,-28" fill="none" stroke="url(#blue)" stroke-width="9"/>'
             f'<path d="M-74,22 Q0,10 78,16" fill="none" stroke="#14233a" stroke-width="4"/>'
             f'<path d="M-24,-4 L-24,-28 Q-10,-38 4,-28 L4,-4 Q-10,4 -24,-4 Z" fill="url(#gold)" {S}/>'
             f'<text x="-10" y="-9" text-anchor="middle" font-family="Merriweather, serif" font-weight="bold" font-size="16" fill="#5a3c0b">RF</text>', x, y, s)

def cross(x, y, s=1.0, fill="gold"):
    return g(f'<path d="M-15,-96 H15 V-44 H58 V-14 H15 V96 H-15 V-14 H-58 V-44 H-15 Z" fill="url(#{fill})" {S}/>'
             f'<circle cx="0" cy="-29" r="9" fill="url(#red)" {S}/>', x, y, s)

def halo(x, y, r):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#glow)"/>'

def tiara(x, y, s=1.0):
    """Tiare pontificale : ruche blanche, trois couronnes d'or fleuronnées, croix, fanons rouges."""
    c = (f'<path d="M-30,40 L-46,104 L-26,108 L-12,46 Z" fill="url(#red)" {S}/>'
         f'<path d="M30,40 L46,104 L26,108 L12,46 Z" fill="url(#red)" {S}/>'
         f'<path d="M-56,56 C-66,-4 -44,-70 0,-88 C44,-70 66,-4 56,56 Z" fill="url(#cloth)" {S}/>')
    for k, (yy, w) in enumerate(((44, 58), (2, 54), (-40, 42))):
        c += f'<path d="M{-w},{yy} Q0,{yy + 12} {w},{yy} L{w},{yy - 14} Q0,{yy - 2} {-w},{yy - 14} Z" fill="url(#gold)" {S}/>'
        c += "".join(f'<path d="M{px - 7},{yy - 12 + abs(px) * 0.06} L{px},{yy - 28 + abs(px) * 0.06} L{px + 7},{yy - 12 + abs(px) * 0.06} Z" fill="url(#gold)" {S}/>' for px in range(-w + 14, w - 6, 22))
        c += "".join(f'<circle cx="{px}" cy="{yy - 4 + abs(px) * 0.05}" r="4" fill="url(#red)" stroke="{INK}" stroke-width="1.5"/>' for px in range(-w + 20, w - 10, 26))
    c += (f'<circle cx="0" cy="-90" r="10" fill="url(#gold)" {S}/>'
          f'<path d="M-6,-124 H6 V-112 H18 V-102 H6 V-96 H-6 V-102 H-18 V-112 H-6 Z" fill="url(#gold)" {S}/>')
    return g(c, x, y, s)

def key(x, y, r, fill="gold"):
    return g(f'<circle cx="0" cy="-84" r="24" fill="none" stroke="{INK}" stroke-width="18"/><circle cx="0" cy="-84" r="24" fill="none" stroke="url(#{fill})" stroke-width="12"/>'
             f'<rect x="-7" y="-60" width="14" height="156" fill="url(#{fill})" {S}/>'
             f'<path d="M7,62 H34 V76 H22 V84 H34 V98 H7 Z" fill="url(#{fill})" {S}/>', x, y, 1, r)

def chain_broken(x, y):
    st = 'fill="none" stroke="url(#silver)" stroke-width="15"'
    ink = f'fill="none" stroke="{INK}" stroke-width="21"'
    def half(sign):
        parts = [f'<ellipse cx="{sign * 100}" cy="0" rx="40" ry="28" {{}}/>',
                 f'<rect x="{min(sign * 60, sign * 20)}" y="-10" width="40" height="20" rx="10" {{}}/>',
                 f'<path d="M{sign * 24},-26 A32,26 0 0 0 {sign * 24},26" {{}}/>']
        return "".join(q.format(ink) for q in parts) + "".join(q.format(st) for q in parts)
    spark = star(0, 0, 36, 8, "gold", 0.32) + star(0, 0, 18, 8, "cloth", 0.4, rot=-67)
    return g(half(-1) + half(1) + spark, x, y, 1, -20, shine=False)

def cathedral(x, y, s=1.0):
    c = (f'<rect x="-84" y="-20" width="168" height="92" fill="url(#silver)" {S}/>'
         f'<rect x="-84" y="-86" width="46" height="158" fill="url(#silver)" {S}/>'
         f'<rect x="38" y="-86" width="46" height="158" fill="url(#silver)" {S}/>'
         f'<path d="M-26,72 V22 Q0,-8 26,22 V72 Z" fill="#1c140b" {S}/>'
         f'<circle cx="0" cy="-2" r="14" fill="url(#blue)" {S}/><path d="M-14,-2 H14 M0,-16 V12" stroke="{INK}" stroke-width="2"/>'
         + "".join(f'<rect x="{px - 7}" y="-64" width="14" height="30" rx="7" fill="#1c140b"/>' for px in (-61, 61))
         + "".join(f'<path d="M{px - 7},72 V44 Q{px},34 {px + 7},44 V72 Z" fill="#1c140b"/>' for px in (-61, 61)))
    return g(c, x, y, s)

def book(x, y, s=1.0):
    c = (f'<path d="M0,-50 C-30,-64 -70,-64 -104,-50 V62 C-70,48 -30,48 0,62 Z" fill="url(#cloth)" {S}/>'
         f'<path d="M0,-50 C30,-64 70,-64 104,-50 V62 C70,48 30,48 0,62 Z" fill="url(#cloth)" {S}/>'
         + "".join(f'<line x1="{sx * 18}" y1="{-30 + k * 16}" x2="{sx * 84}" y2="{-36 + k * 16}" stroke="#8a7550" stroke-width="3"/>' for k in range(5) for sx in (-1, 1))
         + f'<path d="M-114,62 C-70,50 -30,50 0,68 C30,50 70,50 114,62 V76 C70,64 30,64 0,82 C-30,64 -70,64 -114,76 Z" fill="url(#red)" {S}/>')
    return g(c, x, y, s)

def wizard_hat(x, y, s=1.0):
    c = (f'<path d="M-74,62 C-34,10 -12,-64 34,-118 C22,-62 44,0 74,62 Z" fill="url(#blue)" {S}/>'
         f'<path d="M-50,36 Q0,24 52,36 L58,50 Q0,38 -56,50 Z" fill="url(#gold)" {S}/>'
         f'<ellipse cx="0" cy="64" rx="116" ry="24" fill="url(#blue)" {S}/>'
         + star(-18, 4, 16) + star(18, -40, 12) + star(30, 14, 10) + star(4, -78, 8))
    return g(c, x, y, s, shine=False)

def head_waves(x, y, s=1.0):
    c = (f'<path d="M-20,92 V62 C-52,62 -62,40 -58,24 L-74,14 L-60,0 C-68,-62 -10,-92 32,-72 C72,-52 68,0 42,30 V92 Z" fill="url(#silver)" {S}/>'
         f'<path d="M-30,-30 C-10,-50 20,-48 30,-30 C20,-36 0,-38 -30,-30 Z" fill="url(#gold)" opacity="0.9"/>'
         + "".join(f'<path d="M{52 + k * 24},{-62 + k * 2} A{40 + k * 24},{52 + k * 24} 0 0 1 {52 + k * 24},{22 - k * 2}" fill="none" stroke="{INK}" stroke-width="15"/>'
                   f'<path d="M{52 + k * 24},{-62 + k * 2} A{40 + k * 24},{52 + k * 24} 0 0 1 {52 + k * 24},{22 - k * 2}" fill="none" stroke="url(#gold)" stroke-width="9"/>' for k in range(3)))
    return g(c, x, y, s, shine=False)

def tunnel(x, y):
    c = (f'<path d="M-108,92 V-10 A108,108 0 0 1 108,-10 V92 Z" fill="url(#bronze2)" {S}/>'
         f'<path d="M-66,92 V0 A66,66 0 0 1 66,0 V92 Z" fill="#090604" {S}/>'
         + "".join(f'<line x1="-108" y1="{y0}" x2="-66" y2="{y0}" stroke="{INK}" stroke-width="3"/><line x1="66" y1="{y0}" x2="108" y2="{y0}" stroke="{INK}" stroke-width="3"/>' for y0 in (22, 56))
         + "".join(f'<line x1="{66 * math.cos(math.radians(a)):.1f}" y1="{-66 * math.sin(math.radians(a)):.1f}" x2="{108 * math.cos(math.radians(a)):.1f}" y2="{-10 - 108 * math.sin(math.radians(a)):.1f}" stroke="{INK}" stroke-width="3"/>' for a in (30, 60, 90, 120, 150))
         + '<ellipse cx="0" cy="44" rx="34" ry="46" fill="url(#glow)"/>'
         + f'<path d="M-66,92 L-20,40 H20 L66,92 Z" fill="#2a2016" opacity="0.8"/>'
         + "".join(f'<line x1="{-50 + i * 25}" y1="92" x2="{-12 + i * 6}" y2="42" stroke="#5a4a32" stroke-width="2"/>' for i in range(5)))
    return g(c, x, y, shine=False)

def city(x, y):
    c = ('<circle cx="0" cy="-24" r="116" fill="url(#glow)"/>'
         + "".join(f'<path d="M0,-30 L{150 * math.cos(math.radians(a)):.1f},{-30 - 150 * math.sin(math.radians(a)):.1f}" stroke="#fff3c0" stroke-width="3" opacity="0.5"/>' for a in range(20, 170, 20))
         + tower(-64, 72, 36, 72) + tower(64, 72, 36, 72) + tower(-22, 72, 32, 116) + tower(22, 72, 32, 98)
         + f'<path d="M-22,-44 L-34,-58 H-10 Z" fill="url(#gold)" {S}/>'
         + f'<path d="M0,-92 L-14,-56 H14 Z" fill="url(#gold)" {S}/>'
         + f'<rect x="-108" y="68" width="216" height="18" fill="url(#bronze)" {S}/>')
    return g(c, x, y, shine=False)

def arc_triomphe(x, y, s=1.0):
    """Arc de Triomphe : piliers, grande arche, attique, corniches et bas-reliefs."""
    c = (f'<path d="M-92,76 V-40 H92 V76 H44 V14 A44,44 0 0 0 -44,14 V76 Z" fill="url(#silver)" {S}/>'
         f'<rect x="-102" y="-62" width="204" height="24" fill="url(#silver)" {S}/>'
         f'<rect x="-110" y="-74" width="220" height="14" fill="url(#silver)" {S}/>'
         f'<rect x="-98" y="-40" width="196" height="8" fill="#8c9096" {S}/>'
         + "".join(f'<rect x="{px}" y="-22" width="34" height="40" fill="#9a9ea4" {S}/><path d="M{px + 6},12 L{px + 17},-14 L{px + 28},12" fill="none" stroke="#55595e" stroke-width="2.5"/>' for px in (-84, 50))
         + f'<path d="M-36,76 V18 A36,36 0 0 1 36,18 V76" fill="none" stroke="#6a6e74" stroke-width="3"/>'
         + "".join(f'<line x1="{px}" y1="-56" x2="{px}" y2="-44" stroke="#55595e" stroke-width="2"/>' for px in range(-90, 100, 18))
         + f'<rect x="-104" y="76" width="208" height="12" fill="url(#bronze)" {S}/>')
    return g(c, x, y, s)

def coins(x, y, s=1.0):
    c = "".join(f'<ellipse cx="0" cy="{-k * 12}" rx="36" ry="12" fill="url(#gold)" {S}/>' for k in range(5))
    c += (f'<circle cx="34" cy="-34" r="30" fill="url(#gold)" {S}/><circle cx="34" cy="-34" r="23" fill="none" stroke="#7d5612" stroke-width="3"/>'
          f'<text x="34" y="-22" text-anchor="middle" font-family="Merriweather, serif" font-weight="bold" font-size="34" fill="#6a460c">E</text>')
    return g(c, x, y, s, shine=False)

def fort_mountain(x, y):
    c = (f'<path d="M-118,84 L-44,-44 L-4,8 L40,-66 L118,84 Z" fill="url(#silver)" {S}/>'
         f'<path d="M40,-66 L60,-32 L46,-36 L34,-22 L26,-40 Z" fill="#ffffff"/>'
         f'<path d="M-44,-44 L-30,-20 L-40,-24 L-52,-14 L-56,-26 Z" fill="#ffffff"/>'
         + tower(-34, 14, 76, 52, "bronze") + tower(10, 2, 32, 70, "bronze")
         + f'<path d="M-46,14 V-4 Q-34,-18 -22,-4 V14 Z" fill="#14100a"/>'
         + f'<path d="M10,-80 V-112 L34,-104 L10,-96" fill="url(#red)" {S}/>')
    return g(c, x, y, shine=False)

def gear(x, y, r, fill="silver"):
    pts = []
    n = 12
    for i in range(n * 4):
        a = math.pi * 2 * i / (n * 4)
        rr = r if (i % 4) in (0, 1) else r * 0.8
        pts.append(f"{x + rr * math.cos(a):.1f},{y + rr * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="url(#{fill})" {S}/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.6}" fill="none" stroke="#5a5e64" stroke-width="3"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.45}" fill="#1e160d" {S}/>')

def palm(x, y):
    fr = ((-86, 10), (-64, 44), (86, 10), (64, 44), (-24, -34), (28, -30))
    leaves = "".join(f'<path d="M0,-72 Q{dx * 0.5},{-114 + dy * 0.2} {dx},{dy - 72}" fill="none" stroke="{INK}" stroke-width="22" stroke-linecap="round"/>' for dx, dy in fr)
    leaves += "".join(f'<path d="M0,-72 Q{dx * 0.5},{-114 + dy * 0.2} {dx},{dy - 72}" fill="none" stroke="url(#green)" stroke-width="16" stroke-linecap="round"/>' for dx, dy in fr)
    c = (f'<circle cx="62" cy="-44" r="38" fill="url(#gold)" {S}/>'
         f'<rect x="-112" y="52" width="224" height="40" fill="url(#blue)" {S}/>'
         + "".join(f'<path d="M{-100 + i * 50},64 q12,-8 25,0 t25,0" fill="none" stroke="#a8c4e0" stroke-width="3"/>' for i in range(4))
         + f'<path d="M-8,62 Q-18,0 0,-72 L12,-72 Q0,0 12,62 Z" fill="url(#bronze2)" {S}/>'
         + "".join(f'<line x1="{-12 + k * 0.6}" y1="{50 - k * 14}" x2="{10 - k * 0.3}" y2="{46 - k * 14}" stroke="{INK}" stroke-width="2"/>' for k in range(8))
         + leaves + f'<circle cx="2" cy="-70" r="8" fill="url(#bronze2)" {S}/>')
    return g(c, x, y, shine=False)

def green_man(x, y, s=1.0):
    c = (f'<path d="M0,-96 C72,-96 96,-36 72,20 C54,66 22,96 0,96 C-22,96 -54,66 -72,20 C-96,-36 -72,-96 0,-96 Z" fill="url(#green)" {S}/>'
         f'<ellipse cx="-34" cy="-2" rx="28" ry="15" transform="rotate(25 -34 -2)" fill="#070906" {S}/>'
         f'<ellipse cx="34" cy="-2" rx="28" ry="15" transform="rotate(-25 34 -2)" fill="#070906" {S}/>'
         f'<ellipse cx="-40" cy="-8" rx="8" ry="4" fill="#e8ffe0" opacity="0.8"/><ellipse cx="28" cy="-8" rx="8" ry="4" fill="#e8ffe0" opacity="0.8"/>'
         f'<path d="M-12,54 Q0,60 12,54" fill="none" stroke="{INK}" stroke-width="4"/>'
         f'<circle cx="-6" cy="32" r="2.5" fill="{INK}"/><circle cx="6" cy="32" r="2.5" fill="{INK}"/>')
    return g(c, x, y, s)

def mountain_lake(x, y):
    return g(f'<path d="M-114,42 L-52,-52 L-20,-12 L20,-74 L114,42 Z" fill="url(#silver)" {S}/>'
             f'<path d="M20,-74 L38,-46 L24,-50 L12,-38 L6,-54 Z" fill="#fff"/>'
             f'<ellipse cx="0" cy="58" rx="114" ry="26" fill="url(#blue)" {S}/>'
             f'<path d="M-60,56 q14,-6 28,0 t28,0 M10,64 q14,-6 28,0" fill="none" stroke="#a8c4e0" stroke-width="3"/>', x, y, shine=False)

def rising_sun(x, y):
    rays = "".join(f'<path d="M0,0 L{124 * math.cos(math.radians(a - 7)):.1f},{-124 * math.sin(math.radians(a - 7)):.1f} L{124 * math.cos(math.radians(a + 7)):.1f},{-124 * math.sin(math.radians(a + 7)):.1f} Z" fill="url(#red)" {S}/>' for a in range(0, 181, 30))
    return g(rays + f'<path d="M-54,0 A54,54 0 0 1 54,0 Z" fill="url(#red)" {S}/><rect x="-116" y="0" width="232" height="12" fill="url(#bronze)" {S}/>', x, y, shine=False)

def anchor(x, y, s=1.0):
    return g(f'<circle cx="0" cy="-74" r="17" fill="none" stroke="{INK}" stroke-width="16"/><circle cx="0" cy="-74" r="17" fill="none" stroke="url(#silver)" stroke-width="10"/>'
             f'<rect x="-8" y="-58" width="16" height="136" fill="url(#silver)" {S}/>'
             f'<rect x="-48" y="-42" width="96" height="14" rx="4" fill="url(#silver)" {S}/>'
             f'<path d="M-74,30 Q-62,84 0,84 Q62,84 74,30 L84,42 L76,10 L54,26 L64,32 Q52,66 0,66 Q-52,66 -64,32 L-54,26 L-76,10 L-84,42 Z" fill="url(#silver)" {S}/>'
             f'<path d="M-40,-74 Q-60,-30 -30,0" fill="none" stroke="#8a5a24" stroke-width="6"/>', x, y, s, shine=False)

def column(x, y, s=1.0):
    """Colonne ionique : volutes, cannelures, base moulurée."""
    flutes = "".join(f'<line x1="{-24 + i * 12}" y1="-46" x2="{-24 + i * 12}" y2="72" stroke="#6d7176" stroke-width="3"/>' for i in range(5))
    vol = "".join(f'<circle cx="{sx * 44}" cy="-58" r="14" fill="url(#silver)" {S}/><circle cx="{sx * 44}" cy="-58" r="6" fill="none" stroke="#55595e" stroke-width="3"/>' for sx in (-1, 1))
    c = (f'<rect x="-32" y="-46" width="64" height="120" fill="url(#silver)" {S}/>' + flutes
         + f'<path d="M-46,-46 H46 V-66 H-46 Z" fill="url(#silver)" {S}/>' + vol
         + f'<rect x="-58" y="-82" width="116" height="16" fill="url(#silver)" {S}/>'
         + f'<rect x="-42" y="72" width="84" height="12" fill="url(#silver)" {S}/><rect x="-52" y="84" width="104" height="14" fill="url(#silver)" {S}/>')
    return g(c, x, y, s, shine=False)

def waves(y, color="#9cc0e6"):
    return f'<path d="M90,{y} q12,-10 24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0" fill="none" stroke="{color}" stroke-width="6"/>'

def ballot(x, y):
    return g(f'<path d="M-30,-104 L34,-96 L26,-20 L-38,-28 Z" fill="url(#cloth)" {S}/>'
             f'<path d="M-20,-86 L20,-82 M-22,-72 L18,-68 M-24,-58 L10,-55" stroke="#8a7550" stroke-width="3"/>'
             f'<rect x="-84" y="-30" width="168" height="114" fill="url(#bronze2)" {S}/>'
             f'<rect x="-84" y="-30" width="168" height="16" fill="url(#bronze)" {S}/>'
             f'<rect x="-42" y="-26" width="84" height="8" fill="#0c0905"/>'
             f'<text x="0" y="68" text-anchor="middle" font-family="Merriweather, serif" font-weight="bold" font-size="84" fill="#f3e1a0" stroke="{INK}" stroke-width="3">0</text>', x, y, shine=False)

def fleur(x, y, s=1.0):
    return g(f'<path d="M0,-80 C24,-50 24,-10 0,20 C-24,-10 -24,-50 0,-80 Z" fill="url(#gold)" {S}/>'
             f'<path d="M-8,20 C-40,10 -76,-30 -56,-60 C-50,-30 -30,-10 -8,0 Z" fill="url(#gold)" {S}/>'
             f'<path d="M8,20 C40,10 76,-30 56,-60 C50,-30 30,-10 8,0 Z" fill="url(#gold)" {S}/>'
             f'<rect x="-40" y="16" width="80" height="16" rx="4" fill="url(#gold)" {S}/>'
             f'<path d="M-10,32 L-26,74 H26 L10,32 Z" fill="url(#gold)" {S}/>', x, y, s)

def stars_field(pts):
    return "".join(star(px, py, r, 4, "silver", 0.3) for px, py, r in pts)

def red_star_planet(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r * 1.5}" fill="url(#glow)" opacity="0.6"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#redstar)" {S}/>')

# ---------------------------------------------------------------- icônes
ICONS = {
    # tronc
    "gm_revelation": frame_sun() + halo(188, 160, 104) + cross(188, 176, 1.12) + stars_field([(116, 106, 13), (262, 116, 11), (126, 240, 9), (252, 236, 8)]),
    # politique
    "gm_elvita": frame_laurel("innerblue", "blue") + globe(188, 166, 84)
                 + f'<ellipse cx="188" cy="166" rx="128" ry="28" fill="none" stroke="{INK}" stroke-width="16" transform="rotate(-18 188 166)"/>'
                 + f'<ellipse cx="188" cy="166" rx="128" ry="28" fill="none" stroke="url(#gold)" stroke-width="10" transform="rotate(-18 188 166)"/>' + star(188, 72, 18),
    "gm_droit_divin": frame_ring("innerblue") + halo(188, 118, 82) + crown(188, 200, 1.12) + fleur(188, 92, 0.52),
    "gm_cinquante_engagements": frame_laurel("inner", "red") + scroll(188, 166, "50", 1.08),
    "gm_zero_parrainage": frame_shield("innerblue") + ballot(188, 196),
    "gm_villeneuve_esclapon": frame_shield("innerred") + tower(146, 262, 54, 126) + tower(230, 262, 54, 126) + tower(188, 262, 64, 172, "gold")
                              + f'<path d="M174,264 V228 Q188,210 202,228 V264 Z" fill="#14100a"/>' + f'<path d="M188,76 V44 L214,52 L188,60" fill="url(#red)" {S}/>',
    "gm_dernier_pape": frame_ring("innerred") + key(188, 170, 180 - 38) + key(188, 170, 180 + 38, "silver") + tiara(188, 176, 1.05),
    "gm_rompre_allies": frame_shield("inner") + chain_broken(188, 176),
    "gm_sacre": frame_laurel("innerred", "blue") + cathedral(188, 198, 0.82) + crown(188, 84, 0.68),
    # mystique
    "gm_aldebaran": frame_ring("innerblue") + stars_field([(116, 116, 10), (262, 120, 8), (136, 246, 7), (256, 246, 9)]) + red_star_planet(214, 128, 50) + saucer(158, 224, 0.62),
    "gm_vierge_serres": frame_ring("innerblue") + f'<rect x="164" y="50" width="48" height="206" fill="url(#beam)"/>' + halo(188, 140, 80)
                        + f'<path d="M78,266 L140,192 L176,224 L224,174 L298,266 Z" fill="url(#bronze2)" {S}/>' + star(188, 76, 15, 4, "silver", 0.3),
    "gm_nostradamus": frame_laurel("inner", "red") + book(188, 200, 0.95) + halo(188, 112, 50)
                      + f'<ellipse cx="188" cy="112" rx="40" ry="23" fill="url(#cloth)" {S}/><circle cx="188" cy="112" r="14" fill="url(#blue)" {S}/><circle cx="188" cy="112" r="6" fill="{INK}"/>',
    "gm_merlin": frame_ring("innergreen") + wizard_hat(188, 170, 1.08),
    "gm_telepathie": frame_ring("innerblue") + head_waves(166, 178, 1.05),
    "gm_agartha": frame_shield("inner") + tunnel(188, 198),
    # industrie
    "gm_cite_de_lumiere": frame_laurel("innerblue", "blue") + city(188, 182),
    "gm_societe_elvita": frame_ring("inner") + arc_triomphe(180, 166, 0.95) + coins(262, 262, 0.8),
    "gm_queyras": frame_shield("innerblue") + fort_mountain(188, 198),
    "gm_mobilisation_sacree": frame_ring() + gear(188, 172, 100) + cross(188, 172, 0.5),
    "gm_toubab_dialaw": frame_ring("innerblue") + palm(188, 188),
    # militaire
    "gm_armee_de_la_paix": frame_laurel("inner", "blue", back_rifles()) + helmet(184, 176, 1.0),
    "gm_flute_de_pan": frame_ring() + flute(176, 186, 0.98) + note(272, 118, 0.85) + note(108, 108, 0.65),
    "gm_vaisseaux_dores": frame_ring("innerblue") + stars_field([(114, 104, 10), (262, 100, 8), (120, 220, 6)]) + saucer(188, 132, 1.12, beam=True),
    "gm_marche_pacifique": frame_laurel("inner", None, back_swords()) + dove(196, 176, 1.0),
    "gm_deesse_quatre_doigts": frame_ring("innerblue") + halo(188, 140, 86) + hand4(188, 172, 1.05) + waves(256),
    "gm_hommes_verts": frame_shield("innerblue") + stars_field([(126, 92, 9), (250, 98, 8), (130, 230, 6)]) + green_man(188, 178, 1.08),
    # conquête
    "gm_croisade_paix": frame_sun("innerblue") + globe(188, 190, 80) + crown(188, 98, 0.62),
    "gm_paix_voisins": frame_laurel("inner", "red", back_swords()) + dove(196, 176, 0.95),
    "gm_paix_albion": frame_ring("innerblue") + waves(262) + anchor(164, 184, 0.95) + dove(232, 116, 0.62),
    "gm_paix_mediterranee": frame_ring("innerblue") + waves(262) + column(158, 172, 0.92) + dove(234, 120, 0.62),
    "gm_paix_ours_rouge": frame_ring("innerred") + star(160, 190, 74, fill="red", inner=0.42) + dove(232, 118, 0.62),
    "gm_paix_nouveau_monde": frame_ring("innerblue") + mountain_lake(188, 196) + saucer(188, 94, 0.5),
    "gm_paix_soleil_levant": frame_ring() + rising_sun(188, 220) + dove(196, 136, 0.7),
    "gm_paix_universelle": frame_laurel("innerblue", "blue") + globe(188, 188, 78) + dove(198, 112, 0.66),
    "gm_paix_dans_le_monde": frame_sun("innerblue") + halo(188, 172, 112) + dove(198, 190, 1.18, fill="gold"),
    "gm_cap_aldebaran": frame_ring("innerblue") + stars_field([(108, 214, 8), (150, 108, 7), (254, 236, 9), (118, 146, 5)]) + red_star_planet(240, 112, 42)
                        + f'<path d="M110,260 Q150,240 170,214" fill="none" stroke="#ffe9a0" stroke-width="5" stroke-dasharray="10 8"/>' + g(saucer(0, 0, 0.6), 168, 206, 1, -22, shine=False),
}

# ================================================================ v3 : branches politique et militaire (42 icônes)
# Dégradés supplémentaires, ajoutés dans le corps des seules nouvelles icônes.
XDEFS = "<defs>" + "".join([
    lin("olive", [(0, "#c4c088"), (0.3, "#85824a"), (0.6, "#525028"), (0.8, "#6c6a38"), (1, "#26250f")]),
    lin("steel", [(0, "#e6ebf0"), (0.3, "#a3acb6"), (0.6, "#5e6772"), (0.8, "#828b96"), (1, "#2a3036")]),
    lin("concrete", [(0, "#ece4d0"), (0.5, "#aaa28c"), (1, "#5c5646")]),
]) + "</defs>"

def mir(content):
    """Miroir horizontal autour de x=0 (coordonnées locales)."""
    return f'<g transform="scale(-1,1)">{content}</g>'

def flip(content, x):
    """Miroir horizontal autour de la verticale x (coordonnées de la toile)."""
    return f'<g transform="translate({x},0) scale(-1,1) translate({-x},0)">{content}</g>'

def in_disc(content, r, cx=188, cy=172):
    cid = f"d{next(_ids)}"
    return f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#{cid})">{content}</g>'

def sea(y, r, light="#a8c4e0", opacity=1):
    """Mer bleue à crête ondulée, découpée au disque intérieur du cadre."""
    top = f"M40,{y} " + " ".join(f"q12,-10 24,0" for _ in range(13)) + " V360 H40 Z"
    return in_disc(f'<path d="{top}" fill="url(#blue)" opacity="{opacity}" {S}/>'
                   + f'<path d="M58,{y + 20} q12,-8 24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0" fill="none" stroke="{light}" stroke-width="3" opacity="0.8"/>', r)

def halo_ring(x, y, rx, ry):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="13"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="none" stroke="url(#gold)" stroke-width="7"/>')

def roundel(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#blue)" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.64:.1f}" fill="#f4f0e4" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.32:.1f}" fill="url(#red)" stroke="{INK}" stroke-width="1.5"/>')

# ---------------------------------------------------------------- symboles v3 (politique)
def council(x, y, s=1.0):
    """Conseil des sages : trois sages encapuchonnés derrière une table ronde vue de face."""
    def sage(px, py, robe, k=1.0):
        return g(f'<path d="M-26,-30 C-30,-78 30,-78 26,-30 Z" fill="url(#{robe})" {S}/>'
                 f'<path d="M-38,40 C-40,4 -32,-26 0,-30 C32,-26 40,4 38,40 Z" fill="url(#{robe})" {S}/>'
                 f'<ellipse cx="0" cy="-44" rx="13" ry="15" fill="url(#cloth)" {S}/>'
                 f'<path d="M-13,-42 Q0,-2 13,-42 Q0,-34 -13,-42 Z" fill="url(#silver)" {S}/>'
                 f'<path d="M-10,-24 L0,30 L10,-24" fill="none" stroke="#f0d080" stroke-width="5"/>', px, py, k)
    c = (sage(-64, -4, "blue") + sage(64, -4, "green") + sage(0, -14, "red", 1.14)
         + f'<rect x="-98" y="36" width="16" height="56" fill="url(#bronze2)" {S}/><rect x="82" y="36" width="16" height="56" fill="url(#bronze2)" {S}/>'
         + f'<path d="M-14,50 H14 V92 H-14 Z" fill="url(#bronze2)" {S}/>'
         + f'<path d="M-114,22 V40 Q0,66 114,40 V22 Z" fill="url(#bronze2)" {S}/>'
         + f'<ellipse cx="0" cy="22" rx="114" ry="22" fill="url(#bronze)" {S}/>'
         + f'<ellipse cx="0" cy="20" rx="90" ry="12" fill="none" stroke="#f2d9a8" stroke-width="2" opacity="0.5"/>')
    return f'<g transform="translate({x},{y}) scale({s})">{c}</g>'

def temple(x, y, s=1.0):
    """Ministère : façade à colonnes et fronton."""
    cols = "".join(f'<rect x="{px - 11}" y="-36" width="22" height="92" fill="url(#silver)" {S}/>'
                   f'<line x1="{px - 3}" y1="-32" x2="{px - 3}" y2="52" stroke="#6d7176" stroke-width="2"/><line x1="{px + 4}" y1="-32" x2="{px + 4}" y2="52" stroke="#6d7176" stroke-width="2"/>'
                   f'<rect x="{px - 16}" y="-44" width="32" height="10" fill="url(#silver)" {S}/>' for px in (-66, -22, 22, 66))
    c = (f'<rect x="-86" y="-42" width="172" height="98" fill="#1c140b"/>' + cols
         + f'<rect x="-100" y="-62" width="200" height="20" fill="url(#silver)" {S}/>'
         + f'<path d="M-112,-62 L0,-108 L112,-62 Z" fill="url(#silver)" {S}/>'
         + f'<path d="M-76,-68 L0,-98 L76,-68 Z" fill="#9a9ea4" stroke="#55595e" stroke-width="2.5"/>'
         + f'<rect x="-100" y="56" width="200" height="13" fill="url(#silver)" {S}/>'
         + f'<rect x="-112" y="69" width="224" height="14" fill="url(#silver)" {S}/>')
    return g(c, x, y, s)

def scales(x, y, s=1.0):
    """Balance de la justice, en or."""
    def chains(px):
        d = f"M{px},-72 L{px - 32},6 M{px},-72 L{px + 32},6"
        return f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="6"/><path d="{d}" fill="none" stroke="#e2b54c" stroke-width="3"/>'
    pan = lambda px: f'<path d="M{px - 40},4 Q{px},46 {px + 40},4 Z" fill="url(#gold)" {S}/>'
    c = (chains(-80) + chains(80) + pan(-80) + pan(80)
         + f'<rect x="-8" y="-86" width="16" height="164" fill="url(#gold)" {S}/>'
         + f'<rect x="-96" y="-84" width="192" height="14" rx="7" fill="url(#gold)" {S}/>'
         + f'<circle cx="-82" cy="-74" r="7" fill="url(#gold)" {S}/><circle cx="82" cy="-74" r="7" fill="url(#gold)" {S}/>'
         + f'<circle cx="0" cy="-96" r="13" fill="url(#gold)" {S}/>'
         + f'<path d="M-60,98 Q-54,70 0,70 Q54,70 60,98 Z" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, shine=False)

def parchment(x, y, s=1.0, seal=True):
    """Parchemin (décret, traité) avec rouleau en haut et sceau de cire rouge."""
    c = (f'<path d="M-62,-86 H62 V70 Q40,82 20,72 Q0,62 -20,74 Q-40,84 -62,72 Z" fill="url(#cloth)" {S}/>'
         + "".join(f'<line x1="-44" y1="{-58 + k * 16}" x2="{44 if k % 3 != 2 else 16}" y2="{-58 + k * 16}" stroke="#8a7550" stroke-width="3"/>' for k in range(6))
         + f'<rect x="-74" y="-98" width="148" height="20" rx="10" fill="url(#bronze)" {S}/>')
    if seal:
        c += (f'<path d="M16,40 L0,94 L14,86 L22,98 L32,46 Z" fill="url(#red)" {S}/>'
              f'<path d="M40,40 L56,94 L42,86 L34,98 L24,46 Z" fill="url(#red)" {S}/>'
              + star(28, 38, 28, 14, "red", 0.86)
              + f'<circle cx="28" cy="38" r="16" fill="none" stroke="#3e0c08" stroke-width="3"/>'
              + star(28, 38, 9, 5, "gold", 0.45))
    return g(c, x, y, s)

def quill(x, y, r=0, s=1.0):
    """Plume d'oie : vexille argentée, rachis, bec doré."""
    barbs = "".join(f'<path d="M0,{-96 + k * 24} L-16,{-78 + k * 24} M0,{-96 + k * 24} L16,{-78 + k * 24}" stroke="#6b7076" stroke-width="2"/>' for k in range(6))
    c = (f'<path d="M0,-122 C32,-84 28,0 5,54 L-5,54 C-28,0 -32,-84 0,-122 Z" fill="url(#silver)" {S}/>' + barbs
         + f'<line x1="0" y1="-112" x2="0" y2="56" stroke="#5c6066" stroke-width="3"/>'
         + f'<path d="M-5,52 L5,52 L4,90 L0,106 L-4,90 Z" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, r)

def factory(x, y, s=1.0):
    """Usine à toits en dents de scie, cheminées fumantes, fenêtres éclairées."""
    smoke = "".join(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="#8f897e" stroke="{INK}" stroke-width="2.5"/>'
                    for cx, cy, rr in ((38, -112, 14), (50, -128, 18), (72, -142, 16), (76, -96, 12), (90, -110, 15)))
    c = (smoke
         + f'<rect x="28" y="-104" width="22" height="100" fill="url(#bronze2)" {S}/><rect x="66" y="-88" width="22" height="84" fill="url(#bronze2)" {S}/>'
         + f'<rect x="26" y="-104" width="26" height="9" fill="url(#red)" {S}/><rect x="64" y="-88" width="26" height="9" fill="url(#red)" {S}/>'
         + f'<path d="M-108,74 V-8 L-74,-44 V-8 L-40,-44 V-8 L-6,-44 V-8 H108 V74 Z" fill="url(#silver)" {S}/>'
         + "".join(f'<rect x="{wx}" y="{wy}" width="16" height="18" fill="#ffd86a" stroke="{INK}" stroke-width="2"/>' for wx in range(-94, 100, 28) for wy in (8, 40)))
    return g(c, x, y, s, shine=False)

def signpost(x, y, s=1.0):
    """Poteau indicateur de carrefour : flèche rouge à gauche, bleue à droite."""
    c = (f'<ellipse cx="0" cy="98" rx="92" ry="16" fill="url(#green)" {S}/>'
         + f'<rect x="-10" y="-104" width="20" height="204" fill="url(#bronze2)" {S}/>'
         + f'<path d="M-122,-50 L-92,-82 H26 V-18 H-92 Z" fill="url(#red)" {S}/>'
         + f'<path d="M-94,-50 H10" stroke="#f0c0a0" stroke-width="3" opacity="0.6"/>'
         + f'<path d="M122,16 L92,-16 H-26 V48 H92 Z" fill="url(#blue)" {S}/>'
         + f'<path d="M94,16 H-10" stroke="#c0d4ee" stroke-width="3" opacity="0.6"/>'
         + f'<circle cx="0" cy="-50" r="5" fill="url(#gold)" {S}/><circle cx="0" cy="16" r="5" fill="url(#gold)" {S}/>'
         + f'<path d="M-14,-104 L0,-120 L14,-104 Z" fill="url(#bronze)" {S}/>')
    return g(c, x, y, s, shine=False)

def sceptre(x, y, r, s=1.0):
    c = (f'<rect x="-7" y="-82" width="14" height="194" rx="5" fill="url(#gold)" {S}/>'
         f'<rect x="-11" y="-24" width="22" height="10" rx="3" fill="url(#gold)" {S}/><rect x="-11" y="66" width="22" height="10" rx="3" fill="url(#gold)" {S}/>'
         f'<circle cx="0" cy="-98" r="19" fill="url(#gold)" {S}/><path d="M-19,-98 H19 M0,-117 V-79" stroke="#7d5612" stroke-width="2.5"/>'
         f'<path d="M-5,-140 H5 V-130 H14 V-122 H5 V-117 H-5 V-122 H-14 V-130 H-5 Z" fill="url(#gold)" {S}/>'
         f'<circle cx="0" cy="118" r="10" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, r)

def phrygian(x, y, s=1.0):
    """Bonnet phrygien rouge, bande blanche, cocarde tricolore."""
    c = (f'<path d="M-80,54 C-88,0 -72,-62 -20,-86 C22,-106 74,-94 88,-56 C98,-28 84,-2 64,2 C70,-26 58,-46 36,-46 C56,-16 70,18 76,54 Z" fill="url(#red)" {S}/>'
         f'<path d="M36,-46 C8,-40 -12,-18 -22,14" fill="none" stroke="#3e0c08" stroke-width="3"/>'
         f'<path d="M-18,-76 C-40,-50 -52,-10 -50,30" fill="none" stroke="#3e0c08" stroke-width="3"/>'
         f'<path d="M-86,48 Q0,32 82,48 L84,76 Q0,60 -88,76 Z" fill="url(#cloth)" {S}/>'
         f'<circle cx="-46" cy="36" r="24" fill="url(#blue)" {S}/><circle cx="-46" cy="36" r="15" fill="#f4f0e4" {S}/><circle cx="-46" cy="36" r="7" fill="url(#red)" {S}/>')
    return g(c, x, y, s)

def throne(x, y, s=1.0):
    """Trône royal : dossier cintré doré, garniture rouge, accoudoirs, pieds."""
    c = (f'<path d="M-56,44 V-58 Q-56,-106 0,-116 Q56,-106 56,-58 V44 Z" fill="url(#gold)" {S}/>'
         f'<path d="M-40,40 V-52 Q-40,-88 0,-98 Q40,-88 40,-52 V40 Z" fill="url(#red)" {S}/>'
         + star(0, -46, 20, 5, "gold", 0.45)
         + f'<path d="M-66,76 V112 H-50 V76 Z" fill="url(#gold)" {S}/><path d="M50,76 V112 H66 V76 Z" fill="url(#gold)" {S}/>'
         f'<path d="M-72,28 H72 L66,56 H-66 Z" fill="url(#red)" {S}/>'
         f'<rect x="-78" y="54" width="156" height="22" rx="3" fill="url(#gold)" {S}/>'
         f'<rect x="-88" y="-4" width="26" height="62" rx="5" fill="url(#gold)" {S}/><rect x="62" y="-4" width="26" height="62" rx="5" fill="url(#gold)" {S}/>'
         f'<circle cx="-75" cy="-8" r="11" fill="url(#gold)" {S}/><circle cx="75" cy="-8" r="11" fill="url(#gold)" {S}/>'
         f'<circle cx="-56" cy="-60" r="9" fill="url(#gold)" {S}/><circle cx="56" cy="-60" r="9" fill="url(#gold)" {S}/>')
    return g(c, x, y, s)

def ballot_star(x, y):
    """Urne frappée d'une étoile, bulletin glissé dans la fente."""
    return g(f'<path d="M-30,-104 L34,-96 L26,-20 L-38,-28 Z" fill="url(#cloth)" {S}/>'
             f'<path d="M-20,-86 L20,-82 M-22,-72 L18,-68 M-24,-58 L10,-55" stroke="#8a7550" stroke-width="3"/>'
             f'<rect x="-84" y="-30" width="168" height="114" fill="url(#bronze2)" {S}/>'
             f'<rect x="-84" y="-30" width="168" height="16" fill="url(#bronze)" {S}/>'
             f'<rect x="-42" y="-26" width="84" height="8" fill="#0c0905"/>'
             + star(0, 36, 40, 5, "gold", 0.45), x, y, shine=False)

def handshake(x, y, s=1.0):
    """Poignée de main : manche bleue et manche rouge, mains dorées jointes."""
    fingers = "".join(f'<ellipse cx="{fx}" cy="{fy}" rx="9" ry="24" transform="rotate(14 {fx} {fy})" fill="url(#gold)" {S}/>'
                      for fx, fy in ((-10, 0), (-24, 2), (-38, 3), (-51, 4)))
    c = (f'<path d="M-140,-22 L-66,-34 L-60,20 L-134,34 Z" fill="url(#blue)" {S}/>'
         f'<path d="M-74,-33 L-54,-36 L-48,20 L-68,22 Z" fill="url(#cloth)" {S}/>'
         f'<path d="M140,-22 L66,-34 L60,20 L134,34 Z" fill="url(#red)" {S}/>'
         f'<path d="M74,-33 L54,-36 L48,20 L68,22 Z" fill="url(#cloth)" {S}/>'
         f'<path d="M56,-36 C30,-46 4,-44 -18,-34 L-22,22 C4,32 34,28 52,18 Z" fill="url(#gold)" {S}/>'
         f'<path d="M20,-16 C30,-10 40,-8 50,-10" fill="none" stroke="#7d5612" stroke-width="2.5"/>'
         f'<path d="M-58,-30 C-44,-36 -30,-36 -20,-32 L-20,20 C-34,26 -50,24 -54,18 Z" fill="url(#gold)" {S}/>'
         + fingers
         + f'<path d="M-52,-30 C-36,-52 -2,-58 18,-48 C24,-43 21,-35 12,-35 C-6,-35 -26,-29 -40,-18 Z" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, -8)

SH_SMALL = "M-50,-58 Q-25,-68 0,-58 Q25,-68 50,-58 V0 C50,40 24,62 0,74 C-24,62 -50,40 -50,0 Z"
def small_shield(x, y, s, fill, charge=""):
    """Écu bordé d'or, avec une charge facultative (dessinée en coordonnées locales)."""
    return g(f'<path d="{SH_SMALL}" fill="url(#gold)" {S}/>'
             f'<path d="{SH_SMALL}" transform="scale(0.8) translate(0,-2)" fill="url(#{fill})" {S}/>' + charge, x, y, s)

BOLT = f'<path d="M14,-62 L-28,6 L-4,6 L-18,60 L30,-12 L6,-12 L22,-62 Z" fill="url(#gold)" {S}/>'
STRIPES = "".join(f'<rect x="-36" y="{yy}" width="72" height="9" fill="#e8ecf0" stroke="{INK}" stroke-width="2"/>' for yy in (-34, -10, 14))

# ---------------------------------------------------------------- symboles v3 (militaire)
def baton(x, y, r, s=1.0):
    """Bâton de maréchal : velours bleu semé d'or, embouts dorés."""
    c = (f'<rect x="-12" y="-100" width="24" height="200" rx="6" fill="url(#blue)" {S}/>'
         + "".join(f'<circle cx="{px}" cy="{yy}" r="4" fill="url(#gold)" stroke="{INK}" stroke-width="1.5"/>' for yy in range(-74, 80, 26) for px in (-4, 4) if (yy // 26 + (px > 0)) % 2 == 0)
         + f'<rect x="-15" y="-110" width="30" height="24" rx="5" fill="url(#gold)" {S}/>'
         + f'<rect x="-15" y="86" width="30" height="24" rx="5" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, r)

def eagle(x, y, s=1.0):
    """Aigle impériale dorée, ailes déployées, tête tournée à droite."""
    wing = ("M-8,-8 C-30,-30 -62,-62 -94,-92 C-92,-78 -98,-72 -102,-64 C-92,-62 -90,-56 -96,-46 "
            "C-84,-46 -82,-38 -88,-28 C-74,-30 -68,-22 -72,-12 C-52,-14 -30,-2 -10,14 Z")
    c = (f'<path d="{wing}" fill="url(#gold)" {S}/><path d="{wing}" transform="scale(-1,1)" fill="url(#gold)" {S}/>'
         f'<path d="M-30,-22 L-80,-64 M-34,-10 L-80,-38 M30,-22 L80,-64 M34,-10 L80,-38" stroke="#7d5612" stroke-width="2.5"/>'
         f'<path d="M-12,44 L-22,72 L0,62 L22,72 L12,44 Z" fill="url(#gold)" {S}/>'
         f'<path d="M-17,-12 C-22,20 -14,40 0,50 C14,40 22,20 17,-12 C10,-24 -10,-24 -17,-12 Z" fill="url(#gold)" {S}/>'
         f'<path d="M-8,-18 C-10,-42 14,-50 20,-36 L34,-32 L20,-24 C14,-16 0,-14 -8,-18 Z" fill="url(#gold)" {S}/>'
         f'<circle cx="9" cy="-34" r="3" fill="{INK}"/>')
    return g(c, x, y, s)

def standard(x, y, s=1.0):
    """Étendard à aigle : hampe, aigle sur socle, drapeau tricolore frangé d'or."""
    def stripe(x0, x1, fill):
        top = [(px, -58 + 7 * math.sin(px / 18)) for px in range(x0, x1 + 1, 4)]
        bot = [(px, 42 + 7 * math.sin(px / 18)) for px in range(x1, x0 - 1, -4)]
        pts = " ".join(f"{px},{py:.1f}" for px, py in top + bot)
        return f'<polygon points="{pts}" fill="{fill}" {S}/>'
    fringe = " ".join(f"{px},{48 + 7 * math.sin(px / 18):.1f}" for px in range(0, 121, 4))
    c = (f'<rect x="-14" y="-78" width="14" height="190" rx="4" fill="url(#bronze2)" {S}/>'
         + f'<polyline points="{fringe}" fill="none" stroke="{INK}" stroke-width="12"/><polyline points="{fringe}" fill="none" stroke="url(#gold)" stroke-width="7" stroke-dasharray="4 2"/>'
         + stripe(0, 40, "url(#blue)") + stripe(40, 80, "#f1ece0") + stripe(80, 120, "url(#red)")
         + f'<rect x="-26" y="-92" width="38" height="16" rx="3" fill="url(#gold)" {S}/>'
         + eagle(-7, -142, 0.74))
    return f'<g transform="translate({x},{y}) scale({s})">{c}</g>'

def field_gun(x, y, s=1.0):
    """Canon de campagne de profil : affût, bouclier, tube pointé vers le haut, roue à rayons."""
    spokes = "".join(f'<line x1="0" y1="24" x2="{48 * math.cos(math.radians(a)):.1f}" y2="{24 + 48 * math.sin(math.radians(a)):.1f}" stroke="{INK}" stroke-width="8"/>'
                     f'<line x1="0" y1="24" x2="{48 * math.cos(math.radians(a)):.1f}" y2="{24 + 48 * math.sin(math.radians(a)):.1f}" stroke="#c19050" stroke-width="4"/>' for a in range(0, 360, 30))
    c = (f'<path d="M-6,-6 L-124,62 L-114,76 L10,10 Z" fill="url(#olive)" {S}/>'
         + f'<rect x="-36" y="-36" width="176" height="18" rx="3" transform="rotate(-24 0 -26)" fill="url(#olive)" {S}/>'
         + f'<rect x="126" y="-40" width="20" height="26" rx="3" transform="rotate(-24 0 -26)" fill="url(#olive)" {S}/>'
         + f'<path d="M-30,-76 L18,-94 L36,-4 L-12,8 Z" fill="url(#olive)" {S}/>'
         + spokes
         + f'<circle cx="0" cy="24" r="56" fill="none" stroke="{INK}" stroke-width="18"/><circle cx="0" cy="24" r="56" fill="none" stroke="url(#bronze)" stroke-width="12"/>'
         + f'<circle cx="0" cy="24" r="12" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, shine=False)

def tank(x, y, s=1.0):
    """Char de profil : chenille, galets, caisse, tourelle et canon, étoile dorée."""
    wheels = "".join(f'<circle cx="{px}" cy="32" r="14" fill="url(#olive)" {S}/><circle cx="{px}" cy="32" r="4" fill="{INK}"/>' for px in range(-84, 85, 28))
    c = (f'<path d="M-112,8 H112 Q132,32 110,56 H-110 Q-132,32 -112,8 Z" fill="#2a241a" {S}/>'
         + f'<path d="M-112,8 H112 Q132,32 110,56 H-110 Q-132,32 -112,8 Z" fill="none" stroke="#6a5e48" stroke-width="3" stroke-dasharray="6 6"/>'
         + wheels
         + f'<path d="M-122,12 L-106,-20 H98 L126,12 Z" fill="url(#olive)" {S}/>'
         + f'<rect x="44" y="-50" width="88" height="12" fill="url(#olive)" {S}/><rect x="124" y="-54" width="14" height="20" rx="2" fill="url(#olive)" {S}/>'
         + f'<path d="M-60,-20 L-46,-58 H32 L52,-20 Z" fill="url(#olive)" {S}/>'
         + f'<path d="M-22,-58 V-70 H8 V-58 Z" fill="url(#olive)" {S}/>'
         + star(-6, -38, 13, 5, "gold", 0.45))
    return g(c, x, y, s, shine=False)

def bunker(x, y, s=1.0):
    """Casemate en béton (bloc à embrasure et cloche) sur un mur fortifié, devant une ligne de dents de dragon."""
    teeth = "".join(f'<path d="M{px - 18},96 L{px},62 L{px + 18},96 Z" fill="url(#concrete)" {S}/>' for px in (-92, -46, 0, 46, 92))
    c = (f'<path d="M-118,60 V-6 H-104 V-20 H-88 V-6 H-72 V-20 H-56 V-6 H56 V-20 H72 V-6 H88 V-20 H104 V-6 H118 V60 Z" fill="url(#concrete)" {S}/>'
         + f'<path d="M-118,22 H118" stroke="#6a6454" stroke-width="3"/>'
         + f'<path d="M26,-40 C26,-80 82,-80 82,-40 Z" fill="url(#steel)" {S}/><rect x="36" y="-62" width="36" height="7" fill="#0c0905"/>'
         + f'<path d="M-88,62 L-78,-40 H86 L96,62 Z" fill="url(#concrete)" {S}/>'
         + f'<path d="M-80,-28 H88" stroke="#f4eee0" stroke-width="3" opacity="0.6"/>'
         + f'<path d="M-66,0 H40 L34,18 H-60 Z" fill="#0c0905" {S}/>'
         + f'<rect x="-36" y="2" width="44" height="10" fill="url(#steel)" stroke="{INK}" stroke-width="2"/>'
         + f'<path d="M-84,40 H92" stroke="#6a6454" stroke-width="3"/>'
         + teeth)
    return g(c, x, y, s, shine=False)

def parachute(x, y, s=1.0):
    """Parachute dont le parachutiste porte des ailes d'ange."""
    canopy = "M-104,-24 C-104,-128 104,-128 104,-24 Q78,-38 52,-24 Q26,-38 0,-24 Q-26,-38 -52,-24 Q-78,-38 -104,-24 Z"
    wing = ("M-6,58 C-30,30 -72,22 -110,32 C-98,40 -102,48 -90,52 C-98,60 -92,68 -80,68 "
            "C-86,78 -76,84 -64,82 C-54,90 -32,86 -8,76 Z")
    lines = "".join(f'<line x1="{px}" y1="-26" x2="0" y2="50" stroke="#e8dcc0" stroke-width="2"/>' for px in (-104, -52, 0, 52, 104))
    c = (f'<path d="{canopy}" fill="url(#cloth)" {S}/>'
         + f'<path d="M-52,-24 C-52,-80 -30,-112 0,-116 C30,-112 52,-80 52,-24 Q26,-38 0,-24 Q-26,-38 -52,-24 Z" fill="url(#blue)" {S}/>'
         + f'<path d="M0,-24 V-116" stroke="{INK}" stroke-width="3"/>'
         + lines
         + f'<path d="{wing}" fill="url(#silver)" {S}/><path d="{wing}" transform="scale(-1,1)" fill="url(#silver)" {S}/>'
         + f'<path d="M-30,46 C-56,40 -84,40 -100,44 M-30,62 C-50,60 -72,62 -84,64 M30,46 C56,40 84,40 100,44 M30,62 C50,60 72,62 84,64" fill="none" stroke="#5c6066" stroke-width="2"/>'
         + f'<path d="M-13,56 L-17,100 H17 L13,56 Z" fill="url(#blue)" {S}/>'
         + f'<circle cx="0" cy="44" r="12" fill="url(#cloth)" {S}/>')
    return g(c, x, y, s, shine=False)

ANGEL_WING = ("M-12,-40 C-40,-64 -92,-80 -136,-72 C-126,-62 -130,-56 -120,-50 C-128,-42 -122,-34 -110,-32 "
              "C-114,-22 -106,-16 -94,-16 C-96,-6 -86,0 -74,-2 C-72,6 -58,10 -46,6 C-36,12 -24,10 -12,6 Z")
def plane_top(x, y, r=0, s=1.0, angel=False, fill="silver"):
    """Avion à hélice vu de dessus (nez vers le haut) ; ailes d'ange en option."""
    fus = "M0,-108 C12,-104 14,-84 14,-56 L9,60 L4,92 H-4 L-9,60 L-14,-56 C-14,-84 -12,-104 0,-108 Z"
    tail = "M-5,62 L-44,76 L-44,90 L-4,88 Z"
    if angel:
        wings = (f'<path d="{ANGEL_WING}" fill="url(#silver)" {S}/><path d="{ANGEL_WING}" transform="scale(-1,1)" fill="url(#silver)" {S}/>'
                 + "".join(f'<path d="{d}" transform="scale({k},1)" fill="none" stroke="#5c6066" stroke-width="2.5"/>' for k in (1, -1)
                           for d in ("M-18,-30 C-50,-48 -92,-58 -124,-58", "M-18,-14 C-46,-26 -76,-30 -102,-24", "M-18,0 C-36,-4 -54,-6 -70,-4")))
    else:
        wing = "M-13,-40 L-112,-12 Q-118,2 -106,8 L-12,4 Z"
        wings = (f'<path d="{wing}" fill="url(#{fill})" {S}/><path d="{wing}" transform="scale(-1,1)" fill="url(#{fill})" {S}/>'
                 + roundel(-72, -8, 12) + roundel(72, -8, 12))
    c = (wings + f'<path d="{tail}" fill="url(#{fill})" {S}/><path d="{tail}" transform="scale(-1,1)" fill="url(#{fill})" {S}/>'
         + f'<path d="{fus}" fill="url(#{fill})" {S}/>'
         + f'<ellipse cx="0" cy="-46" rx="7" ry="16" fill="url(#blue)" {S}/>'
         + f'<ellipse cx="0" cy="-110" rx="40" ry="6" fill="#e8e8e0" opacity="0.55" stroke="{INK}" stroke-width="2"/>'
         + f'<circle cx="0" cy="-108" r="7" fill="url(#gold)" {S}/>')
    return g(c, x, y, s, r, shine=False)

def jet_top(x, y, r=0, s=1.0):
    """Chasseur vu de dessus, ailes en flèche, nez vers le haut."""
    fus = "M0,-112 C10,-96 14,-70 14,-30 L12,70 L6,96 H-6 L-12,70 L-14,-30 C-14,-70 -10,-96 0,-112 Z"
    wing = "M-13,-28 L-104,32 L-104,46 L-12,30 Z"
    tail = "M-8,64 L-44,90 L-44,100 L-6,94 Z"
    c = (f'<path d="{wing}" fill="url(#silver)" {S}/><path d="{wing}" transform="scale(-1,1)" fill="url(#silver)" {S}/>'
         f'<path d="{tail}" fill="url(#silver)" {S}/><path d="{tail}" transform="scale(-1,1)" fill="url(#silver)" {S}/>'
         f'<path d="{fus}" fill="url(#silver)" {S}/>'
         f'<ellipse cx="0" cy="-54" rx="7" ry="18" fill="url(#blue)" {S}/>'
         + roundel(-62, 26, 11) + roundel(62, 26, 11))
    return g(c, x, y, s, r, shine=False)

def bomber(x, y, s=1.0):
    """Bombardier bimoteur de profil, nez vitré à gauche."""
    c = (f'<path d="M-124,2 C-124,-16 -108,-24 -84,-24 L84,-18 L110,-56 L128,-56 L122,-14 L118,4 C70,14 -70,18 -112,14 C-120,12 -124,8 -124,2 Z" fill="url(#steel)" {S}/>'
         f'<path d="M-124,2 C-124,-16 -110,-23 -96,-24 L-92,12 C-104,13 -116,10 -122,6 Z" fill="url(#blue)" {S}/>'
         f'<path d="M-110,-20 L-108,10 M-102,-23 L-100,12" stroke="#c0d4ee" stroke-width="2"/>'
         f'<path d="M-66,-22 Q-56,-38 -38,-23 Z" fill="url(#blue)" {S}/>'
         f'<ellipse cx="104" cy="-14" rx="30" ry="6" fill="url(#steel)" {S}/>'
         f'<ellipse cx="-4" cy="-2" rx="78" ry="7" fill="url(#steel)" {S}/>'
         f'<path d="M-52,-4 C-52,-14 -20,-16 4,-10 V16 C-20,18 -52,14 -52,4 Z" fill="url(#steel)" {S}/>'
         f'<ellipse cx="-58" cy="0" rx="5" ry="34" fill="#e8e8e0" opacity="0.55" stroke="{INK}" stroke-width="2"/>'
         f'<circle cx="-56" cy="0" r="6" fill="url(#gold)" {S}/>'
         + roundel(52, -4, 12))
    return g(c, x, y, s, shine=False)

def bomb(x, y, s=1.0, r=0):
    return g(f'<path d="M-7,-16 L-13,-30 H13 L7,-16 Z" fill="url(#steel)" {S}/>'
             f'<path d="M0,26 C11,22 13,4 11,-8 L7,-18 H-7 L-11,-8 C-13,4 -11,22 0,26 Z" fill="url(#steel)" {S}/>'
             f'<path d="M-11,-2 H11" stroke="#c99a38" stroke-width="3"/>', x, y, s, r, shine=False)

def hangar(x, y, s=1.0):
    """Hangar en demi-lune et manche à air rayée."""
    sock = ""
    xs = [100, 84, 68, 52, 38]
    for i in range(4):
        x0, x1 = xs[i], xs[i + 1]
        h0, h1 = 13 - i * 2.2, 13 - (i + 1) * 2.2
        col = "url(#red)" if i % 2 == 0 else "#f1ece0"
        sock += f'<path d="M{x0},{-72 - h0:.1f} L{x1},{-70 - h1:.1f} L{x1},{-70 + h1:.1f} L{x0},{-72 + h0:.1f} Z" fill="{col}" {S}/>'
    c = (f'<path d="M-112,64 V22 A86,80 0 0 1 60,22 V64 Z" fill="url(#silver)" {S}/>'
         + f'<path d="M-96,64 V24 A70,66 0 0 1 44,24" fill="none" stroke="#6d7176" stroke-width="3"/>'
         + f'<path d="M-70,64 V20 A44,40 0 0 1 18,20 V64 Z" fill="#1c140b" {S}/>'
         + f'<path d="M-48,64 V8 M-26,64 V-2 M-4,64 V8" stroke="#3a2e20" stroke-width="3"/>'
         + f'<rect x="-122" y="62" width="244" height="14" fill="url(#bronze)" {S}/>'
         + f'<rect x="98" y="-90" width="8" height="154" fill="url(#silver)" {S}/>'
         + f'<circle cx="102" cy="-92" r="6" fill="url(#gold)" {S}/>' + sock)
    return g(c, x, y, s, shine=False)

def radar(x, y, s=1.0):
    """Antenne radar parabolique sur pied, ondes rayonnantes dorées."""
    fx, fy = 24, -70
    arcs = ""
    for k, rr in enumerate((30, 52, 74)):
        a1, a2 = math.radians(-118), math.radians(8)
        d = f"M{fx + rr * math.cos(a1):.1f},{fy + rr * math.sin(a1):.1f} A{rr},{rr} 0 0 1 {fx + rr * math.cos(a2):.1f},{fy + rr * math.sin(a2):.1f}"
        arcs += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="14"/><path d="{d}" fill="none" stroke="url(#gold)" stroke-width="8"/>'
    c = (f'<path d="M-44,96 L-26,40 H26 L44,96 Z" fill="url(#steel)" {S}/>'
         + f'<path d="M-34,46 L-24,4 H-10 L-16,46 Z" fill="url(#steel)" {S}/><path d="M34,46 L24,4 H10 L16,46 Z" fill="url(#steel)" {S}/>'
         + f'<ellipse cx="-12" cy="-22" rx="74" ry="44" transform="rotate(-35 -12 -22)" fill="url(#silver)" {S}/>'
         + f'<ellipse cx="-10" cy="-24" rx="58" ry="32" transform="rotate(-35 -10 -24)" fill="#8d939a" stroke="#55595e" stroke-width="2.5"/>'
         + f'<path d="M-44,8 L24,-58 M-58,-18 L4,-78" stroke="#55595e" stroke-width="2"/>'
         + f'<line x1="-10" y1="-24" x2="{fx}" y2="{fy}" stroke="{INK}" stroke-width="9"/><line x1="-10" y1="-24" x2="{fx}" y2="{fy}" stroke="url(#steel)" stroke-width="5"/>'
         + f'<circle cx="{fx}" cy="{fy}" r="9" fill="url(#gold)" {S}/>' + arcs)
    return g(c, x, y, s, shine=False)

def cloud(x, y, s=1.0):
    parts = ((-58, 8, 28), (-24, -10, 36), (18, -16, 40), (56, 0, 30), (-86, 20, 18), (84, 18, 20))
    base = '<rect x="-96" y="10" width="190" height="30" rx="15" fill="{}"/>'
    ink = base.format(INK).replace('x="-96" y="10" width="190" height="30"', 'x="-99" y="7" width="196" height="36"') + "".join(f'<circle cx="{px}" cy="{py}" r="{rr + 3}" fill="{INK}"/>' for px, py, rr in parts)
    body = base.format("#e8edf2") + "".join(f'<circle cx="{px}" cy="{py}" r="{rr}" fill="#f2f5f8"/>' for px, py, rr in parts)
    shade = '<path d="M-92,30 Q0,46 92,30 V38 Q0,48 -92,38 Z" fill="#b8c2cf"/>'
    return g(ink + body + shade, x, y, s, shine=False)

def rocket(x, y, r, s=1.0):
    """Fusée argentée à coiffe et ailerons rouges, flamme dorée."""
    fin = "M-20,22 L-48,74 L-18,62 Z"
    c = (f'<path d="M-16,62 Q0,140 16,62 Z" fill="url(#gold)" {S}/><path d="M-8,62 Q0,104 8,62 Z" fill="#fff6c8"/>'
         f'<path d="{fin}" fill="url(#red)" {S}/><path d="{fin}" transform="scale(-1,1)" fill="url(#red)" {S}/>'
         f'<path d="M0,-112 C28,-80 30,-30 22,66 H-22 C-30,-30 -28,-80 0,-112 Z" fill="url(#silver)" {S}/>'
         f'<path d="M0,-112 C14,-96 20,-82 23,-68 Q0,-60 -23,-68 C-20,-82 -14,-96 0,-112 Z" fill="url(#red)" {S}/>'
         f'<circle cx="0" cy="-26" r="15" fill="url(#gold)" {S}/><circle cx="0" cy="-26" r="9" fill="url(#blue)" {S}/>'
         f'<rect x="-4" y="30" width="8" height="44" fill="url(#red)" {S}/>')
    return g(c, x, y, s, r, shine=False)

def trident(x, y, s=1.0):
    """Trident de Neptune doré."""
    tips = "".join(f'<path d="M{px - 15},{ty + 30} L{px},{ty} L{px + 15},{ty + 30} L{px + 6},{ty + 26} L{px + 6},{ty + 30} H{px - 6} L{px - 6},{ty + 26} Z" fill="url(#gold)" {S}/>'
                   for px, ty in ((-50, -126), (0, -144), (50, -126)))
    c = (f'<rect x="-8" y="-40" width="16" height="164" rx="4" fill="url(#gold)" {S}/>'
         + f'<rect x="-6" y="-118" width="12" height="80" fill="url(#gold)" {S}/>'
         + f'<path d="M-56,-98 V-64 C-56,-40 -36,-30 0,-30 C36,-30 56,-40 56,-64 V-98 H44 V-64 C44,-50 30,-44 0,-44 C-30,-44 -44,-50 -44,-64 V-98 Z" fill="url(#gold)" {S}/>'
         + tips
         + f'<rect x="-12" y="-28" width="24" height="12" rx="3" fill="url(#gold)" {S}/>'
         + f'<rect x="-11" y="60" width="22" height="10" rx="3" fill="url(#gold)" {S}/>')
    return g(c, x, y, s)

def submarine(x, y, s=1.0):
    c = (f'<path d="M-126,4 C-120,-14 -96,-20 -60,-20 H84 C110,-20 128,-8 128,4 C128,16 110,24 84,24 H-60 C-96,24 -120,20 -126,4 Z" fill="url(#steel)" {S}/>'
         f'<path d="M-136,-14 L-122,4 L-136,22 Z" fill="url(#steel)" {S}/>'
         f'<path d="M-14,-20 L-6,-58 H34 L46,-20 Z" fill="url(#steel)" {S}/>'
         f'<rect x="10" y="-96" width="5" height="40" fill="url(#steel)" {S}/><rect x="10" y="-98" width="16" height="6" fill="url(#steel)" {S}/>'
         f'<rect x="-4" y="-50" width="36" height="5" fill="#3a3f45"/>'
         f'<rect x="58" y="-30" width="22" height="7" fill="url(#steel)" {S}/>')
    return g(c, x, y, s, shine=False)

def battleship(x, y, s=1.0):
    """Cuirassé de profil : coque, tourelles avant et arrière, superstructure, cheminée, mât."""
    def turret(px, d):
        return (f'<rect x="{px + (6 if d > 0 else -66)}" y="-28" width="60" height="6" fill="url(#steel)" {S}/>'
                f'<rect x="{px + (6 if d > 0 else -66)}" y="-38" width="60" height="6" fill="url(#steel)" {S}/>'
                f'<path d="M{px - 22},-14 L{px - 16},-42 H{px + 16} L{px + 22},-14 Z" fill="url(#steel)" {S}/>')
    c = (f'<line x1="-6" y1="-118" x2="-6" y2="-60" stroke="{INK}" stroke-width="5"/><line x1="-22" y1="-104" x2="10" y2="-104" stroke="{INK}" stroke-width="4"/>'
         + turret(46, 1) + turret(80, 1) + turret(-70, -1)
         + f'<path d="M-40,-14 V-46 H26 V-14 Z" fill="url(#steel)" {S}/>'
         + f'<path d="M-28,-46 V-76 H12 V-46 Z" fill="url(#steel)" {S}/>'
         + f'<path d="M-18,-76 V-92 H4 V-76 Z" fill="url(#steel)" {S}/>'
         + f'<path d="M28,-14 L32,-66 H52 L50,-14 Z" fill="url(#steel)" {S}/><rect x="30" y="-70" width="24" height="8" fill="#2a2a2a" {S}/>'
         + f'<path d="M-124,-16 H130 L112,28 H-104 Q-118,18 -124,-16 Z" fill="url(#steel)" {S}/>'
         + f'<path d="M-118,2 H120" stroke="#3a3f45" stroke-width="3"/>'
         + "".join(f'<circle cx="{px}" cy="-6" r="3" fill="#1a1a1a"/>' for px in range(-90, 100, 20)))
    return g(c, x, y, s, shine=False)

def carrier(x, y, s=1.0):
    c = (f'<path d="M-112,4 H120 L104,34 H-96 Z" fill="url(#steel)" {S}/>'
         f'<path d="M-132,-8 H134 L128,6 H-124 Z" fill="url(#steel)" {S}/>'
         f'<path d="M-110,-2 H118" stroke="#f1ece0" stroke-width="2" stroke-dasharray="12 8"/>'
         f'<path d="M54,-8 V-44 H84 V-8 Z" fill="url(#steel)" {S}/><path d="M60,-44 V-60 H78 V-44 Z" fill="url(#steel)" {S}/>'
         f'<line x1="69" y1="-60" x2="69" y2="-86" stroke="{INK}" stroke-width="4"/><line x1="58" y1="-76" x2="80" y2="-76" stroke="{INK}" stroke-width="3"/>'
         f'<rect x="60" y="-36" width="18" height="6" fill="#2a3036"/>'
         f'<path d="M-90,16 H80" stroke="#3a3f45" stroke-width="3"/>')
    return g(c, x, y, s, shine=False)

def shipyard(x, y, s=1.0):
    """Cale de construction : coque sur sa cale inclinée, grue à portique et crochet."""
    lattice = "".join(f'<path d="M-106,{yy} L-82,{yy - 22} M-82,{yy} L-106,{yy - 22}" stroke="{INK}" stroke-width="2.5"/>' for yy in range(84, -80, -22))
    hull = (f'<path d="M-98,-34 H80 L122,-54 Q112,-12 94,16 H-78 Q-98,4 -98,-34 Z" fill="url(#steel)" {S}/>'
            f'<path d="M-92,-2 H108 Q102,6 94,16 H-78 Q-90,8 -92,-2 Z" fill="url(#red)" {S}/>'
            f'<path d="M-98,-26 H84" stroke="#3a3f45" stroke-width="2.5"/>'
            + "".join(f'<circle cx="{px}" cy="-16" r="3.5" fill="#1a1a1a"/>' for px in range(-74, 90, 22)))
    shores = "".join(f'<line x1="{px}" y1="{96 - (px + 124) * 0.222 + 2:.0f}" x2="{px}" y2="{52 - px * 0.222:.0f}" stroke="{INK}" stroke-width="7"/>'
                     f'<line x1="{px}" y1="{96 - (px + 124) * 0.222 + 2:.0f}" x2="{px}" y2="{52 - px * 0.222:.0f}" stroke="#a97a40" stroke-width="3"/>' for px in (-56, -16, 24, 64))
    c = (f'<path d="M-104,-102 H72 V-90 H-104 Z" fill="url(#bronze2)" {S}/>'
         + f'<rect x="-108" y="-104" width="28" height="196" fill="none" stroke="{INK}" stroke-width="9"/><rect x="-108" y="-104" width="28" height="196" fill="none" stroke="url(#bronze)" stroke-width="5"/>'
         + lattice
         + f'<line x1="52" y1="-90" x2="52" y2="-32" stroke="{INK}" stroke-width="3"/>'
         + f'<path d="M46,-32 H58 V-22 Q58,-12 50,-14" fill="none" stroke="{INK}" stroke-width="4"/>'
         + f'<path d="M-124,98 L128,42 V104 H-124 Z" fill="url(#concrete)" {S}/>'
         + shores
         + f'<g transform="translate(6,40) rotate(-12.5)">{hull}</g>')
    return g(c, x, y, s, shine=False)

def speed_lines(pts, color="#e8dcc0"):
    return "".join(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="4" stroke-linecap="round" opacity="0.75"/>' for x1, y1, x2, y2 in pts)

# ---------------------------------------------------------------- icônes v3
def nx(body):
    return XDEFS + body

ICONS.update({
    # politique
    "gm_conseil_des_sages": nx(frame_ring("innerred") + halo(188, 150, 80) + council(188, 196, 0.8) + crown(188, 90, 0.34)),
    "gm_ministere_paix": nx(frame_laurel("innerblue", "blue") + temple(188, 200, 0.74) + dove(198, 104, 0.5)),
    "gm_conscription_sacree": nx(frame_ring("innerred") + rifle(188, 184, -38, 0.8) + rifle(188, 184, 38, 0.8) + helmet(186, 190, 0.9, HELMET_CROSS)),
    "gm_economie_de_lumiere": nx(frame_sun("inner") + halo(166, 148, 92) + gear(166, 148, 70) + star(166, 148, 30, 12, "gold", 0.6) + coins(206, 244, 0.9)),
    "gm_commerce_equitable": nx(frame_laurel("innergreen", "green") + scales(188, 168, 0.78)),
    "gm_haute_administration": nx(frame_shield("inner") + parchment(172, 184, 0.92) + quill(232, 150, 26, 0.78)),
    "gm_mobilisation_economique": nx(frame_ring("inner") + factory(194, 196, 0.78) + gear(132, 236, 40, "red")),
    "gm_choix_du_regime": nx(frame_shield("innergreen") + signpost(188, 176, 0.9)),
    "gm_monarchie_absolue": nx(frame_ring("innerred") + halo(188, 176, 80) + sceptre(196, 156, 28, 0.9) + crown(188, 204, 1.08)),
    "gm_republique_cosmique": nx(frame_laurel("innerblue", "red") + "".join(star(px, py, rr) for px, py, rr in ((120, 132, 11), (130, 98, 8), (252, 100, 9), (160, 84, 7), (262, 140, 7))) + phrygian(192, 184, 0.78)),
    "gm_cour_de_lumiere": nx(frame_sun("innerred") + halo(188, 150, 96) + throne(188, 194, 0.84) + crown(188, 88, 0.32)),
    "gm_referendum_cosmique": nx(frame_ring("innerblue") + stars_field([(110, 120, 10), (266, 120, 9), (112, 228, 7), (264, 230, 8), (188, 70, 6)]) + ballot_star(188, 194)),
    "gm_gouvernement_planetaire": nx(frame_sun("innerblue") + globe(188, 188, 68)
                                     + f'<ellipse cx="188" cy="188" rx="100" ry="22" fill="none" stroke="{INK}" stroke-width="14" transform="rotate(-14 188 188)"/>'
                                     + f'<ellipse cx="188" cy="188" rx="100" ry="22" fill="none" stroke="url(#gold)" stroke-width="8" transform="rotate(-14 188 188)"/>'
                                     + star(98, 206, 12) + crown(188, 104, 0.56)),
    "gm_ambassadeurs_lumiere": nx(frame_laurel("inner", "blue") + halo(188, 168, 80) + handshake(188, 176, 0.74)),
    "gm_benelux_lumiere": nx(frame_ring("innerblue") + halo(188, 104, 62) + halo_ring(188, 98, 46, 12)
                             + f'<rect x="96" y="188" width="184" height="16" rx="8" fill="url(#gold)" {S}/>'
                             + small_shield(122, 198, 0.62, "red", star(0, -4, 24))
                             + small_shield(254, 198, 0.62, "blue", STRIPES)
                             + small_shield(188, 186, 0.7, "gold", star(0, -4, 24, 5, "red"))),
    "gm_garanties_paix": nx(frame_ring("inner") + halo(188, 160, 96) + small_shield(188, 176, 1.38, "blue") + dove(196, 182, 0.5)),
    "gm_protectorats_lumiere": nx(frame_laurel("innerred", "red") + crown(188, 120, 0.56)
                                  + small_shield(140, 206, 0.5, "blue", star(0, -4, 24)) + small_shield(236, 206, 0.5, "green", star(0, -4, 24))
                                  + small_shield(188, 214, 0.56, "red", star(0, -4, 24))),
    "gm_conference_paix": nx(frame_shield("innerblue") + parchment(180, 206, 0.74) + quill(240, 198, 24, 0.64)
                             + flip(dove(142, 104, 0.36, branch=False), 142) + dove(238, 104, 0.36)),
    # militaire
    "gm_etat_major": nx(frame_laurel("innerred", "red") + baton(188, 184, -40, 0.82) + baton(188, 184, 40, 0.82) + star(188, 100, 22)),
    "gm_grande_armee": nx(frame_shield("innerblue") + standard(160, 206, 0.74)),
    "gm_fusils_benits": nx(frame_ring("innerblue") + halo(188, 116, 70) + rifle(188, 196, -32, 0.8) + rifle(188, 196, 32, 0.8) + halo_ring(188, 104, 40, 11)),
    "gm_artillerie_celeste": nx(frame_shield("innerred") + halo(232, 110, 54) + star(232, 104, 16) + field_gun(196, 190, 0.78)),
    "gm_chars_lumiere": nx(frame_ring("inner") + halo(188, 150, 90) + tank(184, 184, 0.76)),
    "gm_ecole_guerre": nx(frame_laurel("innerblue", "blue") + book(188, 196, 0.8) + sword(188, 172, 62, 0.78)),
    "gm_ligne_paix": nx(frame_shield("innergreen") + bunker(188, 180, 0.78)),
    "gm_divisions_elite": nx(frame_laurel("inner", "red") + small_shield(188, 168, 1.18, "red", BOLT)),
    "gm_anges_parachutistes": nx(frame_ring("innerblue") + stars_field([(114, 210, 8), (262, 214, 7), (110, 140, 5)]) + parachute(188, 184, 0.86)),
    "gm_garde_monarque": nx(frame_laurel("innerred", "blue", back_swords()) + helmet(184, 198, 0.95, HELMET_PLAIN) + crown(186, 120, 0.42)),
    "gm_escadre_anges": nx(frame_ring("innerblue") + halo(188, 168, 96) + plane_top(188, 178, 0, 0.8, angel=True)),
    "gm_chasseurs_celestes": nx(frame_shield("innerblue") + speed_lines([(118, 250, 146, 214), (140, 268, 164, 236), (110, 222, 132, 196)]) + jet_top(196, 162, 32, 0.76)),
    "gm_bombardiers_justice": nx(frame_ring("innerred") + bomber(192, 132, 0.74) + bomb(162, 196, 0.85) + bomb(196, 230, 0.85) + bomb(230, 262, 0.85)),
    "gm_bases_aeriennes": nx(frame_shield("innergreen") + hangar(188, 196, 0.76)),
    "gm_radar_divin": nx(frame_ring("inner") + halo(220, 120, 60) + radar(176, 184, 0.86)),
    "gm_maitrise_ciel": nx(frame_sun("innerblue") + halo(244, 112, 50) + f'<circle cx="244" cy="112" r="24" fill="url(#gold)" {S}/>'
                           + cloud(170, 236, 0.72) + cloud(250, 252, 0.5) + plane_top(162, 148, 90, 0.58)),
    "gm_jets_cosmiques": nx(frame_ring("innerblue") + stars_field([(250, 238, 8), (130, 96, 7), (262, 112, 5)])
                            + "".join(star(px, py, rr, 5, "gold", 0.45) for px, py, rr in ((154, 214, 12), (130, 238, 9), (110, 258, 7)))
                            + rocket(206, 150, 40, 0.78)),
    "gm_flotte_paix": nx(frame_laurel("innerblue", "blue") + sea(236, 94) + anchor(176, 172, 0.82) + dove(232, 112, 0.44)),
    "gm_chantiers_navals": nx(frame_shield("inner") + shipyard(192, 180, 0.74)),
    "gm_sous_marins": nx(frame_ring("innerblue") + halo(188, 120, 70) + in_disc(submarine(190, 172, 0.9), 110) + sea(186, 110, opacity=0.6)
                         + f'<path d="M70,196 q12,-8 24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0 t24,0" fill="none" stroke="#d4e4f4" stroke-width="4" opacity="0.8"/>'),
    "gm_cuirasses_lumiere": nx(frame_laurel("innerblue", "red") + halo(188, 140, 70) + sea(214, 94) + battleship(188, 196, 0.72)),
    "gm_porte_avions": nx(frame_ring("innerblue") + sea(214, 110) + in_disc(carrier(190, 198, 0.82), 110) + jet_top(146, 110, -80, 0.42)),
    "gm_fusiliers_marins": nx(frame_shield("innerred") + anchor(170, 158, 0.86) + rifle(206, 166, 32, 0.78) + helmet(196, 236, 0.54, HELMET_PLAIN)),
    "gm_maitre_oceans": nx(frame_sun("innerblue") + halo(188, 120, 70) + sea(226, 104) + trident(188, 176, 0.74)),
})

# ---------------------------------------------------------------- icônes de la Balance Cosmique (72x88, toile 288x352)
def comedy_mask(x, y, s=1.0):
    c = (f'<path d="M-84,-74 Q0,-108 84,-74 Q96,10 54,74 Q0,108 -54,74 Q-96,10 -84,-74 Z" fill="url(#gold)" {S}/>'
         f'<path d="M-58,-22 Q-36,-54 -12,-22 Q-36,-34 -58,-22 Z" fill="{INK}" {S}/>'
         f'<path d="M12,-22 Q36,-54 58,-22 Q36,-34 12,-22 Z" fill="{INK}" {S}/>'
         f'<path d="M-52,18 Q0,92 52,18 Q0,42 -52,18 Z" fill="#2a0c08" {S}/>'
         f'<path d="M-40,26 Q0,44 40,26 L36,34 Q0,50 -36,34 Z" fill="#f4ecd8"/>'
         f'<circle cx="-62" cy="16" r="12" fill="url(#red)" opacity="0.6"/><circle cx="62" cy="16" r="12" fill="url(#red)" opacity="0.6"/>'
         f'<path d="M-70,-6 q-8,14 0,20 q8,-6 0,-20 Z" fill="#9cc4ee" {S}/><path d="M70,-6 q-8,14 0,20 q8,-6 0,-20 Z" fill="#9cc4ee" {S}/>')
    return g(c, x, y, s)

def sacred_heart(x, y, s=1.0):
    flames = "".join(f'<path d="M{px},-40 Q{px - 16},-74 {px + 2},-104 Q{px + 6},-80 {px + 18},-72 Q{px + 22},-56 {px + 12},-40 Z" fill="url(#gold)" {S}/>' for px in (-30, -6, 18))
    c = (halo(0, -10, 110) + flames
         + f'<path d="M0,96 C-60,50 -100,10 -100,-26 C-100,-62 -64,-80 -36,-70 C-18,-64 -6,-52 0,-40 C6,-52 18,-64 36,-70 C64,-80 100,-62 100,-26 C100,10 60,50 0,96 Z" fill="url(#red)" {S}/>'
         f'<path d="M-62,-36 Q0,-6 62,-36" fill="none" stroke="url(#gold)" stroke-width="10"/>'
         f'<path d="M-6,-124 H6 V-112 H18 V-102 H6 V-92 H-6 V-102 H-18 V-112 H-6 Z" fill="url(#gold)" {S}/>'
         f'<ellipse cx="-40" cy="-40" rx="20" ry="12" fill="#ffffff" opacity="0.3"/>')
    return g(c, x, y, s, shine=False)

def bop_svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="288" height="352" viewBox="0 0 288 352"><defs>{DEFS}</defs>'
            f'<g transform="translate(144,176) scale(1.12) translate(-188,-172)">{body}</g></svg>')

BOP = {
    "bop_gm_fou_rire": frame_shield("innerred") + comedy_mask(188, 172, 1.0),
    "bop_gm_ferveur": frame_shield("innerblue") + sacred_heart(188, 186, 0.92),
}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "bop"), exist_ok=True)
    for name, body in BOP.items():
        with open(os.path.join(OUT, "bop", name + ".svg"), "w", encoding="utf-8") as f:
            f.write(bop_svg(body))

    for name, body in ICONS.items():
        with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
            f.write(svg(body))
    print(len(ICONS), "SVG ecrits dans", OUT)
