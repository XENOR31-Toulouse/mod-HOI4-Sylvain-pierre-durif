# Choix par focus : cadre, photo (dans photos/choisies), recadrage (cx, cy, zoom), ajouts par-dessus.
# crop = (centre x, centre y, zoom) : centre en fraction de l'image, zoom = part de la plus petite dimension.
import make_icons as mi

ZERO = ('<text x="188" y="236" font-family="Georgia" font-size="130" font-weight="bold" text-anchor="middle" '
        'fill="#c0392b" stroke="#1a120a" stroke-width="6">0</text>')
SHIP = "vaisseau_blender.png"

SPEC = {
    # ---- politique
    "gm_revelation": dict(frame="sun", photo="gm_revelation.jpg", crop=(0.6, 0.42, 0.9)),
    "gm_elvita": dict(frame="laurel", inner="innerblue", ribbon="blue", photo="gm_elvita.jpg", crop=(0.5, 0.5, 0.96), sat=-10),
    "gm_droit_divin": dict(frame="ring", inner="innerblue", photo="gm_droit_divin.jpg", crop=(0.5, 0.5, 0.85)),
    "gm_cinquante_engagements": dict(frame="laurel", ribbon="red", photo="gm_cinquante_engagements.jpg", crop=(0.5, 0.5, 0.9),
                                     overlay=mi.scroll(188, 190, "50", 0.72)),
    "gm_zero_parrainage": dict(frame="shield", inner="innerblue", photo="gm_zero_parrainage.jpg", crop=(0.5, 0.38, 0.8), overlay=ZERO),
    "gm_villeneuve_esclapon": dict(frame="shield", inner="innerred", photo="gm_villeneuve_esclapon.jpg", crop=(0.6, 0.42, 1.0)),
    "gm_dernier_pape": dict(frame="ring", inner="innerred", photo="gm_dernier_pape.jpg", crop=(0.5, 0.42, 0.78)),
    "gm_rompre_allies": dict(frame="shield", photo="gm_rompre_allies.jpg", crop=(0.45, 0.5, 0.9)),
    "gm_sacre": dict(frame="laurel", inner="innerred", ribbon="blue", photo="gm_sacre.jpg", crop=(0.25, 0.27, 0.5)),
    # ---- mystique
    "gm_aldebaran": dict(frame="ring", inner="innerblue", photo="gm_aldebaran.jpg", crop=(0.4, 0.5, 0.95), sat=0, warm=10),
    "gm_vierge_serres": dict(frame="ring", inner="innerblue", photo="gm_vierge_serres.jpg", crop=(0.47, 0.4, 0.85)),
    "gm_nostradamus": dict(frame="laurel", ribbon="red", photo="gm_nostradamus.jpg", crop=(0.5, 0.47, 0.88)),
    "gm_merlin": dict(frame="ring", inner="innergreen", photo="gm_merlin.jpg", crop=(0.5, 0.5, 1.0), overlay=mi.wizard_hat(188, 178, 0.78)),
    "gm_telepathie": dict(frame="ring", inner="innerblue", photo="gm_telepathie.jpg", crop=(0.5, 0.5, 0.95)),
    "gm_agartha": dict(frame="shield", photo="gm_agartha.jpg", crop=(0.5, 0.5, 0.9), bright=10),
    # ---- industrie
    "gm_cite_de_lumiere": dict(frame="laurel", inner="innerblue", ribbon="blue", photo="gm_cite_de_lumiere.jpg", crop=(0.5, 0.55, 0.9)),
    "gm_societe_elvita": dict(frame="ring", photo="gm_societe_elvita.jpg", crop=(0.5, 0.5, 0.9)),
    "gm_queyras": dict(frame="shield", inner="innerblue", photo="gm_queyras.jpg", crop=(0.45, 0.5, 0.85)),
    "gm_mobilisation_sacree": dict(frame="ring", photo="gm_mobilisation_sacree.jpg", crop=(0.5, 0.5, 1.0)),
    "gm_toubab_dialaw": dict(frame="ring", inner="innerblue", photo="gm_toubab_dialaw.jpg", crop=(0.5, 0.4, 0.85)),
    # ---- militaire
    "gm_armee_de_la_paix": dict(frame="laurel", ribbon="blue", back="rifles", photo="gm_armee_de_la_paix.jpg", crop=(0.5, 0.5, 0.85)),
    "gm_flute_de_pan": dict(frame="ring", photo="gm_flute_de_pan.jpg", crop=(0.5, 0.55, 0.9)),
    "gm_vaisseaux_dores": dict(frame="ring", inner="innerblue", photo="etoiles_poussiere.jpg", crop=(0.5, 0.5, 1.0), sat=0, warm=8,
                               photo_overlay=SHIP, overlay_box=(188, 182, 300)),
    "gm_marche_pacifique": dict(frame="laurel", back="swords", photo="gm_marche_pacifique.jpg", crop=(0.5, 0.5, 0.7)),
    "gm_deesse_quatre_doigts": dict(frame="ring", inner="innerblue", photo="gm_deesse_quatre_doigts.jpg", crop=(0.5, 0.5, 1.0)),
    "gm_hommes_verts": dict(frame="shield", inner="innerblue", photo="gm_hommes_verts.jpg", crop=(0.35, 0.5, 0.85), tint="#5fb04a"),
    # ---- conquête
    "gm_croisade_paix": dict(frame="sun", inner="innerblue", photo="gm_croisade_paix.jpg", crop=(0.5, 0.5, 0.95)),
    "gm_paix_voisins": dict(frame="laurel", ribbon="red", back="swords", photo="gm_paix_voisins.jpg", crop=(0.45, 0.45, 0.7)),
    "gm_paix_albion": dict(frame="ring", inner="innerblue", photo="gm_paix_albion.jpg", crop=(0.5, 0.55, 0.95)),
    "gm_paix_mediterranee": dict(frame="ring", inner="innerblue", photo="gm_paix_mediterranee.jpg", crop=(0.5, 0.5, 0.95)),
    "gm_paix_ours_rouge": dict(frame="ring", inner="innerred", photo="gm_paix_ours_rouge.jpg", crop=(0.5, 0.45, 0.95)),
    "gm_paix_nouveau_monde": dict(frame="ring", inner="innerblue", photo="gm_paix_nouveau_monde.jpg", crop=(0.45, 0.4, 0.9)),
    "gm_paix_soleil_levant": dict(frame="ring", photo="gm_paix_soleil_levant.jpg", crop=(0.5, 0.5, 1.0)),
    "gm_paix_universelle": dict(frame="laurel", inner="innerblue", ribbon="blue", photo="gm_paix_universelle.jpg", crop=(0.56, 0.5, 0.3), sat=0),
    "gm_paix_dans_le_monde": dict(frame="sun", inner="innerblue", photo="gm_paix_dans_le_monde.jpg", crop=(0.45, 0.6, 0.85), warm=40),
    "gm_cap_aldebaran": dict(frame="ring", inner="innerblue", photo="etoiles_aldebaran.jpg", crop=(0.45, 0.5, 1.0), sat=0, warm=8,
                             photo_overlay=SHIP, overlay_box=(196, 196, 250)),
}
