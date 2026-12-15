import sys, os
from PIL import Image
V, MOD, out = sys.argv[1], sys.argv[2], sys.argv[3]
names = ["FRA_basic_battleship", "FRA_improved_battleship", "FRA_basic_heavy_cruiser", "Art_2_allies", "FRA_fighter1", "FRA_naval_bomber1",
         "FRA_tactical_bomber1", "FRA_strategic_bomber2", "FRA_heavy_plane_1", "FRA_basic_light_tank", "FRA_basic_main_tank",
         "FRA_basic_heavy_tank", "FRA_medium_tank_chassis_1"]
rows = []
for n in names:
    a = Image.open(os.path.join(V, "gfx/interface/technologies", n + ".dds")).convert("RGBA")
    p = os.path.join(MOD, "gfx/interface/technologies", n + ".dds")
    if not os.path.exists(p): p = os.path.join(MOD, "gfx/interface/technologies/gm_lumiere", n + ".dds")
    rows.append((a, Image.open(p).convert("RGBA")))
W = 2 * 300 + 30; H = sum(max(a.height, b.height) + 10 for a, b in rows) + 10
s = Image.new("RGBA", (W, H), (58, 56, 46, 255)); y = 10
for a, b in rows:
    s.alpha_composite(a, (10, y)); s.alpha_composite(b, (320, y)); y += max(a.height, b.height) + 10
s.resize((W * 2, H * 2), Image.NEAREST).save(out)
