# Drapeau du Royaume Cosmique de France, dessiné en grand (1640x1040 = 20 fois la taille du jeu).
import math, os, random, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "work")
os.makedirs(OUT, exist_ok=True)
W, H = 1640, 1040
CX, CY = W / 2, H / 2
random.seed(12)

def star(cx, cy, r, rot=-90, inner=0.42):
    pts = []
    for k in range(10):
        a = math.radians(rot + k * 36)
        rr = r if k % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)

# --- ciel : dégradé bleu nuit et poussière d'étoiles
sky = []
for _ in range(260):
    x, y = random.uniform(0, W), random.uniform(0, H)
    if math.hypot(x - CX, y - CY) < 300:
        continue
    r = random.choice([1.5, 2, 2, 2.5, 3, 4])
    sky.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff6d8" opacity="{random.uniform(0.35, 0.9):.2f}"/>')

# --- rayons du soleil, jusqu'aux bords du drapeau
rays = []
for k in range(36):
    a = math.radians(k * 10 + 5)
    w = math.radians(2.6)
    L = 1100
    p1 = (CX + L * math.cos(a - w), CY + L * math.sin(a - w))
    p2 = (CX + L * math.cos(a + w), CY + L * math.sin(a + w))
    op = 0.34 if k % 2 == 0 else 0.0
    rays.append(f'<path d="M{CX},{CY} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="#5b82e8" opacity="{op}"/>')

# --- couronne de douze étoiles, en arc au-dessus du lys (la Femme couronnée d'étoiles)
stars = ""
for k in range(12):
    a = math.radians(-180 + 10 + k * (160 / 11))
    stars += (f'<polygon points="{star(CX + 400 * math.cos(a), CY + 70 + 400 * math.sin(a), 40)}" '
              f'fill="url(#gold)" stroke="#5a3a08" stroke-width="5" stroke-linejoin="round"/>')

# --- fleur de lys (moitié droite, puis miroir)
half = ("M0,-235 C38,-185 70,-120 62,-45 C58,-5 40,25 22,40 L22,70 "        # pétale central, côté droit
        "C60,30 120,-10 165,-60 C205,-105 250,-95 262,-55 C272,-20 250,10 222,8 "  # pétale latéral qui s'enroule
        "C240,-12 238,-40 214,-44 C180,-48 140,10 105,70 "
        "L105,95 L22,95 L22,120 C55,150 80,195 60,230 C40,205 20,185 0,180")
fleur = f'''
<g transform="translate({CX},{CY + 10}) scale(1.05)">
  <path d="{half} C-20,185 -40,205 -60,230 C-80,195 -55,150 -22,120 L-22,95 L-105,95 L-105,70
           C-140,10 -180,-48 -214,-44 C-238,-40 -240,-12 -222,8 C-250,10 -272,-20 -262,-55
           C-250,-95 -205,-105 -165,-60 C-120,-10 -60,30 -22,70 L-22,40 C-40,25 -58,-5 -62,-45
           C-70,-120 -38,-185 0,-235 Z" fill="url(#goldlys)" stroke="#3a2204" stroke-width="10" stroke-linejoin="round"/>
  <rect x="-128" y="62" width="256" height="40" rx="12" fill="url(#gold2)" stroke="#4a2e06" stroke-width="8"/>
  <path d="M0,-200 C22,-160 40,-110 36,-55" fill="none" stroke="#fff3c4" stroke-width="10" stroke-linecap="round" opacity="0.7"/>
  <path d="M175,-70 C205,-92 240,-82 248,-55" fill="none" stroke="#fff3c4" stroke-width="7" stroke-linecap="round" opacity="0.6"/>
  <path d="M-175,-70 C-205,-92 -240,-82 -248,-55" fill="none" stroke="#fff3c4" stroke-width="7" stroke-linecap="round" opacity="0.45"/>
</g>'''

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0a1a55"/><stop offset="0.6" stop-color="#14287a"/><stop offset="1" stop-color="#2a1a66"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#fff2b0" stop-opacity="0.85"/><stop offset="0.45" stop-color="#f2b640" stop-opacity="0.35"/>
    <stop offset="1" stop-color="#f2b640" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sun" cx="0.45" cy="0.4" r="0.6"><stop offset="0" stop-color="#fff6c8"/><stop offset="0.6" stop-color="#f7cf5a"/><stop offset="1" stop-color="#e09a22"/></radialGradient>
  <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffe9a0" stop-opacity="0.55"/><stop offset="1" stop-color="#ffe9a0" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#fff0a8"/><stop offset="0.35" stop-color="#f3c447"/>
    <stop offset="0.7" stop-color="#c98a16"/><stop offset="1" stop-color="#8a5a0c"/>
  </linearGradient>
  <linearGradient id="goldlys" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="#f6cf5c"/><stop offset="0.5" stop-color="#c8860f"/><stop offset="1" stop-color="#7a4a06"/></linearGradient>
  <linearGradient id="gold2" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffe58a"/><stop offset="1" stop-color="#a86f10"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{"".join(sky)}
{"".join(rays)}
<circle cx="{CX}" cy="{CY}" r="520" fill="url(#glow)"/>
<circle cx="{CX}" cy="{CY}" r="262" fill="url(#sun)" stroke="#f9dc7a" stroke-width="6" opacity="0.95"/>
{stars}
{fleur}
</svg>'''

with open(os.path.join(OUT, "drapeau.svg"), "w", encoding="utf-8") as f:
    f.write(svg)
print("svg ecrit")
