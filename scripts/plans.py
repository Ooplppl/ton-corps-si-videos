"""Builds plans/tcsNN.json (render plan) + prompts/tcsNN.json (Agnes assets) + voice_jobs/tcsNN.json for the daily videos."""
import json, os, unicodedata, sys
R = '/home/claude/ton-corps-si-videos'
SPR = ("flat 2D vector character illustration in the style of a modern animated science short: completely flat colour fills, one hard-edged darker shadow shape at most, "
       "NO 3D, NO gloss, NO shiny highlights, NO soft airbrushed shading, NO outlines, NO blush, NO teeth. The character IS the named object or creature itself with its real recognisable shape, "
       "a minimal face added: two small simple eyes (dots or small ovals, sometimes half-closed lines) and a tiny mouth or none. Simple geometric silhouette, slightly elongated stylised proportions, "
       "small simple hands and feet, solid-colour clothes for humans with round heads and simplified features, skin in flat warm tones. "
       "Colours: saturated but slightly deep jewel tones (violet #6513AB, lilac #A066ED, sky cyan #36C2F7, candy pink #F789A8, hot pink #E53494, sunflower yellow #F4C50A, teal #15A7A8, orange-red #E55325, mint #2FD3A8). "
       "Isolated on a perfectly plain flat chroma green background (#00B140), whole character visible and centred with wide margins, nothing else, no text, no letters")
PLATE = ("background painting with no characters for a modern vector science explainer: smooth layered shapes, no outlines, soft gradients and glow, "
         "deep dark violet-navy base (#11052E, #371066) with saturated neon accents, simple uncluttered composition with depth, vertical 9:16, no text, no letters")
KEY = ("style reference: a cute original bean-shaped character with rubber-hose arms waving in a dark violet glowing laboratory with neon tubes. " + PLATE)
def norm(w): return ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c.isalnum())
def kw(line, word):
    raw = line.replace('…', '… ').split(); t = norm(word)
    for i, w in enumerate(raw):
        if norm(w).startswith(t) or norm(w.split("'")[-1]).startswith(t) or norm(w.split("’")[-1]).startswith(t): return i
    raise SystemExit(f'keyword {word!r} not in {line!r}')

V = {}
# ------------------------------------------------------------------ tcs02 sommeil
V['tcs02'] = dict(
 title="Et si tu ne dormais pas pendant 3 jours ? 😴", tags=['sommeil', 'cerveau', 'nuit blanche'],
 lines=["Et si tu ne dormais pas pendant trois jours ?",
  "Pendant que tu dors, ton cerveau fait le ménage : il évacue les déchets de la journée. Comme une équipe de nettoyage de nuit.",
  "Mais cette nuit, tu restes éveillé. L'équipe ne passe pas.",
  "Après vingt-quatre heures, tes réflexes ralentissent et ta mémoire flanche. Tu relis trois fois la même phrase.",
  "Ton cerveau émotionnel s'emballe : un rien t'énerve, un rien te fait rire.",
  "Après trente-six heures, des micro-sommeils apparaissent : ton cerveau s'éteint quelques secondes… sans te prévenir.",
  "Le deuxième jour, ta vue te joue des tours : des ombres bougent toutes seules.",
  "Le troisième jour, tu perds le fil au milieu de tes phrases.",
  "Le record ? Un lycéen américain est resté onze jours éveillé, en 1964, pour une expérience. À ne pas refaire.",
  "Bonne nouvelle : une bonne nuit, et l'équipe de nettoyage revient. Alors va dormir. Oui, toi, à cette heure-ci."],
 moods=[['mystere', None], ['curieux', None], ['mystere', None], ['curieux', None], ['tension', None], ['tension', None], ['mystere', 'vent'], ['tension', None], ['curieux', None], ['joyeux', None]],
 transitions={1: 'iris', 2: 'slide', 3: 'zoomin', 4: 'flash', 5: 'curtain', 6: 'iris', 7: 'slide', 8: 'flash', 9: 'iris'}, curtain='clock',
 sprites={'teen': 1150, 'teen_zombie': 1150, 'cleaners': 600, 'brain_tired': 560, 'brain_mad': 560, 'lamp': 640, 'shadow': 700, 'clock': 560, 'bed': 620},
 chars={'teen': "a teenage boy with messy dark curly hair, a cyan hoodie, dark trousers, round head, standing, full body",
  'teen_zombie': "the same teenage boy as in reference image 1, exhausted, slumped, huge dark circles under half-closed eyes, arms hanging, full body",
  'cleaners': "a team of three tiny cleaning-crew characters shaped like soap bubbles, each holding a broom or a mop, cheerful",
  'brain_tired': "a pink brain character with heavy dark circles under its eyes, yawning, droopy",
  'brain_mad': "a pink brain character overreacting with a red angry face and steam puffs, tiny fists raised",
  'lamp': "a desk lamp character switching off and falling asleep, little zzz, light fading",
  'shadow': "a harmless silly wobbly purple shadow blob creature with big white eyes, sneaky pose",
  'clock': "an alarm clock character with tired half-closed eyes, little legs running",
  'bed': "a cozy bed character smiling with the blanket open like welcoming arms, pillow puffed"},
 refs={'teen_zombie': ['teen']},
 plates={'bg_room': "a teenager's bedroom at night, glowing phone screen, window with a big moon, dark violet light",
         'bg_brain': "inside a giant brain: neon violet tunnels with glowing connected neurons and soft particles"},
 shots=[dict(line=0, at='Et', type='title', char='teen', title=['ET SI TU NE', 'DORMAIS PAS', '3 JOURS ?'], bg='rays', pal=5),
  dict(line=1, at='Pendant', type='plate', plate='bg_room', char=None),
  dict(line=1, at='cerveau', type='char', char='brain_tired', scale=1.2, pill='cerveau', pill_col='purple', bg='stars', pal=0),
  dict(line=1, at='évacue', type='many', char='cleaners', n=3, scale=.8, pill='nettoyage de nuit', pill_col='cyan'),
  dict(line=2, at='Mais', type='char', char='teen', scale=.8, y=.92, bub='Encore une vidéo…', bg='dots', pal=8),
  dict(line=2, at="L'équipe", type='char', char='cleaners', scale=1.1, bub='On rentre ?', pill='ménage annulé', pill_col='red'),
  dict(line=3, at='Après', type='stat', value='24 h', label='sans dormir', char='clock', scale=.7, bg='grid', pal=1),
  dict(line=3, at='réflexes', type='char', char='teen_zombie', scale=.8, y=.92, pill='réflexes au ralenti', pill_col='orange'),
  dict(line=3, at='relis', type='char', char='brain_tired', scale=1.3, bub='…quoi ?'),
  dict(line=4, at='Ton', type='plate', plate='bg_brain'),
  dict(line=4, at='énerve', type='char', char='brain_mad', scale=1.4, wob=8, alarm=True, bg='rays', pal=7, shake=14),
  dict(line=4, at='rire', type='char', char='brain_mad', scale=1.2, bub='HAHA', pill='montagnes russes', pill_col='pink'),
  dict(line=5, at='Après', type='stat', from_=0, to=36, suffix=' h', label='sans dormir', bg='stars', pal=0),
  dict(line=5, at='micro', type='char', char='lamp', scale=1.2, pill='micro-sommeil', pill_col='purple'),
  dict(line=5, at='prévenir', type='char', char='teen_zombie', scale=.8, y=.92, bub='zzz…', shake=6),
  dict(line=6, at='Le', type='stat', value='Jour 2', label='', bg='waves', pal=1),
  dict(line=6, at='ombres', type='char', char='shadow', scale=1.2, wob=6, bub='Coucou', bg='stars', pal=8),
  dict(line=7, at='Le', type='stat', value='Jour 3', label='', bg='zigzag', pal=5),
  dict(line=7, at='perds', type='char', char='teen_zombie', scale=.8, y=.92, bub='Je disais quoi ?', shake=8),
  dict(line=8, at='Le', type='stat', value='11 jours', label='le record (1964)', bg='rays', pal=4, flash=1),
  dict(line=8, at='expérience', type='char', char='clock', scale=1.2, pill='expérience', pill_col='blue'),
  dict(line=8, at='refaire', type='char', char='brain_tired', scale=1.3, pill='À NE PAS REFAIRE', pill_col='red', shake=10),
  dict(line=9, at='Bonne', type='char', char='cleaners', scale=1.1, pill="l'équipe revient", pill_col='cyan', bg='blobs', pal=2),
  dict(line=9, at='va', type='char', char='bed', scale=1.2),
  dict(line=9, at='Oui', type='end', char='teen', title=['VA DORMIR.'], scale=.8)])

# ------------------------------------------------------------------ tcs03 ventre qui gargouille
V['tcs03'] = dict(
 title="Pourquoi ton ventre gargouille ? 🫃", tags=['ventre', 'digestion', 'estomac', 'intestin'],
 lines=["Pourquoi ton ventre gargouille ?",
  "Ce bruit, ce n'est pas ton estomac qui a faim. C'est un grand ménage.",
  "Quand ton ventre est vide, toutes les une à deux heures environ, une vague de contractions traverse ton estomac et ton intestin.",
  "Elle balaie les restes du dernier repas, comme un balai géant.",
  "Mais le tuyau est presque vide : il ne reste que de l'air et un peu de liquide.",
  "Alors quand la vague les pousse… ça résonne. Comme quand tu souffles dans une bouteille vide.",
  "Après un repas, ton ventre fait aussi ces bruits… mais la nourriture les étouffe.",
  "En même temps, ton estomac envoie une hormone à ton cerveau : la ghréline. Le message est simple : nourris-moi.",
  "Et ton intestin grêle mesure environ six mètres. De quoi faire de l'écho.",
  "Donc la prochaine fois que ton ventre gargouille en plein cours, dis simplement : c'est le ménage."],
 moods=[['curieux', None], ['curieux', None], ['mystere', None], ['joyeux', None], ['mystere', 'vent'], ['curieux', None], ['curieux', None], ['tension', None], ['curieux', None], ['joyeux', None]],
 transitions={1: 'iris', 2: 'zoomin', 3: 'slide', 4: 'iris', 5: 'flash', 6: 'slide', 7: 'curtain', 8: 'iris', 9: 'flash'}, curtain='broom',
 sprites={'girl': 1150, 'stomach': 600, 'wave': 520, 'broom': 640, 'bubble': 420, 'bottle': 620, 'sandwich': 520, 'ghrelin': 460, 'brain': 520, 'tube': 700},
 chars={'girl': "a teenage girl with a high puffy bun, a yellow sweater, purple trousers, round head, standing, holding her belly, embarrassed, full body",
  'stomach': "a pink stomach character, bean-shaped, with a tiny worried face, rumbling vibration lines",
  'wave': "a cute blue wave character with a determined face, rolling forward",
  'broom': "a giant broom character with a cheerful face, sweeping, dust puffs",
  'bubble': "a round air bubble character, transparent cyan, with a cheeky face",
  'bottle': "an empty glass bottle character with a surprised face, sound waves coming out of its neck",
  'sandwich': "a happy sandwich character with lettuce and cheese, giving a thumbs up",
  'ghrelin': "a tiny messenger molecule character shaped like a little orange star with wings, carrying an envelope",
  'brain': "a pink brain character reading a letter, hungry face, drooling",
  'tube': "a long curly pink intestine tube character coiled like a spring, with a small happy face at one end"},
 plates={'bg_belly': "inside a human belly: soft pink and violet curved tunnels of the intestine with gentle glow",
         'bg_class': "a classroom in daylight seen from the back, rows of desks, big window, violet and yellow tones"},
 shots=[dict(line=0, at='Pourquoi', type='title', char='girl', title=['POURQUOI TON', 'VENTRE', 'GARGOUILLE ?'], bg='rays', pal=3),
  dict(line=1, at='Ce', type='char', char='stomach', scale=1.3, wob=6, bub='GRRR', bg='dots', pal=7),
  dict(line=1, at='ménage', type='char', char='broom', scale=1.2, pill='grand ménage', pill_col='purple'),
  dict(line=2, at='Quand', type='plate', plate='bg_belly'),
  dict(line=2, at='une', type='stat', value='1 à 2 h', label='entre deux vagues', bg='grid', pal=1),
  dict(line=2, at='vague', type='many', char='wave', n=3, scale=.8, pill='vague de contractions', pill_col='cyan'),
  dict(line=3, at='Elle', type='char', char='broom', scale=1.3, wob=5, bg='zigzag', pal=6),
  dict(line=3, at='géant', type='char', char='broom', scale=1.7, bub='Place !'),
  dict(line=4, at='Mais', type='char', char='tube', scale=1.1, pill='presque vide', pill_col='orange', bg='stars', pal=0),
  dict(line=4, at='air', type='many', char='bubble', n=4, scale=.7, pill='air + liquide', pill_col='blue'),
  dict(line=5, at='Alors', type='char', char='wave', scale=1.2, shake=10, bg='rays', pal=2),
  dict(line=5, at='résonne', type='char', char='stomach', scale=1.4, wob=10, bub='GLOUGLOU', shake=12),
  dict(line=5, at='Comme', type='char', char='bottle', scale=1.2, pill='effet bouteille', pill_col='purple'),
  dict(line=6, at='Après', type='char', char='sandwich', scale=1.2, bg='blobs', pal=4),
  dict(line=6, at='étouffe', type='duo', chars=['sandwich', 'bubble'], scale=.75, bub='chut…'),
  dict(line=7, at='En', type='char', char='stomach', scale=1.1, bg='waves', pal=5),
  dict(line=7, at='ghréline', type='char', char='ghrelin', scale=1.3, pill='ghréline', pill_col='orange'),
  dict(line=7, at='nourris', type='char', char='brain', scale=1.3, bub='Nourris-moi !'),
  dict(line=8, at='Et', type='char', char='tube', scale=1.2, bg='stars', pal=8),
  dict(line=8, at='six', type='stat', from_=0, to=6, suffix=' m', label='intestin grêle', char='tube', scale=.5),
  dict(line=9, at='Donc', type='plate', plate='bg_class'),
  dict(line=9, at='gargouille', type='char', char='girl', scale=.8, y=.92, bub='…', bg='dots', pal=3),
  dict(line=9, at='dis', type='end', char='broom', title=["C'EST LE", 'MÉNAGE.'], scale=1.0)])

# ------------------------------------------------------------------ tcs04 respiration retenue
V['tcs04'] = dict(
 title="Que se passe-t-il quand tu retiens ta respiration ? 🫁", tags=['respiration', 'apnée', 'poumons', 'CO2'],
 lines=["Que se passe-t-il quand tu retiens ta respiration ?",
  "Inspire… et bloque.",
  "Les premières secondes, tout va bien. Ton sang est encore plein d'oxygène.",
  "Mais un autre gaz monte : le CO₂, le déchet de tes cellules.",
  "Ce n'est pas le manque d'oxygène qui te fait suffoquer. C'est ce CO₂. Des capteurs dans ton cerveau le repèrent et déclenchent l'alarme.",
  "Ton diaphragme commence à se contracter tout seul, comme s'il frappait à la porte.",
  "La plupart des gens tiennent entre trente secondes et une minute et demie.",
  "Des apnéistes entraînés tiennent plus de onze minutes, sans bouger.",
  "Et si tu veux aller jusqu'au bout ? Impossible. Ton corps reprend le contrôle et te force à respirer.",
  "Tu peux mentir à beaucoup de monde… mais pas à ton cerveau. Allez, tu peux respirer."],
 moods=[['mystere', None], ['tension', None], ['curieux', None], ['mystere', None], ['tension', None], ['tension', None], ['curieux', None], ['mystere', 'eau'], ['tension', None], ['joyeux', None]],
 transitions={1: 'zoomin', 2: 'iris', 3: 'slide', 4: 'flash', 5: 'iris', 6: 'slide', 7: 'zoomin', 8: 'flash', 9: 'iris'}, curtain='co2',
 sprites={'boy': 1150, 'boy_red': 1150, 'lungs': 620, 'o2': 380, 'co2': 420, 'sensor': 520, 'diaphragm': 600, 'diver': 760, 'brain': 520},
 chars={'boy': "a boy with short red hair, a teal t-shirt, cheeks puffed full of air, holding his breath, full body",
  'boy_red': "the same boy as in reference image 1, face turning purple, eyes bulging, still holding his breath, full body",
  'lungs': "a pair of pink lungs characters, puffed up, holding hands, nervous smile",
  'o2': "a cute round blue oxygen molecule character with two bubbles, happy",
  'co2': "a grumpy dark grey carbon dioxide molecule character, three bubbles, sneaky look",
  'sensor': "a tiny round radar sensor character with an antenna and a flashing red light, alarmed",
  'diaphragm': "a dome-shaped pink muscle character like a trampoline, jumping and knocking with a tiny fist",
  'diver': "a calm free diver character in a sleek teal wetsuit and mask, floating peacefully, eyes closed",
  'brain': "a pink brain character as a strict boss with a whistle, pointing"},
 refs={'boy_red': ['boy']},
 plates={'bg_lungs': "inside the chest: two giant glowing lungs like pink trees in a dark violet space, soft particles",
         'bg_sea': "deep blue underwater scene with light rays from the surface, calm, simple shapes"},
 shots=[dict(line=0, at='Que', type='title', char='boy', title=['ET SI TU', 'RETIENS TA', 'RESPIRATION ?'], bg='rays', pal=2),
  dict(line=1, at='Inspire', type='char', char='lungs', scale=1.3, pill='inspire…', pill_col='cyan', bg='blobs', pal=2),
  dict(line=1, at='bloque', type='char', char='boy', scale=.85, y=.92, pill='STOP', pill_col='red', shake=8),
  dict(line=2, at='Les', type='plate', plate='bg_lungs'),
  dict(line=2, at='sang', type='many', char='o2', n=5, scale=.7, pill='plein d\'oxygène', pill_col='blue'),
  dict(line=3, at='Mais', type='char', char='co2', scale=1.2, bg='stars', pal=0),
  dict(line=3, at='CO₂', type='many', char='co2', n=4, scale=.7, pill='CO₂ qui monte', pill_col='orange'),
  dict(line=4, at='Ce', type='duo', chars=['o2', 'co2'], scale=.9, bg='split', pal=5),
  dict(line=4, at="C'est", type='char', char='co2', scale=1.4, bub='Coupable !'),
  dict(line=4, at='capteurs', type='char', char='sensor', scale=1.3, alarm=True, pill='ALARME', pill_col='red', shake=12),
  dict(line=5, at='Ton', type='char', char='diaphragm', scale=1.2, bg='zigzag', pal=7),
  dict(line=5, at='frappait', type='char', char='diaphragm', scale=1.4, wob=10, bub='TOC TOC', shake=12),
  dict(line=6, at='La', type='char', char='boy_red', scale=.85, y=.92, bg='dots', pal=4),
  dict(line=6, at='trente', type='stat', value='30 s – 1 min 30', label='pour la plupart des gens'),
  dict(line=7, at='Des', type='plate', plate='bg_sea'),
  dict(line=7, at='onze', type='stat', from_=0, to=11, suffix=' min', label='apnéistes entraînés', char='diver', scale=.6),
  dict(line=8, at='Et', type='char', char='boy_red', scale=.85, y=.92, bg='rays', pal=7),
  dict(line=8, at='Impossible', type='char', char='brain', scale=1.4, pill='IMPOSSIBLE', pill_col='red', flash=1),
  dict(line=8, at='force', type='char', char='lungs', scale=1.4, bub='AAAH', pill='respiration forcée', pill_col='cyan'),
  dict(line=9, at='Tu', type='char', char='brain', scale=1.2, bub='Je vois tout.', bg='stars', pal=0),
  dict(line=9, at='Allez', type='end', char='boy', title=['TU PEUX', 'RESPIRER.'], scale=.8)])

# ------------------------------------------------------------------ tcs05 doigts fripés
V['tcs05'] = dict(
 title="Pourquoi tes doigts fripent dans l'eau ? 🖐️", tags=['peau', 'doigts', 'nerfs', 'bain'],
 lines=["Pourquoi tes doigts fripent dans l'eau ?",
  "On croit que la peau gonfle parce qu'elle boit l'eau. Faux.",
  "Le vrai responsable… c'est ton système nerveux.",
  "Après environ cinq minutes dans l'eau, tes nerfs envoient un ordre aux petits vaisseaux sous ta peau : rétrécissez !",
  "Le bout de tes doigts perd un peu de volume… mais la peau ne rétrécit pas. Elle se plisse, comme un ballon qui se dégonfle.",
  "La preuve : chez les personnes dont les nerfs des doigts sont abîmés, les doigts ne fripent pas.",
  "Et ça ne se passe que sur les mains et les pieds.",
  "À quoi ça sert ? Une étude a montré qu'avec des doigts fripés, on attrape mieux les objets mouillés. Comme des pneus pluie.",
  "Dès que tu sors de l'eau, tout revient en place en quelques minutes.",
  "Donc tes doigts ne vieillissent pas… ils mettent juste leurs pneus pluie."],
 moods=[['curieux', 'eau'], ['curieux', 'eau'], ['mystere', None], ['tension', None], ['curieux', None], ['mystere', None], ['curieux', None], ['joyeux', None], ['curieux', 'eau'], ['joyeux', None]],
 transitions={1: 'iris', 2: 'flash', 3: 'zoomin', 4: 'slide', 5: 'iris', 6: 'slide', 7: 'curtain', 8: 'iris', 9: 'flash'}, curtain='tire',
 sprites={'kid': 1150, 'hand': 640, 'hand_wrinkly': 640, 'nerve': 640, 'vessels': 560, 'balloon': 600, 'foot': 520, 'tire': 600, 'soap': 460},
 chars={'kid': "a kid with short braids, wearing a pink swimsuit and orange swim ring, standing, full body",
  'hand': "a smooth cartoon hand character with a happy face on the palm, fingers spread",
  'hand_wrinkly': "the same cartoon hand as in reference image 1 but with very wrinkly pruney fingertips, surprised face",
  'nerve': "a long electric yellow nerve shaped like a zigzag lightning cable, with a small commander face (two eyes, tiny mouth) at its top end, no human body, no clothes, no legs",
  'vessels': "a group of tiny red blood vessel tube characters squeezing themselves thinner, obeying",
  'balloon': "a deflating pink balloon character with wrinkles, sighing",
  'foot': "a cartoon foot character with wrinkly toes, wiggling, cheeky",
  'tire': "a rain tire character with deep treads, cool sunglasses, splashing water",
  'soap': "a soap bar character with bubbles, slipping"},
 refs={'hand_wrinkly': ['hand']},
 plates={'bg_bath': "a bathroom with a bathtub full of bubbles, tiles, soft cyan and violet light",
         'bg_nerves': "inside a finger: glowing yellow nerve lines and red vessels in dark violet, soft particles"},
 shots=[dict(line=0, at='Pourquoi', type='title', char='kid', title=['POURQUOI TES', 'DOIGTS', 'FRIPENT ?'], bg='rays', pal=6),
  dict(line=1, at='On', type='plate', plate='bg_bath'),
  dict(line=1, at='gonfle', type='char', char='hand', scale=1.2, bub='Je bois l\'eau ?', bg='dots', pal=2),
  dict(line=1, at='Faux', type='char', char='hand', scale=1.3, pill='FAUX', pill_col='red', shake=10, flash=1),
  dict(line=2, at='Le', type='char', char='nerve', scale=1.2, pill='système nerveux', pill_col='purple', bg='stars', pal=0),
  dict(line=3, at='Après', type='stat', from_=0, to=5, suffix=' min', label="dans l'eau", bg='waves', pal=2),
  dict(line=3, at='nerfs', type='plate', plate='bg_nerves'),
  dict(line=3, at='rétrécissez', type='char', char='nerve', scale=1.3, bub='Rétrécissez !', shake=6),
  dict(line=4, at='Le', type='char', char='vessels', scale=1.2, pill='moins de volume', pill_col='orange', bg='grid', pal=1),
  dict(line=4, at='plisse', type='char', char='hand_wrinkly', scale=1.3),
  dict(line=4, at='ballon', type='char', char='balloon', scale=1.2, bub='pfff…'),
  dict(line=5, at='La', type='char', char='nerve', scale=1.1, pill='la preuve', pill_col='blue', bg='split', pal=5),
  dict(line=5, at='fripent', type='char', char='hand', scale=1.3, bub='Toujours lisse !'),
  dict(line=6, at='Et', type='duo', chars=['hand_wrinkly', 'foot'], scale=.8, pill='mains + pieds', pill_col='pink', bg='blobs', pal=3),
  dict(line=7, at='À', type='char', char='soap', scale=1.2, wob=8, bg='rays', pal=4),
  dict(line=7, at='attrape', type='char', char='hand_wrinkly', scale=1.3, pill='meilleure prise', pill_col='cyan'),
  dict(line=7, at='pneus', type='char', char='tire', scale=1.3, pill='pneus pluie', pill_col='purple', flash=1),
  dict(line=8, at='Dès', type='char', char='kid', scale=.85, y=.92, bg='dots', pal=6),
  dict(line=8, at='minutes', type='char', char='hand', scale=1.2, bub='Me revoilà !'),
  dict(line=9, at='Donc', type='char', char='hand_wrinkly', scale=1.2, bg='zigzag', pal=7),
  dict(line=9, at='pneus', type='end', char='tire', title=['PNEUS', 'PLUIE.'], scale=1.0)])

# ------------------------------------------------------------------ tcs06 hoquet
V['tcs06'] = dict(
 title="Pourquoi tu as le hoquet ? 😮", tags=['hoquet', 'diaphragme', 'respiration'],
 lines=["Pourquoi tu as le hoquet ?",
  "Sous tes poumons, il y a un grand muscle en forme de dôme : ton diaphragme. C'est lui qui te fait respirer.",
  "Parfois, il se contracte tout seul, d'un coup. Comme un trampoline qui saute sans prévenir.",
  "L'air rentre brusquement… et une petite porte dans ta gorge se referme aussitôt.",
  "L'air tape contre la porte fermée : hic !",
  "Qu'est-ce qui l'énerve ? Manger trop vite, une boisson gazeuse, un fou rire… tout ce qui gonfle ou irrite le haut du ventre.",
  "Le plus souvent, ça s'arrête tout seul en quelques minutes.",
  "Sauf pour un Américain, Charles Osborne : il a eu le hoquet pendant soixante-huit ans.",
  "Les remèdes de grand-mère, comme retenir sa respiration ou boire de l'eau, aident certaines personnes… mais aucun n'est garanti.",
  "Et faire peur à quelqu'un ? Ça marche surtout… pour se venger."],
 moods=[['curieux', None], ['curieux', None], ['joyeux', None], ['tension', None], ['joyeux', None], ['curieux', None], ['curieux', None], ['mystere', None], ['curieux', None], ['joyeux', None]],
 transitions={1: 'iris', 2: 'slide', 3: 'zoomin', 4: 'flash', 5: 'iris', 6: 'slide', 7: 'flash', 8: 'curtain', 9: 'iris'}, curtain='soda',
 sprites={'man': 1150, 'diaphragm': 620, 'door': 620, 'air': 420, 'soda': 600, 'burger': 520, 'laugh': 560, 'old': 1100, 'glass': 520, 'ghost': 760},
 chars={'man': "a young man with a round beard, an orange hoodie, blue jeans, round head, standing, jumping slightly with a 'hic' face, full body",
  'diaphragm': "a dome-shaped pink muscle character shaped like a trampoline, bouncing wildly, surprised face",
  'door': "a tiny round flap-door character (the glottis) slamming shut, surprised face, small hinges",
  'air': "a round puff of air character, light blue, bumping its head, dizzy stars",
  'soda': "a fizzy soda can character with bubbles exploding out, cheeky face",
  'burger': "a burger character eating way too fast, crumbs flying",
  'laugh': "a laughing emoji-like round yellow character rolling with laughter, tears of joy",
  'old': "an old man with a big white mustache and a tiny hat, cartoon, looking tired but funny, full body",
  'glass': "a glass of water character offering itself, hopeful smile",
  'ghost': "a silly harmless bedsheet ghost character shouting BOO with arms up, playful"},
 plates={'bg_chest': "inside the chest: a big pink dome muscle under two lungs in a glowing dark violet space",
         'bg_kitchen': "a colourful cartoon kitchen with a fridge and a table, warm yellow and pink tones"},
 shots=[dict(line=0, at='Pourquoi', type='title', char='man', title=['POURQUOI TU', 'AS LE', 'HOQUET ?'], bg='rays', pal=4),
  dict(line=1, at='Sous', type='plate', plate='bg_chest'),
  dict(line=1, at='diaphragme', type='char', char='diaphragm', scale=1.2, pill='diaphragme', pill_col='pink', bg='stars', pal=0),
  dict(line=2, at='Parfois', type='char', char='diaphragm', scale=1.3, wob=10, shake=12, bg='zigzag', pal=3),
  dict(line=2, at='trampoline', type='char', char='diaphragm', scale=1.5, bub='BOING'),
  dict(line=3, at="L'air", type='char', char='air', scale=1.3, bg='rays', pal=2),
  dict(line=3, at='porte', type='char', char='door', scale=1.3, pill='la glotte', pill_col='purple'),
  dict(line=4, at="L'air", type='duo', chars=['air', 'door'], scale=.9, bg='dots', pal=7),
  dict(line=4, at='hic', type='char', char='man', scale=.9, y=.92, bub='HIC !', shake=16, flash=1),
  dict(line=5, at="Qu'est-ce", type='plate', plate='bg_kitchen'),
  dict(line=5, at='Manger', type='char', char='burger', scale=1.2, pill='trop vite', pill_col='orange', bg='blobs', pal=4),
  dict(line=5, at='gazeuse', type='char', char='soda', scale=1.3, wob=6, pill='gazeux', pill_col='cyan'),
  dict(line=5, at='rire', type='char', char='laugh', scale=1.3, pill='fou rire', pill_col='pink'),
  dict(line=6, at='Le', type='char', char='man', scale=.85, y=.92, bub='Ouf.', bg='waves', pal=6),
  dict(line=6, at='minutes', type='stat', value='quelques min', label='en général'),
  dict(line=7, at='Sauf', type='char', char='old', scale=.85, y=.92, bg='rays', pal=5),
  dict(line=7, at='soixante', type='stat', from_=0, to=68, suffix=' ans', label='de hoquet (record)', char='old', scale=.5, flash=1),
  dict(line=8, at='Les', type='char', char='glass', scale=1.2, bg='dots', pal=2),
  dict(line=8, at='garanti', type='char', char='man', scale=.85, y=.92, pill='pas garanti', pill_col='red'),
  dict(line=9, at='Et', type='char', char='ghost', scale=1.2, bub='BOUH !', shake=14, bg='stars', pal=0),
  dict(line=9, at='venger', type='end', char='man', title=['POUR SE', 'VENGER.'], scale=.85)])

# ------------------------------------------------------------------ casting (measured on the 10 reference shorts)
SPR_OBJ = SPR.replace("The character IS the named object or creature itself with its real recognisable shape, "
    "a minimal face added: two small simple eyes (dots or small ovals, sometimes half-closed lines) and a tiny mouth or none.",
    "A single plain OBJECT alone, drawn with its real recognisable shape: NO person, NO human, NO human body, NO head, NO clothes, NO arms, NO legs, NO hands, NO face, NO eyes, NO mouth. It is an inanimate thing, not a character, nobody holds it.").replace('character illustration', 'object illustration').replace('whole character visible', 'whole object visible')
CAST = {
 'tcs02': dict(hero='teen', faces=['brain_tired', 'brain_mad', 'cleaners', 'shadow'],
   poses={'teen_think': "the same teenage boy as in reference image 1, thinking, one finger on his chin, looking up, full body",
          'teen_wow': "the same teenage boy as in reference image 1, shocked, mouth open, both hands on his cheeks, full body"},
   obj={'lamp': "a desk lamp switched off, light fading", 'clock': "a round alarm clock with two bells, hands pointing at 3 o'clock",
        'bed': "a cozy single bed with the blanket open and a puffed pillow"}),
 'tcs03': dict(hero='girl', faces=['stomach', 'broom', 'brain'],
   poses={'girl_think': "the same teenage girl as in reference image 1, thinking, one finger on her chin, looking up, full body",
          'girl_wow': "the same teenage girl as in reference image 1, surprised, mouth open, hands up, full body"},
   obj={'wave': "a curling blue water wave", 'bubble': "a round transparent cyan air bubble with a small white reflection",
        'bottle': "an empty glass bottle with sound wave arcs coming out of its neck", 'sandwich': "a sandwich with lettuce and cheese",
        'ghrelin': "a little orange star-shaped molecule with small wings carrying an envelope", 'tube': "a long curly pink intestine tube coiled like a spring"}),
 'tcs04': dict(hero='boy', faces=['co2', 'diaphragm', 'brain'],
   poses={'boy_think': "the same boy as in reference image 1, breathing normally, thinking, one finger on his chin, full body",
          'boy_wow': "the same boy as in reference image 1, gasping for air with his mouth wide open, arms up, full body"},
   obj={'lungs': "a pair of pink human lungs, puffed up", 'o2': "a blue oxygen molecule made of two round spheres",
        'sensor': "a small round radar sensor with an antenna and a flashing red light", 'diver': "a free diver in a sleek teal wetsuit, mask and long fins, floating horizontally, seen from the side"}),
 'tcs05': dict(hero='kid', faces=['hand', 'hand_wrinkly', 'nerve'],
   poses={'kid_think': "the same kid as in reference image 1, thinking, one finger on the chin, looking up, full body",
          'kid_wow': "the same kid as in reference image 1, amazed, looking at her own raised hands, full body"},
   obj={'vessels': "a bundle of thin red blood vessel tubes squeezed narrow", 'balloon': "a deflating pink balloon with wrinkles",
        'foot': "a bare cartoon foot with wrinkly toes", 'tire': "a rain tire with deep zigzag treads splashing water", 'soap': "a pink soap bar with a few bubbles"}),
 'tcs06': dict(hero='man', faces=['diaphragm', 'door', 'ghost'],
   poses={'man_think': "the same young man as in reference image 1, thinking, one finger on his chin, looking up, full body",
          'man_wow': "the same young man as in reference image 1, startled, jumping with arms up, eyes wide, full body"},
   obj={'air': "a round light blue puff of air with motion lines", 'soda': "a soda can with fizzy bubbles bursting out of the top",
        'burger': "a burger with crumbs flying", 'laugh': "a big yellow speech burst with laughing sound lines",
        'glass': "a full glass of water", 'old': "a tiny old-fashioned straw hat and a big white mustache floating"}),
}
def apply_cast(vid, d):
    c = CAST[vid]; hero = c['hero']
    for k, p in c['obj'].items(): d['chars'][k] = '@OBJ@' + p
    for k, p in c['poses'].items():
        d['chars'][k] = p; d['sprites'][k] = d['sprites'][hero]; d.setdefault('refs', {})[k] = [hero]
    heroes = [hero] + [k for k in d['refs'] if d['refs'][k] == [hero]]
    sh = d['shots']; has = lambda s: s.get('char') in heroes
    target = round(.42 * len(sh)); n = sum(has(s) for s in sh); i = 0
    for s in sh:  # the hero reacts beside faceless objects, stats and plates, cycling poses
        if n >= target: break
        if has(s) or s['type'] in ('title', 'end', 'duo', 'trio', 'many') or s.get('char') in c['faces']: continue
        s['with'] = heroes[1:][i % (len(heroes) - 1)]; i += 1; n += 1
    d['hero_share'] = n / len(sh)
for _v, _d in V.items(): apply_cast(_v, _d)

if __name__ == '__main__':
    os.makedirs(f'{R}/plans', exist_ok=True)
    for vid, d in V.items():
        for sh in d['shots']:
            sh['w'] = kw(d['lines'][sh['line']], sh.pop('at'))
            if 'from_' in sh: sh['from'] = sh.pop('from_')
        plan = {k: d[k] for k in ('lines', 'moods', 'transitions', 'curtain', 'sprites', 'shots')}
        plan['plates'] = list(d['plates'])
        json.dump(plan, open(f'{R}/plans/{vid}.json', 'w'), ensure_ascii=False, indent=1)
        imgs = {}
        bases = set(x for v in d.get('refs', {}).values() for x in v)
        for k, p in d['chars'].items():
            if k in bases: continue
            refs = d.get('refs', {}).get(k, [])
            if refs: imgs[k] = {'prompt': "Reference image 1 shows the character to keep identical (same face, colours, clothes). " + p + ". " + SPR, 'refs': refs}
            elif p.startswith('@OBJ@'): imgs[k] = {'prompt': p[5:] + ". " + SPR_OBJ, 'refs': []}
            else: imgs[k] = {'prompt': p + ". " + SPR, 'refs': []}
        for k, p in d['plates'].items(): imgs[k] = {'prompt': p + ". " + PLATE, 'refs': []}
        # refs are resolved by gen.py as images/<batch>/ref_<KEY>.jpg -> make the base chars available as ref_ files too
        P = {'engine': 'agnes', 'size': [768, 1344], 'style': '', 'img_ver': 'v2', 'pause': 27, 
             'chars': {k.upper(): d['chars'][k] + ". " + SPR for k in set(x for v in d.get('refs', {}).values() for x in v)}, 'images': imgs}
        for k, v in imgs.items():
            if v['refs']: v['refs'] = [x.upper() for x in v['refs']]
        json.dump(P, open(f'{R}/prompts/{vid}.json', 'w'), ensure_ascii=False, indent=1)
        json.dump({'voice': 'fr-FR-RemyMultilingualNeural', 'rate': '-2%', 'lines': d['lines']}, open(f'{R}/voice_jobs/{vid}.json', 'w'), ensure_ascii=False, indent=1)
        json.dump({'title': d['title'], 'tags': d['tags']}, open(f'{R}/plans/{vid}_meta.json', 'w'), ensure_ascii=False, indent=1)
        print(vid, len(d['shots']), 'shots', len(imgs), 'images', 'hero %.0f%%' % (100 * d['hero_share']))
