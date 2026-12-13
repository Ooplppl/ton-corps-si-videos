"""Lot de la nuit, générique (même méthode que plan8.py / tcs07-09).
Entrée : textes/nuit/<date>.json = liste de 5 vidéos :
  {"sujet": "...", "titre": "Et si ... ?", "description": "...",
   "voice": [10 phrases], "hook": [gros plan, réaction],
   "L": [[ [image, étiquette|null, action], ... ] par phrase 2..10]}
   Dans les textes d'image, écrire {BOY}, {FOX}, {CROWD}, {FACE} : ils sont remplacés par les blocs de plan8.
usage :
  python3 scripts/plan_nuit.py <date>          -> numéros tcsNN, voice_jobs, prompts/tcsp.json, plans/plans_<date>.json, plans/motion_<date>.json
  python3 scripts/plan_nuit.py <date> motion   -> copie les images-clés vers images/hfk2 et ajoute les animations à prompts/hfk3.json
  python3 scripts/plan_nuit.py <date> redo nom "action plus simple"  -> supprime le clip raté et relance avec une action plus simple"""
import json, os, sys, glob, re, shutil
R = '/home/claude/ton-corps-si-videos/'
S = (" Vertical 9:16 science-explainer illustration in a clean flat vector motion-design style: big simple geometric shapes, clean solid colour areas with only soft smooth gradients, no textures, no grain, no painterly shading, no outlines, "
     "ONE big subject with lots of empty space around it, the top fifth of the image kept empty (plain background only). Background (about 2 times out of 3): a deep dark navy-violet or near-black blue night with a soft round glow of light behind the subject; "
     "otherwise a soft sky blue or soft lavender with a gentle smooth gradient. Never neon cyan, never grey, never a realistic place (no park, no street, no detailed room): at most 2 or 3 simple shapes suggest the place. "
     "The subject is bright and luminous (hot pink, magenta, warm yellow-orange, light cyan) and glows softly against the dark background; the important organ or object has a soft light halo. "
     "When the inside of the body matters, show a cutaway: the character's body is a soft translucent silhouette and the glowing organ is visible inside it. "
     "No sparkles, no glitter, no bokeh, at most two main characters; faces drawn exactly like the character reference sheet (same simple eyes, same simple features), objects and organs never get eyes unless they are a mascot from a reference; every limb clearly separated from the body, never pure black, no text, no letters, no numbers, no watermark.")
DREF = {   # 9/12 : décors SIMPLES de l'utilisateur (peu d'objets, gros aplats, proches des références) — images/tcsp/ref_D_S_*.jpg, choisis par mots-clés
 'S_chambre': ('bedroom', 'bed ', 'desk', 'homework'), 'S_piece_chaude': ('kitchen', 'plate', 'food', 'bowl', 'soup', 'eating', 'table', 'living room', 'sofa', 'room'),
 'S_labo_tube': ('laboratory', 'lab ', 'tank', 'capsule', 'experiment'), 'S_labo_capsule': ('machine', 'control panel', 'reactor'),
 'S_espace': ('space', 'planet', 'moon', 'rocket', 'stars'), 'S_dehors': ('street', 'park', 'garden', 'outside', 'city', 'grass', 'sunny'),
 'S_mer': ('sea', 'ocean', 'underwater', 'swimming', 'pool')}
def dref(p):
    q = ' ' + re.sub(r'[^a-z ]', ' ', p.lower()) + ' '; return next((k for k, ws in DREF.items() if any(' ' + w.strip() + ' ' in q for w in ws)), None)   # mots entiers (« sparks » ne doit pas donner « park »)
DSTYLE = (" Draw it in exactly the same illustration style as the decor reference image: clean flat vector illustration, only 3 to 5 big simple objects, big solid colour areas, "
          "no small details, no glowing lights, bright clear colours with the same palette as the reference. Use the decor reference only for the style, colours and kind of objects; the layout is new. "
          "Vertical 9:16, at most two main characters, every limb clearly separated from the body, no text, no letters, no numbers, no watermark.")
STYLE_REF = (" The LAST two reference images are style guides only, never content: the colour-stripe card gives the exact palette to use (very dark violet-navy, bright cyan, deep purple, "
             "coral pink, pale cyan, violet, pale lavender, steel blue, pale yellow, orange, in roughly that order of quantity); the flat illustration shows the clean flat vector look "
             "(pure solid shapes, no gradients, no texture, no sparkles). Draw the new scene described above with that palette and that flat look; do not copy any object from them.")
CROWD = " In the background, a few simple flat background people of medium size (never tiny), well separated, faces made only of two dot eyes, solid colours."
BOY = "the boy from the character reference (dark curly hair, warm dark brown skin, mustard-yellow sweater, teal trousers, red sneakers, big round eyes, pink blush)"
FOX = "the small orange fox mascot from the fox reference (bright orange fur, white chest and white tail tip, big plain white round eyes, dark navy nose and paws, big pointed ears)"
# personnages principaux : B (défaut depuis le 7/12, garçon blanc), G (fille blanche), A (garçon d'origine). Champ "hero" par vidéo pour varier.
HEROES = {
 'B': ("the boy from the character reference (very simple flat minimalist design: big round head, short light-brown hair as one rounded shape, fair light skin, pink cheeks, small oval eyes, mustard-yellow sweater, blue trousers, red shoes, tube-like arms with mitten hands)", 'boy', 'his', 'B2'),
 'G': ("the girl from the character reference (very simple flat minimalist design: big round head, blond ponytail as one rounded shape, fair light skin, pink cheeks, small oval eyes, coral-pink sweater, teal trousers, white shoes, tube-like arms with mitten hands)", 'girl', 'her', 'G2'),
 # personnages de l'utilisateur (planche Gemini du 7/12) : C1 scientifique, C2 exploratrice, C3b garçon au bonnet, C4b sportif, C5 petit enfant
 'C1': ("the woman from the character reference (flat vector style, short dark purple bob hair, round glasses, warm orange skin, long teal lab coat, magenta top, dark purple trousers, dark purple flat shoes)", 'woman', 'her', 'C1'),
 'C2': ("the girl from the character reference (flat vector style, long orange-red hair, green jacket, yellow shirt, violet trousers, brown boots, small backpack)", 'girl', 'her', 'C2'),
 'C3': ("the boy from the character reference (flat vector style, coral-orange beanie, brown hair, pink skin and cheeks, mustard-yellow hoodie, teal trousers with rolled cuffs, purple shoes)", 'boy', 'his', 'C3b'),
 'C4': ("the strong man from the character reference (flat vector style, spiky red hair, pink skin, strong arms, teal t-shirt, long black sports trousers, purple sneakers)", 'man', 'his', 'C4b'),
 'C5': ("the toddler from the character reference (flat vector style, blond hair, pink striped t-shirt, teal overalls, pink shoes)", 'toddler', 'his', 'C5'),
 'A': ("the boy from the character reference (dark curly hair, warm dark brown skin, mustard-yellow sweater, teal trousers, red sneakers, big round eyes, pink blush)", 'boy', 'his', 'A'),
}
REFGEN = {  # fiches de référence générées une fois à partir de ref_A (même dessin, autre personnage)
 'ref_B': "Full-body character reference of a cartoon boy standing and waving, plain light background: the SAME drawing style, proportions, clothes and pose as the reference image, but with fair light skin and short straight light-brown hair.",
 'ref_G': "Full-body character reference of a cartoon girl standing and waving, plain light background: the SAME drawing style and proportions as the reference image, but a girl with fair light skin, blond hair in a ponytail, a long-sleeved coral-pink sweater, teal trousers and white sneakers.",
}
def set_hero(k):
    global BOY, TAKE_B, FACE, HK, NAME
    BOY, NAME, pos, HK = HEROES[k]
    TAKE_B = f" Take ONLY the face, hair, skin colour and clothes of the {NAME} from the character reference image; {pos} pose, framing and setting are new, exactly as described."
    FACE = f"EXTREME close-up of the face of {BOY}, the face fills most of the frame and is cropped by the bottom edge, placed in the lower two thirds, empty space at the top third for a title; "
TAKE_B = " Take ONLY the face, hair, skin colour and clothes of the boy from the boy reference image; his pose, framing and setting are new, exactly as described."
TAKE_F = " Take ONLY the look and colours of the fox from the fox reference sheet (one single fox, not the sheet); its pose and setting are new, exactly as described."
FACE = f"EXTREME close-up of the face of {BOY}, the face fills most of the frame and is cropped by the bottom edge, placed in the lower two thirds, empty space at the top third for a title; "
MOVE = (" Animate this exact image as a smooth flat 2D motion-design animation: ONE clear main action as described. Smooth, readable, springy motion with a little overshoot. Camera nearly still. "
        "Keep EXACTLY the flat vector art style, colours, faces, skin colour and shapes of the input image in every frame; every character keeps the same number of arms and legs, attached to the body. "
        "Background figures keep their exact shape and colours. No new objects, no text, no letters, no hands or people entering the frame, no morphing, no colour change. Nobody talks: every mouth stays closed or keeps the same expression, no lip movement, no speaking. The eyes keep exactly their original cartoon design, shape, size and position in every frame (simple round dots or plain ovals as drawn): never realistic eyes, no iris detail, no eyelashes, no white eyeballs added; both eyes look the same way, blinking at most once.")
HMOVE = (" Animate this exact image as a lively opening shot. No person, no face and no character appears unless already in the image; objects never turn into people: LOTS of lively motion at once - the main action is big, fast and expressive, "
         "the hair bounces, the eyes and eyebrows move, the background shapes swirl and drift, the glowing dots and sparkle stars float and twinkle, a gentle push-in of the camera. "
         "Keep EXACTLY the flat vector art style, colours, face, skin colour and shapes of the input image in every frame; same number of arms and fingers, attached to the body. No new objects, no text, no letters, no words, no hands entering the frame, no morphing, no colour change. Nobody talks: every mouth stays closed or keeps the same expression, no lip movement, no speaking. The eyes keep exactly their original cartoon design, shape, size and position in every frame (simple round dots or plain ovals as drawn): never realistic eyes, no iris detail, no eyelashes, no white eyeballs added; both eyes look the same way, blinking at most once.")
ISO = (" Only this one object, alone, centered, big, filling about 70 % of the frame, isolated on a plain flat solid medium grey background, no shadow on the ground, no other object, no text, "
       "clean flat vector motion-design illustration with soft smooth gradients and a soft glow, bright luminous colours.")
SAMEP = "Keep EXACTLY the same composition, camera framing, background, colours, character, pose and position as the FIRST reference image (the previous shot): it is the same scene a moment later, and ONLY this changes: "
MOVEO = (" Animate this exact image as a smooth flat 2D motion-design animation: ONE simple motion as described, only the objects already drawn move. Camera still. "
         "This image has NO people: no person, no face, no body, no crowd and no character ever appears, nothing turns into a person, nothing new appears. "
         "The background stays exactly the same plain flat colour in every frame. Keep EXACTLY the flat vector art style, colours and shapes of the input image; no text, no letters, no morphing, no colour change.")
PERSO_W = re.compile(r"\b(man|woman|boy|girl|kid|child|person|people|character|face|eyes?|he|she|his|her|mascot|crowd|friends?)\b", re.I)
def wan_prompt(act, nb, hum):   # 11/12 : guides Wan 2.2 I2V (Alibaba, VEED…) : seulement mouvement + caméra, court, UNE action, limites dites en positif (CFG 1 = pas de négatif)
    who = ("Only objects, no characters: exactly the shapes already drawn, nothing turns into a person." if nb == 0 else
           f"Exactly {nb} character{'s' if nb > 1 else ''}, the same as in the image; nobody enters or leaves the frame. Mouths stay closed, eyes keep their simple cartoon shape.")
    cam = "Static camera." if hum else "Camera almost still, very slow push-in."
    return (act.rstrip('. ') + ", quick lively motion at normal speed (not slow motion) with a little overshoot. " + cam + " " + who +
            " Flat 2D motion-design animation, same colours and same background in every frame.")
HDEF = ["He reacts strongly and expressively, his head moves, his eyes widen then squint.", "He reacts strongly with a big expressive face change, his head bounces."]
MOVEP = (" Animate this exact image as a smooth flat 2D motion-design animation. The character stays in place: no walking, no sliding, feet stay planted on the ground. "
         "Big, clear, readable movement of the arms, head and face only, with a little overshoot. Camera still. Keep EXACTLY the flat vector art style, crisp clean colour areas with sharp edges, "
         "the same face shape, eyes and skin colour in every frame; same number of arms, hands and fingers. No new objects, no text, no letters, no hands or people entering the frame, no colour bleeding, no morphing. Nobody talks: every mouth stays closed or keeps the same expression, no lip movement, no speaking. The eyes keep exactly their original cartoon design, shape, size and position in every frame (simple round dots or plain ovals as drawn): never realistic eyes, no iris detail, no eyelashes, no white eyeballs added; both eyes look the same way, blinking at most once.")
HQ = {'w': 704, 'h': 1280, 'steps': 20, 'cfg': 5.0}   # plans avec personnage : 720p natif, 20 étapes, CFG 5 (test du 8/12 : vrais gestes, pas de bavure, pas d'intrus)
D = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'plan'
os.chdir(R)
MASC = {   # mascottes de l'utilisateur (Gemini, 7/12) : écrire {BRAIN}, {HEART}... dans les textes d'image
 'BRAIN': ("the cute pink brain mascot from the brain reference (soft rounded pink folds, two dark round eyes, small smile, thin purple arms, small yellow bandage)", 'M_BRAIN'),
 'HEART': ("the cute anatomical heart mascot from the heart reference (red heart with blue and red vessels on top, two dark round eyes, small smile, small yellow bandage)", 'M_HEART'),
 'WBC': ("the cute white blood cell mascot from the white blood cell reference (soft wavy white-lilac blob, brave smile, small arms, small yellow bandage)", 'M_WBC'),
 'GERM': ("the cute green bacterium mascot from the germ reference (green bean-shaped body, wavy green flagella, dark green arms, small yellow bandage)", 'M_GERM'),
 'RBC': ("the cute red blood cell mascot from the red blood cell reference (red disc with a darker dip in the middle, smile, small arms, small yellow bandage)", 'M_RBC'),
 'NEURON': ("the cute blue neuron mascot from the neuron reference (round blue body with branching arms, glowing tips, a long tail with yellow segments, small yellow bandage)", 'M_NEURON'),
 'STOMACH': ("the cute pink stomach mascot from the stomach reference (pink stomach with a tube on top and one at the bottom, smile, small arms, small yellow bandage)", 'M_STOMACH'),
}
def masc_refs(p): return [k for d, k in MASC.values() if d in p]
def masc_take(p): return ''.join(f" Take ONLY the look of {d.split(' from ')[0]} from its reference image (one single mascot); its pose and setting are new." for d, k in MASC.values() if d in p)
def sub(t):
    for k, (d, _) in MASC.items(): t = t.replace('{' + k + '}', d)
    return t.replace('{BOY}', BOY).replace('{FOX}', FOX).replace('{CROWD}', CROWD).replace('{FACE}', FACE)
if MODE == 'plan':
    spec = json.load(open(f'textes/nuit/{D}.json'))
    meta = f'plans/meta_{D}.json'
    if os.path.exists(meta): ids = json.load(open(meta))['ids']
    else:
        last = max(int(m.group(1)) for f in glob.glob('voice_jobs/tcs*.json') for m in [re.match(r'.*tcs(\d+)\.json$', f)] if m)
        ids = [f'tcs{last + 1 + k:02d}' for k in range(len(spec))]
    im, plans, motion = {}, {}, {}
    for k, pr in REFGEN.items(): im[k] = {"prompt": pr + S, "refs": ['A']}
    for k in ('ref_B2', 'ref_G2', 'ref_C1', 'ref_C2', 'ref_C3', 'ref_C3b', 'ref_C4', 'ref_C4b', 'ref_C5', 'ref_C1s', 'ref_C3s', 'ref_C4s', 'ref_C5s', 'ref_PAL', 'ref_DECOR1', 'ref_DECOR2') + tuple('ref_D_' + k for k in DREF) + tuple('ref_' + k for _, k in MASC.values()):   # fiches simplifiées (déjà générées), gardées dans le lot
        if os.path.exists(f'images/tcsp/{k}.jpg'): im[k] = {"prompt": "kept", "refs": []}
    for v, d in zip(ids, spec):
        set_hero(d.get('hero', 'C3'))
        json.dump({"voice": "fr-FR-RemyMultilingualNeural", "rate": "-2%", "engine": "gemini", "gvoice": "Puck", "lines": d['voice']}, open(f'voice_jobs/{v}.json', 'w'), indent=1, ensure_ascii=False)
        h0, h1 = sub(d['hook'][0]), sub(d['hook'][1])
        im[f'ref_{v.upper()}H'] = {"prompt": h0 + (TAKE_B if BOY in h0 else '') + masc_take(h0) + S, "refs": ([HK] if BOY in h0 else []) + masc_refs(h0)}
        im[f'{v}_h2'] = {"prompt": h1 + masc_take(h1) + S, "refs": [v.upper() + 'H'] + ([HK] if BOY in h1 else []) + masc_refs(h1)}
        for k, (src, txt) in enumerate(((f'ref_{v.upper()}H', h0), (f'{v}_h2', h1))):   # hook clips: lots of motion (Kurzgesagt-like)
            act = (d.get('hook_motion') or HDEF)[k]
            motion[f'{v}_h' + 'AB'[k]] = {"image": f'images/hfk2/{v}_h' + 'AB'[k] + '.jpg', "src": src, "hook": True, "perso": True, **HQ,
                                          "prompt": wan_prompt(act + ', big lively motion', 1 if (BOY in txt or FACE in txt) else 0, False)}   # 12/12 : l'ancien HMOVE (« les yeux bougent… ») faisait pousser des visages sur les objets
        shots = []; prev_n = None
        for li, L in enumerate(d['L'], 1):
            row = []
            for si, (p, lab, act) in enumerate(L):
                n = f'{v}_{li:02d}{"ab"[si]}'
                if isinstance(p, dict):   # 13/12 méthode « calques » (vidéo Nik Popov) : fond vide + objets dessinés à part, animés en code par gen7 (pas de Wan)
                    im[n + '_bg'] = {"prompt": sub(p['bg']) + " Empty background plate only, no main subject, nothing in the middle." + S.replace('ONE big subject with lots of empty space around it', 'no subject at all'), "refs": []}
                    its = []
                    for k, it in enumerate(p['items']):
                        im[f"{n}_i{k}"] = {"prompt": sub(it["d"]) + masc_take(sub(it["d"])) + ISO, "refs": masc_refs(sub(it['d']))}
                        its.append({**{a: b for a, b in it.items() if a != 'd'}, 'img': f'tcsp/{n}_i{k}.jpg'})
                    row.append([f'tcsp/{n}_bg.jpg', lab, {'items': its}]); prev_n = None; continue
                raw = p; p = sub(p)
                same = raw.upper().startswith('SAME'); p = re.sub(r'^SAME[:,]?\s*', '', p, flags=re.I) if same else p
                refs = ([HK] if BOY in p else []) + (['FX'] if FOX in p else []) + masc_refs(p)
                dk = None if 'plain ' in raw.lower() else dref(raw)   # lieu cherché dans le texte de la scène seulement (pas dans la fiche du personnage : « lab coat ») ; fond uni = pas de décor
                if dk: sty, tail = ['D_' + dk], DSTYLE   # un lieu reconnu -> le décor de référence de l'utilisateur
                else: sty, tail = [], S   # 10/12 : plus de carte de palette en référence (Agnes dessinait une femme en robe à la place des schémas) ; la palette reste décrite dans S
                if same and prev_n: p = SAMEP + p; sty, tail = [], S   # même scène : le plan précédent sert de référence (décor compris)
                im[n] = {"prompt": p + (TAKE_B if BOY in p else '') + (TAKE_F if FOX in p else '') + masc_take(p) + tail, "refs": (['@' + prev_n] if same and prev_n else []) + refs + sty}
                prev_n = n
                row.append([f'tcsp/{n}.jpg', lab])
                perso = bool(refs) or 'people' in p or 'person' in p; hum = BOY in p or 'people' in p or 'person' in p
                nb = len([r for r in refs if r not in sty]) or (1 if (hum or PERSO_W.search(raw)) else 0)
                motion[n] = {"image": f'images/hfk2/{n}.jpg', "prompt": wan_prompt(act, nb, hum),
                             "perso": perso, **(HQ if hum else {})}
            shots.append(row)
        plans[v] = {'hook': [f'tcsp/ref_{v.upper()}H.jpg', f'tcsp/{v}_h2.jpg'], 'lines': shots, **{k: d[k] for k in ('hook_style', 'hook_spin', 'hook_mask_top') if d.get(k)}}
    json.dump({"engine": "agnes", "size": [768, 1344], "style": "", "img_ver": "n1", "pause": 20, "chars": {}, "images": im}, open('prompts/tcsp.json', 'w'), indent=1, ensure_ascii=False)
    json.dump(plans, open(f'plans/plans_{D}.json', 'w'), indent=1, ensure_ascii=False)
    json.dump(motion, open(f'plans/motion_{D}.json', 'w'), indent=1, ensure_ascii=False)
    new = not os.path.exists(meta)
    with open('textes/sujets_faits.md', 'a') as f:
        for v, d in (zip(ids, spec) if new else []): f.write(f"- {D} {v} : {d['sujet']}\n")
    json.dump({'ids': ids, 'titres': [d['titre'] for d in spec], 'descriptions': [d.get('description', '') for d in spec], 'sujets': [d['sujet'] for d in spec]}, open(meta, 'w'), indent=1, ensure_ascii=False)
    print(ids, len(im), 'images', len(motion), 'clips')
elif MODE == 'motion':
    motion = json.load(open(f'plans/motion_{D}.json')); hk = json.load(open('prompts/hfk3.json')); os.makedirs('images/hfk2', exist_ok=True); miss = []
    hooks = {n: m for n, m in motion.items() if m.get('hook')}
    hk['videos'] = {**{n: None for n in hooks}, **hk['videos']}   # hooks first in the queue
    for n, m in motion.items():
        src = m.get('src', n)
        if not os.path.exists(f'images/tcsp/{src}.jpg'): miss.append(n); hk['videos'].pop(n, None) if hk['videos'].get(n) is None else 0; continue
        shutil.copy(f'images/tcsp/{src}.jpg', f'images/hfk2/{n}.jpg')
        hk['videos'][n] = {'image': m['image'], 'prompt': m['prompt'], **{k: m[k] for k in ('w', 'h', 'steps', 'cfg') if k in m}}
    json.dump(hk, open('prompts/hfk3.json', 'w'), indent=1, ensure_ascii=False)
    print('clips en file :', len(motion) - len(miss), '| images manquantes :', miss)
elif MODE == 'redo':
    n, act = sys.argv[3], sys.argv[4]; hk = json.load(open('prompts/hfk3.json'))
    base = hk['videos'][n]['prompt'].split(' Animate this exact image')[0]
    desc = base.split('. ', 1)[1] if '. ' in base else base
    hk['videos'][n]['prompt'] = act + ' ' + desc + MOVE
    json.dump(hk, open('prompts/hfk3.json', 'w'), indent=1, ensure_ascii=False)
    for f in (f'videos/hfk3/{n}.mp4', f'claims/hfk3_{n}'):
        if os.path.exists(f): os.remove(f)
    rd = set(json.load(open('redo.json'))) if os.path.exists('redo.json') else set(); rd.add(n)
    json.dump(sorted(rd), open('redo.json', 'w'))   # kaggle_run ne recopie pas l'ancienne sortie de ce clip
    print('relancé', n)
