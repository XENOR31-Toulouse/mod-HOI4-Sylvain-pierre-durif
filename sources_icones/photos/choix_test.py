import make_icons as mi
SPEC = {
 "test_ring": dict(frame="ring", inner="innerblue", photo="_test.png", crop=(0.5, 0.5, 0.8)),
 "test_laurel": dict(frame="laurel", ribbon="blue", back="swords", photo="_test.png", crop=(0.5, 0.45, 0.6),
                     photo_overlay="vaisseau_blender.png", overlay_box=(188, 170, 170)),
 "test_shield": dict(frame="shield", photo="_test.png", crop=(0.5, 0.5, 0.9), overlay=mi.scroll(188, 200, "50", 0.6)),
}
