#!/bin/sh
# Construit les icônes de focus : SVG -> PNG (VectorCraft) -> style HOI4 (PhotoCraft) -> DDS
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
MOD="$HERE/../grand_monarque"
V="/c/Program Files/VectorCraft/vectorcraft-cli.exe"
P="/c/Program Files/ArtCraft/PhotoCraft/photocraft-cli.exe"
W="$HERE/work"; mkdir -p "$W/svg" "$W/png" "$W/styled" "$W/styled_bop" "$MOD/gfx/interface/goals" "$MOD/gfx/interface/bop"
python "$HERE/make_icons.py" "$W/svg"
for f in "$W"/svg/*.svg; do
  n=$(basename "$f" .svg)
  "$V" convert "$f" "$W/png/$n.png" --width 376 --height 344 --background transparent >/dev/null
  "$P" run "$W/png/$n.png" \
    --cmd filter.noise.addNoise --params '{"amount":6,"distribution":"gaussian","monochromatic":true,"seed":7}' \
    --cmd filter.gallery.texturizer --params '{"texture":"canvas","scaling":70,"relief":2,"light":"topLeft"}' \
    --cmd image.adjustments.hueSaturation --params '{"saturation":-14}' \
    --cmd image.adjustments.photoFilter --params '{"filter":"warming85","density":14,"preserveLuminosity":true}' \
    --cmd layer.layerStyle.bevelEmboss --params '{"style":"inner","technique":"smooth","depth":120,"size":4,"soften":1,"angle":120,"altitude":38,"highlightOpacity":60,"shadowOpacity":60,"useGlobalLight":false}' \
    --cmd layer.layerStyle.innerShadow --params '{"color":"#000000","opacity":35,"angle":120,"distance":2,"size":6,"add":true}' \
    --cmd layer.layerStyle.stroke --params '{"size":4,"position":"outside","color":"#120c06","opacity":100,"add":true}' \
    --cmd layer.layerStyle.dropShadow --params '{"color":"#000000","opacity":70,"angle":120,"distance":5,"size":8,"useGlobalLight":false,"add":true}' \
    --out "$W/styled/$n.png" >/dev/null 2>&1
done
for f in "$W"/svg/bop/*.svg; do
  n=$(basename "$f" .svg)
  "$V" convert "$f" "$W/png/bop_$n.png" --width 288 --height 352 --background transparent >/dev/null
  "$P" run "$W/png/bop_$n.png" \
    --cmd filter.noise.addNoise --params '{"amount":6,"distribution":"gaussian","monochromatic":true,"seed":7}' \
    --cmd filter.gallery.texturizer --params '{"texture":"canvas","scaling":70,"relief":2,"light":"topLeft"}' \
    --cmd image.adjustments.hueSaturation --params '{"saturation":-14}' \
    --cmd image.adjustments.photoFilter --params '{"filter":"warming85","density":14,"preserveLuminosity":true}' \
    --cmd layer.layerStyle.bevelEmboss --params '{"style":"inner","technique":"smooth","depth":120,"size":4,"soften":1,"angle":120,"altitude":38,"highlightOpacity":60,"shadowOpacity":60,"useGlobalLight":false}' \
    --cmd layer.layerStyle.innerShadow --params '{"color":"#000000","opacity":35,"angle":120,"distance":2,"size":6,"add":true}' \
    --cmd layer.layerStyle.stroke --params '{"size":4,"position":"outside","color":"#120c06","opacity":100,"add":true}' \
    --cmd layer.layerStyle.dropShadow --params '{"color":"#000000","opacity":70,"angle":120,"distance":5,"size":8,"useGlobalLight":false,"add":true}' \
    --out "$W/styled_bop/$n.png" >/dev/null 2>&1
done
python "$HERE/finish_icons.py" "$W/styled" "$MOD/gfx/interface/goals" "$W/planche.png"
python "$HERE/finish_icons.py" "$W/styled_bop" "$MOD/gfx/interface/bop" "$W/planche_bop.png" 72x88
