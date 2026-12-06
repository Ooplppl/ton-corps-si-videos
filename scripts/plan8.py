"""3 new videos (tcs07-09) with the boy + the fox mascot, QA prevention rules built in.
Writes prompts/tcsp.json (keyframes, Agnes), voice_jobs/tcs07-09.json, /home/claude/tcs/plans8.json (shots) and motion prompts (motion8.json)."""
import json, os
R = '/home/claude/ton-corps-si-videos/'
S = (" Kurzgesagt-like vertical 9:16 science-explainer illustration: flat vector colour fills with one darker cel-shading tone, soft glows and light halos around important elements, "
     "gentle gradients in the background, tiny glowing dots and four-pointed sparkle stars, rich saturated colours (deep navy and violet, coral pink, orange, pale yellow, mint, cyan), "
     "the main subject BIG in the frame, at most two main characters with big clear faces, every limb clearly separated from the body, no thin objects sticking out, never pure black, no outlines, no text, no letters, no numbers, no watermark.")
CROWD = " In the background, a few simple flat background people of medium size (never tiny), well separated, faces made only of two dot eyes, solid colours."
BOY = "the boy from the character reference (dark curly hair, warm dark brown skin, mustard-yellow sweater, teal trousers, red sneakers, big round eyes, pink blush)"
FOX = "the small orange fox mascot from the fox reference (bright orange fur, white chest and white tail tip, big plain white round eyes, dark navy nose and paws, big pointed ears)"
TAKE_B = " Take ONLY the face, hair, skin colour and clothes of the boy from the boy reference image; his pose, framing and setting are new, exactly as described."
TAKE_F = " Take ONLY the look and colours of the fox from the fox reference sheet (one single fox, not the sheet); its pose and setting are new, exactly as described."
FACE = f"EXTREME close-up of the face of {BOY}, the face fills most of the frame and is cropped by the bottom edge, placed in the lower two thirds, empty space at the top third for a title; "
MOVE = (" Animate this exact image like a Kurzgesagt animation: ONE clear main action as described. Smooth, readable, springy motion with a little overshoot. Camera nearly still. "
        "Keep EXACTLY the flat vector art style, colours, faces, skin colour and shapes of the input image in every frame; every character keeps the same number of arms and legs, attached to the body. "
        "Background figures keep their exact shape and colours. No new objects, no text, no morphing, no colour change.")
V = {
 'tcs07': dict(
  voice=["Et si tu bloquais un éternuement ?",
         "Tout commence dans ton nez : une poussière, du pollen ou un peu de poivre vient chatouiller ses capteurs.",
         "Ces capteurs envoient l'alerte à ton cerveau : intrus détecté !",
         "Ton cerveau lance alors le plan d'expulsion : tu inspires un grand coup…",
         "Tes yeux se ferment tout seuls, ta poitrine se serre…",
         "Et l'air sort d'un coup, à toute vitesse. Des milliers de gouttelettes peuvent partir jusqu'à plusieurs mètres.",
         "Si tu bloques tout, nez pincé et bouche fermée, toute cette pression n'a plus de sortie.",
         "Elle peut remonter vers tes oreilles, et dans de très rares cas, abîmer ta gorge.",
         "Et le soleil ? Chez environ une personne sur quatre, regarder une lumière forte fait éternuer.",
         "Alors ne le bloque pas : éternue dans ton coude. Ton nez fait juste son ménage."],
  hook=(FACE + "his nose wrinkles, eyes half closed, mouth open in an 'aaah' just before a huge sneeze, a tiny glowing pollen grain floating in front of his nose; behind him a busy colourful background: swirling coral and violet shapes, glowing pollen dots and sparkle stars.",
        "The same extreme close-up as the first reference image (same boy, same framing, same background), holding back the sneeze: he pinches his nose with two fingers, mouth tightly shut, cheeks puffed, eyes squeezed, little pressure lines around his head."),
  L=[[("Big close-up side view inside a nose shown as a cosy pink tunnel, a glowing yellow pollen grain and a few dust specks touching tiny glowing cyan sensor hairs that light up.", 'Capteurs', "The tiny sensor hairs wiggle and light up one after another as the pollen grain touches them.")],
     [("A glowing cyan signal racing along a glowing nerve path from a nose up to a big pink brain, a red exclamation-mark-shaped warning light glowing on the brain (no letters).", 'Alerte !', "The glowing signal travels up the path and the warning light on the brain flashes twice.")],
     [(f"{BOY} inhaling a huge breath, chest puffed, shoulders up, eyes half closed, glowing cyan air flowing into his mouth, plain colourful background.", 'Inspire', "The boy breathes in deeply, his chest rises, the cyan air lines flow into his mouth."),
      (f"{FOX} sitting next to a big pepper shaker, looking worried, ears flat.", None, "The fox flattens its ears and looks up nervously, its tail swishes once.")],
     [(f"Big close-up of {BOY}'s face, eyes squeezed shut, face scrunched, just before sneezing.", None, "The boy squeezes his eyes harder and his head tilts back slowly, ready to sneeze.")],
     [(f"{BOY} sneezing hugely into the air, a big cloud of tiny glowing cyan droplets bursting forward across the frame, his head thrown forward.", 'Atchoum !', "The cloud of glowing droplets bursts forward and spreads out across the frame."),
      (f"A colourful classroom, {BOY} in the foreground after a sneeze, a cloud of tiny glowing droplets drifting far across the room." + CROWD, 'Plusieurs mètres', "The droplet cloud drifts slowly across the room; the background people lean back a little in surprise.")],
     [(f"{BOY} pinching his nose and closing his mouth, cheeks hugely puffed like a balloon, a glowing red pressure ball trapped inside his head.", 'Bloqué', "The boy's cheeks puff out even more and the red pressure ball inside his head pulses bigger.")],
     [("Cross-section of a cartoon head in a dark navy silhouette: glowing red pressure arrows rushing from the throat up thin tubes towards the ears, the ears glowing orange.", 'Oreilles', "The red pressure arrows rush up the tubes and the ears pulse orange.")],
     [(f"{BOY} stepping out of a dark doorway into bright sunshine, squinting at a big glowing sun, nose twitching.", 'Lumière forte', "The boy squints at the sun and his nose twitches, the sun glows brighter."),
      (f"{FOX} looking up at a bright glowing sun, about to sneeze, eyes closed, nose wrinkled.", '1 sur 4', "The fox wrinkles its nose and does a tiny cute sneeze, its ears bounce.")],
     [(f"{BOY} sneezing politely into the bend of his elbow, a few small glowing droplets caught by his sleeve, he looks proud.", 'Dans le coude', "The boy sneezes into his elbow, then lifts his head and smiles."),
      (f"{BOY} and {FOX} side by side, both smiling, giving a thumbs up and a raised paw, colourful background with sparkles.", None, "The boy and the fox wave happily, the sparkles twinkle.")]]),
 'tcs08': dict(
  voice=["Et si ta peau se hérissait toute seule ?",
         "Tu sors dans le froid, et d'un coup, ta peau se couvre de petites bosses.",
         "Au pied de chaque poil, il y a un muscle minuscule.",
         "Quand tu as froid, ton cerveau envoie un signal, et tous ces muscles se contractent en même temps.",
         "Chaque poil se redresse, et la peau autour fait une petite bosse : c'est la chair de poule.",
         "Chez un renard, les poils redressés gonflent la fourrure et gardent l'air chaud, comme une doudoune.",
         "Mais il n'y a pas que le froid : la peur ou une grande surprise déclenchent le même signal.",
         "C'est l'adrénaline : elle prépare ton corps à réagir, et réveille au passage ces petits muscles.",
         "Certaines personnes arrivent même à la déclencher rien qu'en y pensant.",
         "Alors la prochaine fois, regarde ton bras : des centaines de petits muscles viennent de bouger en même temps."],
  hook=(FACE + "he is shivering in the cold, teeth chattering, a blue scarf, little snowflakes around him; behind him a busy colourful winter-night background: swirling cyan and violet shapes, glowing snowflakes and sparkle stars.",
        "Big close-up of the same boy's forearm from the first reference image, filling the frame, covered in many small round goosebumps with tiny hairs standing up, snowflakes, his surprised eyes peeking from the side."),
  L=[[(f"{BOY} stepping out of a warm house door into a snowy night, shivering, arms crossed, little snowflakes.", 'Froid', "The boy shivers, his shoulders shake and the snowflakes fall slowly.")],
     [("Big cross-section of skin seen like a landscape: a few thick hairs each with a tiny cute pink muscle character at its base, glowing, sparkles.", 'Muscle minuscule', "The tiny muscle characters blink and wave, the glows pulse gently.")],
     [("A big pink brain sending glowing cyan lightning signals down glowing nerve paths towards the skin below.", 'Signal', "Glowing signals race down the paths from the brain, one after another."),
      ("Cross-section of skin: the tiny pink muscle characters all pulling their rope at the same time, straining, cute.", 'Contraction', "The tiny muscles all pull together at once and lean back.")],
     [("Cross-section of skin: the hairs standing straight up, the skin around each one forming a small round bump, glowing sparkles.", 'Chair de poule', "The hairs rise straight up one by one and the small bumps pop up under them.")],
     [(f"{FOX} sitting in the snow with its fur all fluffed up into a big round puffball, cosy and smiling, snowflakes falling.", 'Doudoune', "The fox's fur puffs up bigger like a ball and it smiles cosily, snowflakes fall."),
      (f"Close-up cross-section of {FOX}'s fluffy fur, warm glowing orange air bubbles trapped between the raised hairs, cold blue air outside.", None, "The warm orange air bubbles glow and wobble gently between the hairs.")],
     [(f"{BOY} jumping in surprise as {FOX} pops out from behind a cushion saying boo playfully, both cute, living room.", 'Surprise', "The boy jumps a little in surprise and the fox pops up with its paws raised.")],
     [("Two small glands on top of a kidney shaped organ in a dark navy torso silhouette releasing a glowing yellow wave that spreads through the body.", 'Adrénaline', "A glowing yellow wave spreads out from the glands through the body.")],
     [(f"{BOY} sitting calmly with eyes closed, concentrating, a small glowing thought bubble with a snowflake, goosebumps appearing on his arm.", 'Rien qu\'en y pensant', "The boy concentrates, the thought bubble glows and small bumps pop up on his arm.")],
     [(f"{BOY} looking at his own forearm in amazement, a magnifying glass showing tiny cute muscles under the skin, sparkles.", None, "The boy brings his arm closer and his eyes widen, the sparkles twinkle."),
      (f"{BOY} and {FOX} wrapped in the same big cosy blanket, smiling, snowy window behind.", None, "The boy and the fox snuggle in the blanket and smile, snow falls outside.")]]),
 'tcs09': dict(
  voice=["Et si tu arrêtais de cligner des yeux ?",
         "Tu clignes environ quinze fois par minute, sans même y penser.",
         "À chaque clignement, ta paupière étale un film de larmes sur ton œil, comme un essuie-glace.",
         "Ce film nourrit ton œil et le protège des poussières et des microbes.",
         "Arrête de cligner, et en quelques secondes, ton œil commence à sécher.",
         "Ça pique, ça brûle, et ta vue devient floue.",
         "Ton cerveau finit par forcer le clignement : impossible de tenir longtemps.",
         "Devant un écran, on cligne beaucoup moins souvent, parfois deux fois moins.",
         "Et pourtant, tu ne vois jamais le noir : ton cerveau efface chaque clignement.",
         "Alors toutes les vingt minutes, regarde au loin et cligne. Tes yeux te diront merci."],
  hook=(FACE + "he stares with wide open eyes, not blinking, very focused, eyebrows raised; behind him a busy colourful background: swirling cyan and coral shapes, a glowing ring and sparkle stars.",
        "The same extreme close-up as the first reference image (same boy, same framing, same background), his eyes now red and watery, a single tear, he is struggling not to blink."),
  L=[[(f"Big close-up of {BOY}'s face blinking calmly, a glowing stopwatch floating beside him.", '15 par minute', "The boy blinks twice calmly and the stopwatch hand ticks forward.")],
     [("Huge close-up of a cartoon eye, the eyelid sweeping down like a windscreen wiper and spreading a shiny glowing cyan layer of tears across it.", 'Essuie-glace', "The eyelid sweeps down and up once, spreading the shiny tear layer.")],
     [("A big cartoon eye protected by a glowing shiny bubble layer, tiny cute grumpy dust and microbe characters bouncing off it.", 'Protection', "The little dust and microbe characters bounce off the shiny layer.")],
     [("Huge close-up of a cartoon eye whose shiny surface dries up into dull cracked patches, like a dry desert floor.", 'Ça sèche', "The dry patches spread slowly across the eye surface.")],
     [(f"Close-up of {BOY} rubbing one red eye, wincing, small glowing orange sparks around the eye.", 'Ça pique', "The boy rubs his eye and winces, the sparks flicker."),
      (f"{FOX} looking at the viewer through a blurry wavy haze, the fox squints.", 'Flou', "The fox squints and tilts its head, the haze wobbles.")],
     [("A big pink brain with a cute tiny character pulling a big lever down, a glowing eyelid icon lighting up.", 'Clignement forcé', "The tiny character pulls the lever down and the icon lights up.")],
     [(f"{BOY} at night staring at a glowing phone screen, eyes wide and dry, the blue light on his face.", 'Écrans', "The boy stares at the phone, the screen glow pulses softly on his face.")],
     [("A cartoon eye blinking, with a big pink brain above it holding a glowing paint roller that paints over a small dark band, the view stays bright.", 'Effacé', "The brain rolls the paint roller over the dark band and the view stays bright.")],
     [(f"{BOY} looking far away through a big round window at colourful mountains, relaxed, eyes soft.", 'Regarde au loin', "The boy looks far away and blinks slowly, relaxed."),
      (f"{BOY} and {FOX} side by side blinking together and smiling, colourful sparkles.", None, "The boy and the fox blink at the same time and smile.")]]),
}
im, plans, motion = {}, {}, {}
for v, d in V.items():
    json.dump({"voice": "fr-FR-RemyMultilingualNeural", "rate": "-2%", "lines": d['voice']}, open(R + f'voice_jobs/{v}.json', 'w'), indent=1, ensure_ascii=False)
    im[f'ref_{v.upper()}H'] = {"prompt": d['hook'][0] + TAKE_B + S, "refs": ['A']}
    im[f'{v}_h2'] = {"prompt": d['hook'][1] + S, "refs": [v.upper() + 'H', 'A']}
    shots = []
    for li, L in enumerate(d['L'], 1):
        row = []
        for si, (p, lab, act) in enumerate(L):
            n = f'{v}_{li:02d}{"ab"[si]}'
            refs = (['A'] if BOY in p else []) + (['FX'] if FOX in p else [])
            q = p + (TAKE_B if BOY in p else '') + (TAKE_F if FOX in p else '')
            im[n] = {"prompt": q + S, "refs": refs}
            row.append([f'tcsp/{n}.jpg', lab])
            motion[n] = {"image": f'images/hfk2/{n}.jpg', "prompt": act + ' ' + p.replace(BOY, 'the boy').replace(FOX, 'the small orange fox') + MOVE}
        shots.append(row)
    plans[v] = {'hook': [f'tcsp/ref_{v.upper()}H.jpg', f'tcsp/{v}_h2.jpg'], 'lines': shots}
json.dump({"engine": "agnes", "size": [768, 1344], "style": "", "img_ver": "n1", "pause": 20, "chars": {}, "images": im}, open(R + 'prompts/tcsp.json', 'w'), indent=1, ensure_ascii=False)
json.dump(plans, open('/home/claude/tcs/plans8.json', 'w'), indent=1, ensure_ascii=False)
json.dump(motion, open('/home/claude/tcs/motion8.json', 'w'), indent=1, ensure_ascii=False)
print(len(im), 'images', len(motion), 'clips')
