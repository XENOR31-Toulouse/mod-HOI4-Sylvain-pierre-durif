# Commissariats Cosmiques : les États fantoches du Grand Monarque (façon Reichskommissariats).
# Génère tags, pays, historiques, gouverneurs, déclencheurs, décisions, esprit, localisation et drapeaux SVG.
# Usage : python make_commissariats.py  (puis export_flags.py pour rendre les drapeaux en TGA)
import math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", "..", "grand_monarque"))
WORK = os.path.join(HERE, "work")

# Ordre = priorité : une terre revendiquée par deux régions va à la première qui la définit sans exclusion.
R = [
    dict(tag="GMF", key="ours", cap=219, color=(205, 120, 90), gfx="eastern_european",
         portrait="gfx/leaders/Europe/Portrait_Europe_Generic_3.dds",
         trigger="OR = { is_core_of = SOV is_core_of = TAN }",
         fr=("Commissariat Cosmique de l'Ours Apaisé", "le Commissariat Cosmique de l'Ours Apaisé", "ursin", "le Starets Cosmique",
             "toutes les terres soviétiques et Touva",
             "L'Ours rouge a été apaisé à coups de flûte de pan. Le Starets Cosmique, venu à pied depuis la Sibérie, gouverne d'Arkhangelsk à Vladivostok par l'imposition des mains et la lecture quotidienne des messages d'Elvita."),
         en=("Cosmic Commissariat of the Soothed Bear", "the Cosmic Commissariat of the Soothed Bear", "Ursine", "the Cosmic Starets",
             "all Soviet lands and Tuva",
             "The Red Bear has been soothed with the pan flute. The Cosmic Starets, who walked all the way from Siberia, rules from Arkhangelsk to Vladivostok through the laying on of hands and the daily reading of Elvita's messages.")),
    dict(tag="GMA", key="albion", cap=126, color=(186, 160, 222), gfx="western_european",
         portrait="gfx/leaders/Europe/Portrait_Europe_Generic_1.dds",
         trigger="is_on_continent = europe\n\tOR = { is_core_of = ENG is_core_of = IRE is_core_of = SCO is_core_of = WLS is_core_of = NIR }\n\tNOT = { gm_terre_ours = yes }",
         fr=("Commissariat Cosmique d'Albion", "le Commissariat Cosmique d'Albion", "albionnais", "l'Archidruide de Stonehenge",
             "les îles Britanniques",
             "Les druides l'avaient pressenti : Stonehenge n'a jamais été un calendrier, c'est une antenne. Elle capte désormais la fréquence du Grand Monarque, et l'Archidruide en assure la retransmission chaque matin, entre le thé et la méditation."),
         en=("Cosmic Commissariat of Albion", "the Cosmic Commissariat of Albion", "Albionese", "the Archdruid of Stonehenge",
             "the British Isles",
             "The druids always suspected it: Stonehenge was never a calendar, it is an antenna. It now picks up the Great Monarch's frequency, and the Archdruid rebroadcasts it every morning, between tea and meditation.")),
    dict(tag="GMC", key="hyperboree", cap=110, color=(165, 215, 228), gfx="western_european",
         portrait="gfx/leaders/Europe/Portrait_Europe_Generic_2.dds",
         trigger="is_on_continent = europe\n\tOR = { is_core_of = NOR is_core_of = SWE is_core_of = FIN is_core_of = ICE is_core_of = DEN is_core_of = EST is_core_of = LAT is_core_of = LIT }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_albion = yes }",
         fr=("Commissariat Cosmique d'Hyperborée", "le Commissariat Cosmique d'Hyperborée", "hyperboréen", "le Grand Chaman des Aurores",
             "la Scandinavie, la Finlande, l'Islande et les pays baltes",
             "Le Grand Monarque l'a toujours dit : les aurores boréales sont des messages qui lui sont personnellement adressés. Le Grand Chaman des Aurores est chargé de les lire, de les traduire et de les transmettre à Paris par télépathie."),
         en=("Cosmic Commissariat of Hyperborea", "the Cosmic Commissariat of Hyperborea", "Hyperborean", "the Great Shaman of the Auroras",
             "Scandinavia, Finland, Iceland and the Baltic states",
             "The Great Monarch always said so: the northern lights are messages addressed to him personally. The Great Shaman of the Auroras is tasked with reading them, translating them and sending them on to Paris by telepathy.")),
    dict(tag="GMD", key="atlantide", cap=41, color=(80, 168, 176), gfx="western_european",
         portrait="gfx/leaders/Europe/portrait_europe_generic_4.dds",
         trigger="is_on_continent = europe\n\tOR = { is_core_of = SPR is_core_of = POR }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_albion = yes }\n\tNOT = { gm_terre_hyperboree = yes }",
         fr=("Commissariat Cosmique d'Atlantide", "le Commissariat Cosmique d'Atlantide", "atlante", "Poséidon de Cadix",
             "la péninsule Ibérique",
             "L'Atlantide n'avait pas sombré : elle attendait le retour du Grand Monarque. Poséidon de Cadix gouverne désormais la péninsule depuis un trône de coquillages, et la sieste a été rebaptisée « méditation atlante »."),
         en=("Cosmic Commissariat of Atlantis", "the Cosmic Commissariat of Atlantis", "Atlantean", "Poseidon of Cádiz",
             "the Iberian Peninsula",
             "Atlantis never sank: it was waiting for the Great Monarch's return. Poseidon of Cádiz now rules the peninsula from a throne of seashells, and the siesta has been renamed “Atlantean meditation”.")),
    dict(tag="GME", key="neo_rome", cap=2, color=(212, 150, 150), gfx="western_european",
         portrait="gfx/leaders/Europe/portrait_europe_generic_5.dds",
         trigger="is_on_continent = europe\n\tOR = { is_core_of = ITA is_core_of = GRE is_core_of = YUG is_core_of = ALB is_core_of = BUL is_core_of = ROM is_core_of = SER is_core_of = CRO is_core_of = SLV is_core_of = BOS is_core_of = MNT is_core_of = MAC }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_albion = yes }\n\tNOT = { gm_terre_hyperboree = yes }\n\tNOT = { gm_terre_atlantide = yes }",
         fr=("Commissariat Cosmique de la Nouvelle Rome", "le Commissariat Cosmique de la Nouvelle Rome", "néo-romain", "le Pontife des Étoiles",
             "l'Italie et les Balkans",
             "Rome a eu ses Césars, puis ses papes. Elle a désormais son Pontife des Étoiles, qui bénit la foule chaque dimanche depuis le balcon en annonçant la prochaine venue du vaisseau doré."),
         en=("Cosmic Commissariat of New Rome", "the Cosmic Commissariat of New Rome", "Neo-Roman", "the Pontiff of the Stars",
             "Italy and the Balkans",
             "Rome had its Caesars, then its popes. It now has its Pontiff of the Stars, who blesses the crowd from the balcony every Sunday and announces the next coming of the golden vessel.")),
    dict(tag="GMI", key="agartha", cap=757, color=(232, 160, 60), gfx="asian",
         portrait="gfx/leaders/Asia/Portrait_Asia_Generic_2.dds",
         trigger="OR = { is_core_of = RAJ is_core_of = TIB is_core_of = NEP is_core_of = BHU is_core_of = AFG is_core_of = PAK is_core_of = BAN }\n\tNOT = { gm_terre_ours = yes }",
         fr=("Commissariat Cosmique d'Agartha", "le Commissariat Cosmique d'Agartha", "agarthien", "le Roi du Monde",
             "l'Inde, l'Himalaya et l'Afghanistan",
             "Sous l'Himalaya s'ouvre l'entrée du royaume souterrain d'Agartha, dont le souverain caché, le Roi du Monde, attendait un signe. Le Grand Monarque le lui a envoyé. Il a répondu par télépathie, en acceptant le poste."),
         en=("Cosmic Commissariat of Agartha", "the Cosmic Commissariat of Agartha", "Agarthan", "the King of the World",
             "India, the Himalayas and Afghanistan",
             "Beneath the Himalayas lies the entrance to the underground kingdom of Agartha, whose hidden ruler, the King of the World, was waiting for a sign. The Great Monarch sent it. He answered by telepathy, accepting the job.")),
    dict(tag="GMG", key="pyramides", cap=907, color=(226, 200, 112), gfx="middle_eastern",
         portrait="gfx/leaders/SYR/Portrait_Arabia_Generic_1.dds",
         trigger="OR = { is_on_continent = middle_east is_core_of = TUR is_core_of = EGY }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_agartha = yes }",
         fr=("Commissariat Cosmique des Pyramides", "le Commissariat Cosmique des Pyramides", "pyramidal", "le Pharaon d'Orion",
             "l'Égypte, la Turquie et le Moyen-Orient",
             "Le Grand Monarque l'a révélé : les pyramides de Gizeh sont alignées sur la ceinture d'Orion parce qu'il les a fait construire ainsi, dans une vie antérieure. Le Pharaon d'Orion gouverne en son nom, du Bosphore au golfe Persique."),
         en=("Cosmic Commissariat of the Pyramids", "the Cosmic Commissariat of the Pyramids", "Pyramidal", "the Pharaoh of Orion",
             "Egypt, Turkey and the Middle East",
             "The Great Monarch has revealed it: the pyramids of Giza are aligned with Orion's belt because he had them built that way, in a previous life. The Pharaoh of Orion rules in his name, from the Bosphorus to the Persian Gulf.")),
    dict(tag="GMB", key="germanie", cap=64, color=(196, 178, 118), gfx="western_european",
         portrait="gfx/leaders/Europe/portrait_europe_generic_6.dds",
         trigger="is_on_continent = europe\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_albion = yes }\n\tNOT = { gm_terre_hyperboree = yes }\n\tNOT = { gm_terre_atlantide = yes }\n\tNOT = { gm_terre_neo_rome = yes }\n\tNOT = { gm_terre_pyramides = yes }",
         fr=("Commissariat Cosmique de Germanie", "le Commissariat Cosmique de Germanie", "germanique", "Frère Siegfried de l'Arc-en-Ciel",
             "le reste de l'Europe : Allemagne, Autriche, Pologne, Benelux, Suisse, Tchécoslovaquie, Hongrie...",
             "De la Baltique aux Alpes, la méditation cosmique est désormais obligatoire, à heure fixe, et pratiquée avec une ponctualité qui émeut le Grand Monarque aux larmes. Frère Siegfried de l'Arc-en-Ciel y veille, en sandales."),
         en=("Cosmic Commissariat of Germania", "the Cosmic Commissariat of Germania", "Germanic", "Brother Siegfried of the Rainbow",
             "the rest of Europe: Germany, Austria, Poland, the Low Countries, Switzerland, Czechoslovakia, Hungary...",
             "From the Baltic to the Alps, cosmic meditation is now compulsory, at a fixed hour, and practised with a punctuality that moves the Great Monarch to tears. Brother Siegfried of the Rainbow sees to it, in sandals.")),
    dict(tag="GMJ", key="dragon", cap=608, color=(200, 84, 92), gfx="asian",
         portrait="gfx/leaders/Asia/Portrait_Asia_Generic_1.dds",
         trigger="OR = { is_core_of = CHI is_core_of = PRC is_core_of = MAN is_core_of = MEN is_core_of = GXC is_core_of = SHX is_core_of = XSM is_core_of = YUN is_core_of = SIK is_core_of = MON }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_agartha = yes }",
         fr=("Commissariat Cosmique du Dragon de Lumière", "le Commissariat Cosmique du Dragon de Lumière", "draconien", "l'Empereur de Jade Cosmique",
             "la Chine et la Mongolie",
             "L'Empereur de Jade a quitté le ciel pour reprendre du service. Il gouverne l'Empire du Milieu au nom du Grand Monarque et a fait remplacer tous les gongs du pays par des flûtes de pan."),
         en=("Cosmic Commissariat of the Dragon of Light", "the Cosmic Commissariat of the Dragon of Light", "Draconic", "the Cosmic Jade Emperor",
             "China and Mongolia",
             "The Jade Emperor has left the heavens to return to active duty. He rules the Middle Kingdom in the Great Monarch's name and has had every gong in the country replaced with a pan flute.")),
    dict(tag="GMH", key="toubab", cap=272, color=(176, 124, 72), gfx="african",
         portrait="gfx/leaders/Africa/Portrait_Africa_Generic_1.dds",
         trigger="is_on_continent = africa\n\tNOT = { gm_terre_pyramides = yes }",
         fr=("Commissariat Cosmique de Toubab Dialaw", "le Commissariat Cosmique de Toubab Dialaw", "dialawien", "le Messager de Toubab Dialaw",
             "l'Afrique, hors Égypte",
             "C'est à Toubab Dialaw, face à l'océan, que le Grand Monarque a longtemps médité. Le Messager de Toubab Dialaw porte désormais sa parole à travers tout le continent, d'Alger au Cap, au rythme des tambours et de la flûte de pan."),
         en=("Cosmic Commissariat of Toubab Dialaw", "the Cosmic Commissariat of Toubab Dialaw", "Dialawian", "the Messenger of Toubab Dialaw",
             "Africa, except Egypt",
             "It was in Toubab Dialaw, facing the ocean, that the Great Monarch meditated for years. The Messenger of Toubab Dialaw now carries his word across the whole continent, from Algiers to the Cape, to the rhythm of drums and pan flute.")),
    dict(tag="GMK", key="mu", cap=282, color=(98, 140, 204), gfx="asian",
         portrait="gfx/leaders/Asia/Portrait_Asia_Generic_3.dds",
         trigger="OR = { is_on_continent = asia is_on_continent = australia }\n\tNOT = { gm_terre_ours = yes }\n\tNOT = { gm_terre_agartha = yes }\n\tNOT = { gm_terre_dragon = yes }\n\tNOT = { gm_terre_pyramides = yes }",
         fr=("Commissariat Cosmique de Mu", "le Commissariat Cosmique de Mu", "muvien", "le Gardien du Continent Perdu",
             "le Japon, la Corée, l'Asie du Sud-Est et l'Océanie",
             "Le continent perdu de Mu refait surface, du moins administrativement. Son Gardien gouverne les archipels du Pacifique depuis un temple englouti, et ne reçoit qu'à marée basse."),
         en=("Cosmic Commissariat of Mu", "the Cosmic Commissariat of Mu", "Muvian", "the Keeper of the Lost Continent",
             "Japan, Korea, Southeast Asia and Oceania",
             "The lost continent of Mu is resurfacing, administratively at least. Its Keeper rules the Pacific archipelagos from a sunken temple, and only receives visitors at low tide.")),
    dict(tag="GML", key="roswell", cap=376, color=(140, 200, 130), gfx="western_european",
         portrait="gfx/leaders/Europe/Portrait_Europe_Generic_2.dds",
         trigger="is_on_continent = north_america",
         fr=("Commissariat Cosmique de Roswell", "le Commissariat Cosmique de Roswell", "roswellien", "le Petit Homme Gris",
             "l'Amérique du Nord, l'Amérique centrale et les Caraïbes",
             "Washington l'a toujours nié, mais le Grand Monarque le savait : les Petits Hommes Gris du Nouveau-Mexique attendaient leurs ordres. Ils les ont reçus. L'un d'eux gouverne désormais le Nouveau Monde, en costume trois-pièces et lunettes noires."),
         en=("Cosmic Commissariat of Roswell", "the Cosmic Commissariat of Roswell", "Roswellian", "the Little Grey Man",
             "North America, Central America and the Caribbean",
             "Washington always denied it, but the Great Monarch knew: the Little Grey Men of New Mexico were awaiting orders. They have received them. One of them now rules the New World, in a three-piece suit and dark glasses.")),
    dict(tag="GMM", key="nazca", cap=303, color=(186, 128, 200), gfx="southamerican",
         portrait="gfx/leaders/South America/Portrait_South_America_Generic_1.dds",
         trigger="is_on_continent = south_america",
         fr=("Commissariat Cosmique de Nazca", "le Commissariat Cosmique de Nazca", "nazquéen", "le Colibri de Nazca",
             "l'Amérique du Sud",
             "Les lignes de Nazca n'étaient pas des pistes d'atterrissage, mais un message qui attendait sa réponse. Le Grand Monarque a répondu. Le Colibri de Nazca gouverne désormais le continent depuis le désert, et ne se déplace qu'en vaisseau doré."),
         en=("Cosmic Commissariat of Nazca", "the Cosmic Commissariat of Nazca", "Nazcan", "the Hummingbird of Nazca",
             "South America",
             "The Nazca lines were never landing strips, but a message waiting for a reply. The Great Monarch replied. The Hummingbird of Nazca now rules the continent from the desert, and only travels by golden vessel.")),
]

# Ordre d'affichage des décisions (plus lisible que l'ordre de priorité)
ORDRE = ["albion", "germanie", "hyperboree", "atlantide", "neo_rome", "ours", "pyramides",
         "toubab", "agartha", "dragon", "mu", "roswell", "nazca"]


def write(rel, text, bom=False):
    p = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8-sig" if bom else "utf-8", newline="\n") as f:
        f.write(text)
    print("ecrit", rel)


def esc(s):
    return s.replace('"', '\\"')


# ---------------------------------------------------------------- tags et pays
write("common/country_tags/gm_commissariats_tags.txt",
      "# Commissariats Cosmiques du Grand Monarque\n" +
      "".join(f'{r["tag"]} = "countries/GM_{r["key"]}.txt"\n' for r in R))
for r in R:
    write(f'common/countries/GM_{r["key"]}.txt',
          f'graphical_culture = {r["gfx"]}_gfx\ngraphical_culture_2d = {r["gfx"]}_2d\n\n'
          f'color = {{ {r["color"][0]} {r["color"][1]} {r["color"][2]} }}\n')
    write(f'history/countries/{r["tag"]} - {r["key"]}.txt', f'''capital = {r["cap"]}

set_stability = 0.6
set_war_support = 0.5
set_research_slots = 3
set_convoys = 0

set_politics = {{
	ruling_party = neutrality
	last_election = "1936.1.1"
	election_frequency = 48
	elections_allowed = no
}}
set_popularities = {{
	neutrality = 90
	democratic = 5
	fascism = 0
	communism = 5
}}

recruit_character = {r["tag"]}_gouverneur
''')

# ---------------------------------------------------------------- gouverneurs
chars = "characters = {\n"
for r in R:
    chars += f'''	{r["tag"]}_gouverneur = {{
		name = {r["tag"]}_gouverneur
		portraits = {{
			civilian = {{
				large = "{r["portrait"]}"
			}}
		}}
		country_leader = {{
			ideology = despotism
			traits = {{ gm_gouverneur_lumiere_trait }}
			expire = "2100.1.1.1"
			id = -1
		}}
	}}
'''
write("common/characters/gm_commissariats_gouverneurs.txt", chars + "}\n")

write("common/country_leader/gm_commissariats_traits.txt", '''leader_traits = {
	gm_gouverneur_lumiere_trait = {
		random = no
		stability_factor = 0.10
		war_support_factor = 0.10
		political_power_gain = 0.25

		ai_will_do = {
			factor = 1
		}
	}
}
''')

write("common/ideas/gm_commissariats_ideas.txt", '''ideas = {
	country = {
		# Donné à chaque Commissariat Cosmique à sa proclamation
		gm_sous_la_lumiere = {
			picture = generic_political_support
			allowed = { always = no }
			removal_cost = -1
			modifier = {
				stability_factor = 0.20
				war_support_factor = 0.10
				autonomy_gain_global_factor = -0.50
			}
		}
	}
}
''')

# ---------------------------------------------------------------- déclencheurs de région (portée : État)
trig = '''# Régions des Commissariats Cosmiques (portée : État). L'ordre des exclusions fixe la priorité
# quand une terre est revendiquée par plusieurs régions.

# Une terre que la France peut confier à un commissariat : contrôlée par elle, hors France,
# et soit à elle, soit à un ennemi qui a capitulé.
gm_terre_confiable = {
	is_controlled_by = ROOT
	NOT = { is_core_of = ROOT }
	NOT = { AND = { is_owned_by = ROOT is_capital = yes } }
	OR = {
		is_owned_by = ROOT
		OWNER = {
			has_war_with = ROOT
			has_capitulated = yes
		}
	}
}
'''
for r in R:
    trig += f'\ngm_terre_{r["key"]} = {{\n\t{r["trigger"]}\n}}\n'
write("common/scripted_triggers/gm_commissariats_triggers.txt", trig)

# ---------------------------------------------------------------- décisions
write("common/decisions/categories/gm_commissariats_categories.txt", '''gm_commissariats_cosmiques = {
	icon = generic_formable_nations
	priority = 8
	allowed = { original_tag = FRA }
	visible = { has_country_flag = gm_croisade_lancee }
}
''')

dec = "gm_commissariats_cosmiques = {\n"
byk = {r["key"]: r for r in R}
for k in ORDRE:
    r = byk[k]
    t = r["tag"]
    dec += f'''
	gm_commissariat_{k} = {{
		icon = GFX_decision_generic_form_nation
		allowed = {{ original_tag = FRA }}

		visible = {{ has_country_flag = gm_croisade_lancee }}

		available = {{
			custom_trigger_tooltip = {{
				tooltip = gm_commissariat_terres_requises_tt
				any_controlled_state = {{
					gm_terre_{k} = yes
					gm_terre_confiable = yes
				}}
			}}
			custom_trigger_tooltip = {{
				tooltip = gm_commissariat_soumis_tt
				OR = {{
					NOT = {{ country_exists = {t} }}
					{t} = {{ is_subject_of = ROOT }}
				}}
			}}
		}}

		highlight_states = {{
			highlight_states_trigger = {{
				gm_terre_{k} = yes
				gm_terre_confiable = yes
			}}
		}}

		cost = 25
		days_re_enable = 7

		complete_effect = {{
			if = {{
				limit = {{ NOT = {{ country_exists = {t} }} }}
				custom_effect_tooltip = gm_commissariat_{k}_fonder_tt
				add_to_variable = {{ gm_energie = 10 }}
				clamp_variable = {{ var = gm_energie min = 0 max = 100 }}
				custom_effect_tooltip = gm_energie_plus_10_tt
			}}
			else = {{
				custom_effect_tooltip = gm_commissariat_{k}_agrandir_tt
			}}
			hidden_effect = {{
				every_controlled_state = {{
					limit = {{
						gm_terre_{k} = yes
						gm_terre_confiable = yes
					}}
					transfer_state_to = {t}
				}}
				if = {{
					limit = {{ NOT = {{ {t} = {{ is_subject_of = ROOT }} }} }}
					set_autonomy = {{ target = {t} autonomy_state = autonomy_integrated_puppet }}
					{t} = {{
						inherit_technology = ROOT
						add_ideas = gm_sous_la_lumiere
					}}
				}}
				{t} = {{
					if = {{
						limit = {{ {r["cap"]} = {{ is_owned_by = {t} }} }}
						set_capital = {{ state = {r["cap"]} }}
					}}
					else_if = {{
						limit = {{ NOT = {{ capital_scope = {{ is_owned_by = {t} }} }} }}
						random_owned_state = {{
							PREV = {{ set_capital = {{ state = PREV }} }}
						}}
					}}
				}}
			}}
		}}

		ai_will_do = {{ base = 15 }}
	}}
'''
write("common/decisions/gm_commissariats_decisions.txt", dec + "}\n")

# ---------------------------------------------------------------- localisation
L = {
    "french": dict(
        cat="Commissariats Cosmiques",
        cat_desc="Le Grand Monarque est président de tous les pays de la Terre, mais il ne peut pas être partout à la fois, sauf par télépathie, ce qui fatigue. Il confie donc les terres libérées à des Commissariats Cosmiques, gouvernés par des êtres de lumière triés sur le volet.\\n\\nChaque décision confie au commissariat les terres de sa région que nous contrôlons : nos États hors de France, et ceux des ennemis qui ont capitulé. Elle peut être reprise après chaque nouvelle conquête.",
        req="Contrôler au moins une terre de la région, hors de France (nos États, ou ceux d'un ennemi qui a capitulé)",
        sub="Le commissariat n'existe pas encore, ou il nous est soumis",
        idea="Sous la Lumière du Grand Monarque",
        idea_desc="Le commissariat reçoit chaque matin les directives de Paris par télépathie. Il les applique avec gratitude, et sans poser de questions.",
        trait="Gouverneur de Lumière",
        party="Lumière du Grand Monarque", party_long="Commissariat de la Gouvernance Planétaire et Cosmique",
        regions="Régions concernées : ",
        fonder="Proclame le §Y{n}§!, État fantoche intégré du Royaume Cosmique gouverné par {g}. Les terres surlignées lui sont confiées.",
        agrandir="Les nouvelles terres surlignées sont confiées au §Y{n}§!.",
        croisade="Débloque les décisions §YApporter la paix§! (but de guerre gratuit contre n'importe quel pays) et §YSoumission cosmique§! (annexion immédiate d'un ennemi à 30 % de capitulation), ainsi que les §YCommissariats Cosmiques§!, pour confier les terres conquises à des États fantoches.",
    ),
    "english": dict(
        cat="Cosmic Commissariats",
        cat_desc="The Great Monarch is president of every country on Earth, but he cannot be everywhere at once, except by telepathy, which is tiring. So he entrusts the liberated lands to Cosmic Commissariats, governed by hand-picked beings of light.\\n\\nEach decision hands over to its commissariat the lands of its region that we control: our states outside France, and those of enemies who have capitulated. It can be taken again after each new conquest.",
        req="Control at least one land of the region outside France (our states, or those of a capitulated enemy)",
        sub="The commissariat does not exist yet, or it is our subject",
        idea="Under the Great Monarch's Light",
        idea_desc="Every morning the commissariat receives its orders from Paris by telepathy. It carries them out gratefully, and without asking questions.",
        trait="Governor of Light",
        party="Light of the Great Monarch", party_long="Commissariat of the Planetary and Cosmic Governance",
        regions="Regions covered: ",
        fonder="Proclaims the §Y{n}§!, an integrated puppet of the Cosmic Kingdom governed by {g}. The highlighted lands are entrusted to it.",
        agrandir="The newly highlighted lands are entrusted to the §Y{n}§!.",
        croisade="Unlocks the §YBring peace§! decision (free war goal against any country), §YCosmic submission§! (instant annexation of an enemy at 30% surrender) and the §YCosmic Commissariats§!, to entrust conquered lands to puppet states.",
    ),
}
for lang, d in L.items():
    i = 0 if lang == "french" else 1
    out = f"l_{lang}:\n # Commissariats Cosmiques (fichier généré par sources_icones/commissariats/make_commissariats.py)\n"
    out += f' gm_commissariats_cosmiques:0 "{d["cat"]}"\n gm_commissariats_cosmiques_desc:0 "{esc(d["cat_desc"])}"\n'
    out += f' gm_commissariat_terres_requises_tt:0 "{d["req"]}"\n gm_commissariat_soumis_tt:0 "{d["sub"]}"\n'
    out += f' gm_sous_la_lumiere:0 "{d["idea"]}"\n gm_sous_la_lumiere_desc:0 "{esc(d["idea_desc"])}"\n'
    out += f' gm_gouverneur_lumiere_trait:0 "{d["trait"]}"\n'
    for k in ORDRE:
        r = byk[k]
        t = r["tag"]
        name, defn, adj, gouv, reg, flav = r["fr"] if i == 0 else r["en"]
        gouv_cap = gouv[0].upper() + gouv[1:]
        out += f'\n {t}:0 "{name}"\n {t}_DEF:0 "{defn}"\n {t}_ADJ:0 "{adj}"\n'
        out += f' {t}_neutrality_party:0 "{d["party"]}"\n {t}_neutrality_party_long:0 "{d["party_long"]}"\n'
        out += f' {t}_gouverneur:0 "{gouv_cap}"\n'
        out += f' gm_commissariat_{k}:0 "{name}"\n'
        out += f' gm_commissariat_{k}_desc:0 "{flav}\\n\\n{d["regions"]}§Y{reg}§!."\n'
        out += f' gm_commissariat_{k}_fonder_tt:0 "{d["fonder"].format(n=name, g=gouv)}"\n'
        out += f' gm_commissariat_{k}_agrandir_tt:0 "{d["agrandir"].format(n=name)}"\n'
    write(f"localisation/{lang}/gm_commissariats_l_{lang}.yml", out, bom=True)


# ---------------------------------------------------------------- drapeaux (SVG, même famille que celui de la France)
W, H = 1640, 1040
CX, CY = W / 2, H / 2
DK = "#2a1606"


def star(cx, cy, r, rot=-90, inner=0.42):
    pts = []
    for k in range(10):
        a = math.radians(rot + k * 36)
        rr = r if k % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return " ".join(pts)


def wave(y, amp, n, x0=-250, x1=250):
    d = f"M{x0},{y}"
    step = (x1 - x0) / n
    for k in range(n):
        xa = x0 + step * k
        d += f" Q{xa + step / 4:.0f},{y - amp} {xa + step / 2:.0f},{y} T{xa + step:.0f},{y}"
    return d


def spiral():
    pts = []
    for k in range(0, 700):
        a = k / 100 * 2 * math.pi * 0.55
        rr = 8 + 26 * a
        pts.append(f"{rr * math.cos(a):.1f},{rr * math.sin(a):.1f}")
    return "M" + " L".join(pts)


EMB = {
    "albion": f'''<rect x="-200" y="-140" width="400" height="70" rx="10" fill="{DK}"/>
<rect x="-175" y="-70" width="105" height="230" rx="10" fill="{DK}"/><rect x="70" y="-70" width="105" height="230" rx="10" fill="{DK}"/>
<rect x="-235" y="160" width="470" height="26" rx="10" fill="{DK}"/>''',
    "germanie": "".join(f'<path d="M{-r},120 A{r},{r} 0 0 1 {r},120" fill="none" stroke="{c}" stroke-width="44"/>'
                        for r, c in ((210, "#b8322a"), (165, "#e07b1c"), (120, "#2f8f46"), (75, "#2e5fb0"))) +
                f'<rect x="-250" y="118" width="500" height="26" rx="10" fill="{DK}"/>',
    "hyperboree": "".join(f'<path d="{wave(y, 40, 3)}" fill="none" stroke="{c}" stroke-width="30" stroke-linecap="round"/>'
                          for y, c in ((-90, "#1f9e7a"), (-30, "#27b5a0"), (30, "#3a7fc4"))) +
                  f'<path d="M-250,190 L-120,70 L-40,140 L60,40 L250,190 Z" fill="{DK}"/>'
                  f'<polygon points="{star(0, -180, 46)}" fill="#fff6d8" stroke="{DK}" stroke-width="8"/>',
    "atlantide": f'''<rect x="-17" y="-120" width="34" height="320" rx="10" fill="{DK}"/>
<path d="M-140,-200 L-140,-60 C-140,0 140,0 140,-60 L140,-200 L105,-200 L105,-70 C105,-40 -105,-40 -105,-70 L-105,-200 Z" fill="{DK}"/>
<path d="M-17,-220 L17,-220 L17,-30 L-17,-30 Z" fill="{DK}"/>
<polygon points="-160,-195 -122,-250 -84,-195" fill="{DK}"/><polygon points="84,-195 122,-250 160,-195" fill="{DK}"/>
<polygon points="-38,-215 0,-275 38,-215" fill="{DK}"/>''',
    "neo_rome": "".join(
        f'<ellipse cx="{s * 175 * math.cos(math.radians(a)):.0f}" cy="{175 * math.sin(math.radians(a)):.0f}" rx="22" ry="48" '
        f'transform="rotate({s * (a - 90) + (0 if s > 0 else 180):.0f} {s * 175 * math.cos(math.radians(a)):.0f} {175 * math.sin(math.radians(a)):.0f})" fill="#2f6b2a" stroke="{DK}" stroke-width="5"/>'
        for s in (1, -1) for a in range(-60, 110, 22)) +
        f'<polygon points="{star(0, -10, 110)}" fill="{DK}"/>',
    "ours": f'''<ellipse cx="0" cy="80" rx="120" ry="100" fill="{DK}"/>
<ellipse cx="-150" cy="-40" rx="45" ry="60" fill="{DK}" transform="rotate(-25 -150 -40)"/>
<ellipse cx="-55" cy="-110" rx="45" ry="62" fill="{DK}" transform="rotate(-8 -55 -110)"/>
<ellipse cx="55" cy="-110" rx="45" ry="62" fill="{DK}" transform="rotate(8 55 -110)"/>
<ellipse cx="150" cy="-40" rx="45" ry="60" fill="{DK}" transform="rotate(25 150 -40)"/>''',
    "pyramides": f'''<polygon points="-230,170 230,170 0,-200" fill="{DK}"/>
<path d="M-85,40 Q0,-40 85,40 Q0,120 -85,40 Z" fill="#ffe9a0"/><circle cx="0" cy="40" r="30" fill="{DK}"/>''',
    "toubab": f'''<rect x="-38" y="-60" width="76" height="230" rx="20" fill="{DK}"/>
<path d="M-20,-50 L-150,-150 M-10,-55 L-60,-200 M10,-55 L70,-205 M20,-50 L160,-140" stroke="{DK}" stroke-width="28" stroke-linecap="round"/>
<circle cx="-150" cy="-160" r="45" fill="{DK}"/><circle cx="-60" cy="-205" r="45" fill="{DK}"/>
<circle cx="70" cy="-210" r="45" fill="{DK}"/><circle cx="160" cy="-150" r="45" fill="{DK}"/>
<path d="{wave(195, 22, 4)}" fill="none" stroke="#2a5aa8" stroke-width="22" stroke-linecap="round"/>''',
    "agartha": f'''<path d="M-250,190 L-40,-200 L10,-120 L60,-180 L250,190 Z" fill="{DK}"/>
<path d="M-55,190 L-55,70 A55,55 0 0 1 55,70 L55,190 Z" fill="#ffe9a0"/>''',
    "dragon": f'''<circle cx="0" cy="0" r="200" fill="#8f1d24" stroke="{DK}" stroke-width="10"/>
<path d="M0,-200 A100,100 0 0 1 0,0 A100,100 0 0 0 0,200 A200,200 0 0 1 0,-200 Z" fill="#ffe08a"/>
<circle cx="0" cy="-100" r="30" fill="#8f1d24"/><circle cx="0" cy="100" r="30" fill="#ffe08a"/>''',
    "mu": f'''<rect x="-150" y="20" width="300" height="60" fill="{DK}"/><rect x="-105" y="-40" width="210" height="60" fill="{DK}"/>
<rect x="-60" y="-100" width="120" height="60" fill="{DK}"/><rect x="-22" y="-150" width="44" height="50" fill="{DK}"/>
''' + "".join(f'<path d="{wave(y, 26, 4)}" fill="none" stroke="#1f4f9c" stroke-width="26" stroke-linecap="round"/>' for y in (100, 160)),
    "roswell": f'''<path d="M-140,40 L140,40 L230,230 L-230,230 Z" fill="#b8f5a0" opacity="0.8"/>
<ellipse cx="0" cy="-30" rx="95" ry="80" fill="#8fd8e8" stroke="{DK}" stroke-width="10"/>
<ellipse cx="0" cy="20" rx="235" ry="62" fill="{DK}"/>
<circle cx="-140" cy="20" r="14" fill="#ffe9a0"/><circle cx="-47" cy="30" r="14" fill="#ffe9a0"/>
<circle cx="47" cy="30" r="14" fill="#ffe9a0"/><circle cx="140" cy="20" r="14" fill="#ffe9a0"/>''',
    "nazca": f'<path d="{spiral()}" fill="none" stroke="{DK}" stroke-width="22" stroke-linecap="round"/>',
}


def dark(c, f):
    return "#%02x%02x%02x" % tuple(int(v * f) for v in c)


os.makedirs(os.path.join(WORK, "svg"), exist_ok=True)
for r in R:
    random.seed(r["tag"])
    c = r["color"]
    sky = "".join(
        f'<circle cx="{random.uniform(0, W):.0f}" cy="{random.uniform(0, H):.0f}" r="{random.choice([2, 2.5, 3, 4])}" fill="#fff6d8" opacity="{random.uniform(0.3, 0.85):.2f}"/>'
        for _ in range(160))
    rays = ""
    for k in range(24):
        a, w = math.radians(k * 15 + 7.5), math.radians(3.5)
        L = 1100
        if k % 2 == 0:
            rays += (f'<path d="M{CX},{CY} L{CX + L * math.cos(a - w):.1f},{CY + L * math.sin(a - w):.1f} '
                     f'L{CX + L * math.cos(a + w):.1f},{CY + L * math.sin(a + w):.1f} Z" fill="{dark(c, 0.95)}" opacity="0.35"/>')
    stars = "".join(
        f'<polygon points="{star(CX + 400 * math.cos(math.radians(-180 + 10 + k * 160 / 11)), CY + 70 + 400 * math.sin(math.radians(-180 + 10 + k * 160 / 11)), 34)}" '
        f'fill="url(#gold)" stroke="#5a3a08" stroke-width="5"/>' for k in range(12))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{dark(c, 0.30)}"/><stop offset="0.6" stop-color="{dark(c, 0.45)}"/><stop offset="1" stop-color="{dark(c, 0.28)}"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#fff2b0" stop-opacity="0.8"/><stop offset="0.45" stop-color="#f2b640" stop-opacity="0.3"/>
    <stop offset="1" stop-color="#f2b640" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="sun" cx="0.45" cy="0.4" r="0.6"><stop offset="0" stop-color="#fff6c8"/><stop offset="0.6" stop-color="#f7cf5a"/><stop offset="1" stop-color="#e09a22"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="0.3" y2="1">
    <stop offset="0" stop-color="#fff0a8"/><stop offset="0.35" stop-color="#f3c447"/><stop offset="0.7" stop-color="#c98a16"/><stop offset="1" stop-color="#8a5a0c"/>
  </linearGradient>
  <clipPath id="disc"><circle cx="0" cy="0" r="268"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{sky}
{rays}
<circle cx="{CX}" cy="{CY}" r="500" fill="url(#glow)"/>
<circle cx="{CX}" cy="{CY}" r="275" fill="url(#sun)" stroke="#f9dc7a" stroke-width="8"/>
{stars}
<g transform="translate({CX},{CY + 15})"><g clip-path="url(#disc)" transform="scale(0.92)">{EMB[r["key"]]}</g></g>
</svg>'''
    with open(os.path.join(WORK, "svg", f'{r["tag"]}.svg'), "w", encoding="utf-8") as f:
        f.write(svg)
print("drapeaux svg ecrits dans", os.path.join(WORK, "svg"))
