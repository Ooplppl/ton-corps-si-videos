"""5 videos (tcs02-06) in the v7 style: one AI keyframe per idea (Kurzgesagt-like, boy A), animated in code by gen7.py.
Writes prompts/tcsn.json (keyframes) and /home/claude/tcs/plans7.json (shots per voice line)."""
import json, shutil, os
R = '/home/claude/ton-corps-si-videos/'
S = (" Kurzgesagt-like vertical 9:16 science-explainer illustration in exactly the drawing style of the reference images (style only, never copy their subjects or any text): "
     "flat vector colour fills with one darker cel-shading tone, soft glows and light halos around important elements, gentle gradients in the background, tiny glowing dots and four-pointed sparkle stars, "
     "rich saturated colours (deep navy and violet, coral pink, orange, pale yellow, mint, cyan), busy colourful composition, the main subject BIG in the frame, never pure black, no outlines, no text, no letters, no numbers, no watermark.")
BOY = "the boy from the character reference (dark curly hair, warm brown skin, mustard-yellow sweater, teal trousers, red sneakers, big round eyes, pink blush)"
FACE = f"EXTREME close-up of the face of {BOY}, the face fills most of the frame and is cropped by the bottom edge, placed in the lower two thirds, empty space at the top third for a title; "
# per video: hook (base, reaction) then for each line 1..9 a list of (prompt, label)
V = {
 'tcs02': dict(hook=(FACE + "it is night, his eyes are wide open with dark circles, lit by the cold blue glow of a phone; behind him a busy colourful night background: deep violet with swirling magenta and cyan shapes, a glowing moon and many sparkle stars.",
                     "The same extreme close-up as the first reference image (same boy, same framing, same background), now yawning hugely with eyes squeezed shut, a tiny tear of tiredness."),
   L=[[("Inside a dark navy head silhouette in side view, a big glowing pink brain; tiny cute round cleaning-crew characters with brooms and mops sweep glowing yellow waste particles out of it.", 'Nettoyage'),
       ("Close-up: the cute cleaning-crew bubbles push carts of glowing yellow waste along glowing cyan channels out of the pink brain, cheerful.", None)],
      [(f"{BOY} lying in bed at night wide awake under a magenta blanket, phone light on his face; outside the bedroom door the tiny cleaning crew waits, locked out, sad.", None)],
      [(f"{BOY} at a desk at night, slumped, eyes half closed, a glowing desk lamp, an open book, slow snail crawling on the desk.", 'Réflexes'),
       ("Close-up of an open book whose lines are drawn as blurry wavy squiggles going round in circles, a confused swirl above it (no letters).", 'Mémoire')],
      [("A pink brain with a small glowing red-orange emotional character inside it bouncing wildly, one half laughing, the other half angry, sparks flying.", 'Émotions')],
      [("A pink brain seen as a city at night whose lights switch off in patches, dark spots spreading.", 'Micro-sommeils'),
       (f"{BOY} sitting, his head nodding forward, eyes closing for a second, a little glowing power-off symbol above his head.", None)],
      [(f"Dark bedroom, {BOY} looking worried at the corners where soft purple shadow shapes seem to move, cute not scary.", None)],
      [(f"{BOY} talking, a speech-bubble ribbon coming out of his mouth is cut in half by a pair of scissors, confused face.", None)],
      [("A 1960s American lab with simple retro furniture, a teenage boy sitting wide awake on a chair while two scientists in white coats take notes, a calendar on the wall.", 'Record'),
       ("A big wall calendar with pages flying off one after another, a tired cartoon moon next to it.", '11 jours')],
      [(f"The tiny cleaning crew happily back at work cleaning a sparkling pink brain, while {BOY} sleeps peacefully.", None),
       (f"Cosy bedroom at night, {BOY} sleeping with a smile under a magenta blanket, a smiling moon and stars through the round window.", None)]]),
 'tcs03': dict(hook=(FACE + "he presses both hands on his belly and blushes, embarrassed, in a colourful classroom background with a green board, swirling cyan and magenta shapes and sparkles.",
                     "The same extreme close-up as the first reference image (same boy, same framing, same background), eyes popping wide, big glowing yellow sound waves coming from his belly."),
   L=[[(f"Front view of {BOY}'s torso as a dark navy silhouette, inside it a glowing pink stomach holding a tiny broom, sparkles.", 'Ménage')],
      [("Inside a dark navy torso silhouette: a glowing pink stomach and a coiled orange intestine; a bright glowing band, a wave of squeezing, travels along them.", 'Contraction'),
       ("Close-up of a pink tube-shaped intestine with a glowing ring squeezing it, pushing forward like a wave.", None)],
      [("Inside a pink tube, a giant cute broom sweeps crumbs and small bits forward, dust sparkles.", None)],
      [("Inside a mostly empty pink intestine tube: only big round air bubbles and a little puddle of liquid.", 'Air')],
      [(f"{BOY} blowing across the mouth of an empty glass bottle, glowing sound waves coming out of the bottle.", None)],
      [("A pink stomach full of colourful food pieces (bread, apple, rice), tiny sound waves fading, muffled.", None)],
      [("A pink stomach character sending a small glowing capsule messenger flying up a glowing path towards a brain.", 'Ghréline'),
       ("A pink brain character receiving the glowing message, dreaming of a plate of food (bread, apple, soup) in a thought bubble.", None)],
      [(f"A very long coiled pink small intestine stretched across the frame next to {BOY} holding a long measuring tape, amazed.", '6 mètres')],
      [(f"{BOY} in a colourful classroom, his belly glowing with a small broom icon, smiling confidently while classmates turn around.", None)]]),
 'tcs04': dict(hook=(FACE + "he is holding his breath, cheeks puffed like a balloon, pinching his nose, eyes wide; behind him a colourful underwater-like background with big cyan bubbles, swirling blue and magenta shapes and sparkles.",
                     "The same extreme close-up as the first reference image (same boy, same framing, same background), cheeks even more puffed, face turning slightly purple, eyes bulging, sweat drops."),
   L=[[(f"{BOY} inhaling deeply, chest puffed, glowing cyan air flowing into big pink lungs visible through his chest.", 'Inspire')],
      [("Inside a red glowing blood vessel, many happy round red oxygen bubble characters floating, sparkles.", 'Oxygène')],
      [("Inside a red blood vessel, grumpy grey-green bubble characters rising and multiplying among the red ones.", 'CO2')],
      [("A pink brain with a tiny cute sensor character holding a radar dish pointed at grumpy grey-green bubbles below.", 'Capteurs'),
       ("A pink brain with a big glowing red alarm siren on top, flashing red and orange light rays.", 'Alarme')],
      [("An orange dome-shaped muscle with a determined cute face knocking on a closed door with a tiny fist, inside a dark chest silhouette.", 'Diaphragme')],
      [(f"A big glowing stopwatch next to {BOY} holding his breath, cheeks puffed.", '30 s à 1 min 30')],
      [("A calm freediver floating peacefully deep under water in a dark blue ocean, a few bubbles rising, light rays from above.", '11 minutes')],
      [(f"A dark navy silhouette of {BOY}, a big glowing pink brain inside his head reaching down with glowing hands to grab his lungs.", 'Contrôle'),
       (f"{BOY} gasping a huge breath of air, mouth wide open, glowing cyan air rushing in, relieved.", None)],
      [(f"{BOY} breathing calmly and smiling, a small pink brain character winking above his head, soft sparkles.", None)]]),
 'tcs05': dict(hook=(FACE + "he holds his wrinkled pruney fingertips right in front of his surprised face; behind him a colourful bath background with big glowing soap bubbles, swirling cyan and pink shapes and sparkles.",
                     "Big close-up of the same boy's wrinkled fingertips from the first reference image, filling the frame, water droplets, glowing soap bubbles, surprised eyes behind them."),
   L=[[("A fingertip next to a sponge soaking water, with a big red cross over the sponge.", 'Faux !')],
      [("A hand in dark navy silhouette with a glowing yellow network of nerves inside it, sparkles.", 'Système nerveux')],
      [("Under the skin of a fingertip: glowing yellow nerves sending lightning signals to small red blood vessels that squeeze and get thinner.", 'Rétrécissez !')],
      [("Cross-section of a fingertip losing volume, the skin on top folding into wrinkles.", None),
       ("A balloon deflating and wrinkling next to a wrinkled fingertip, same wrinkles.", None)],
      [("Two hands side by side in water: the left one wrinkled with glowing yellow nerves, the right one smooth with dim grey nerves.", 'La preuve')],
      [(f"{BOY} in a bath, only his hands and feet glow and are wrinkled, the rest of his body normal.", 'Mains et pieds')],
      [("Wrinkled fingers firmly gripping a wet slippery bar of soap, water splashing.", 'Meilleure prise'),
       ("A big rain tyre with deep treads next to a wrinkled fingertip, rain drops, same pattern.", 'Pneus pluie')],
      [(f"{BOY} out of the bath wrapped in a towel, his fingertips smoothing back with little sparkles.", None)],
      [(f"Close-up of {BOY}'s fingertips each wearing a tiny cute rain tyre, he laughs.", None)]]),
 'tcs06': dict(hook=None,
   L=[[('@k2', 'Poumons'), ('@k3', 'Diaphragme')],
      [('@k5', None), ('@k6', 'Trampoline')],
      [("Side view cross-section of a throat in a dark navy silhouette: glowing cyan air rushing up the windpipe and a small pink door (the epiglottis) slamming shut, cartoon.", 'Petite porte')],
      [("A glowing cyan air bubble bumping hard into a closed small pink door inside a throat, a big yellow starburst.", None)],
      [(f"{BOY} eating very fast, cheeks full, crumbs flying.", 'Trop vite'),
       (f"{BOY} laughing very hard next to a fizzy drink full of bubbles.", None)],
      [(f"{BOY} relaxed, the last small hiccup bubbles fading away around him, a calm clock.", None)],
      [("A friendly old man with grey hair (generic cartoon, not a real person) hiccuping, small hiccup bubbles, a long calendar with many years.", '68 ans')],
      [(f"{BOY} holding his breath, cheeks puffed.", None),
       (f"{BOY} drinking a glass of water, question marks floating around.", 'Pas garanti')],
      [(f"{BOY} jumping out from behind a door to scare his friend, playful, the friend jumps in surprise, both laughing.", None)]]),
}
os.makedirs(R + 'images/tcsn', exist_ok=True)
for k, src in [('A', 'tcsh/ref_A.jpg'), ('AH', 'tcsh/ref_AH.jpg'), ('H1', 'tcsh/ref_H1.jpg'), ('H2', 'tcsh/ref_H2.jpg'), ('DF', 'tcsh/ref_DF.jpg'), ('LU', 'tcsh/ref_LU.jpg')]:
    shutil.copy(R + 'images/' + src, R + f'images/tcsn/ref_{k}.jpg')
im = {}; plans = {}
for v, d in V.items():
    shots = []
    if d['hook']:
        im[f'ref_{v.upper()}H'] = {"prompt": d['hook'][0] + S, "refs": ['A', 'AH', 'H1']}
        im[f'{v}_h2'] = {"prompt": d['hook'][1] + S, "refs": [v.upper() + 'H', 'A', 'H1']}
        hook = [f'tcsn/ref_{v.upper()}H.jpg', f'tcsn/{v}_h2.jpg']
    else:
        hook = ['tcsh/ref_HF.jpg', 'tcsh/h_face_hic.jpg']
    for li, L in enumerate(d['L'], 1):
        row = []
        for si, (p, lab) in enumerate(L):
            if p.startswith('@'): row.append([f'tcsh/{p[1:]}.jpg', lab]); continue
            n = f'{v}_{li:02d}{"ab"[si]}'
            refs = ['A', 'H2'] if 'the boy from' in p else (['DF', 'H2'] if 'dome' in p else ['H2'])
            if 'the boy from' in p: p = p + ' Take ONLY the face, hair, skin and clothes of the boy from the first reference image; his pose, framing and setting are new, exactly as described.'
            im[n] = {"prompt": p + S, "refs": refs}; row.append([f'tcsn/{n}.jpg', lab])
        shots.append(row)
    plans[v] = {'hook': hook, 'lines': shots}
json.dump({"engine": "agnes", "size": [768, 1344], "style": "", "img_ver": "n1", "pause": 20, "chars": {}, "images": im}, open(R + 'prompts/tcsn.json', 'w'), indent=1, ensure_ascii=False)
json.dump(plans, open('/home/claude/tcs/plans7.json', 'w'), indent=1, ensure_ascii=False)
print(len(im), 'images')
