"""Vidéo test « style Zelva » (kit de @nicoovance) avec NOS outils : Agnes (images), Kaggle Wan 2.2 14B (clips), montage zelva_cut.py.
usage : python3 scripts/zelva_plan.py           -> prompts/tcszv.json (images Agnes) + plans/zelva_zv1.json
        python3 scripts/zelva_plan.py motion    -> ajoute les clips dans prompts/hfk3.json (Kaggle)"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
LOOK = ("Hand-drawn 2D animated film still in a modern European comic style: fine dark-brown ink linework, clean cel shading with crisp flat shadow shapes, "
        "fine pen hatching on faces and clothes. Characters are detailed adult caricatures with realistic body proportions (never chibi, never babies): slightly big heads, "
        "strong individual noses, small eyes, rosy pink skin, ruddy cheeks and nose. Environments are clean painted architecture with real perspective and depth, "
        "limited palette of periwinkle and cobalt blue shadows with warm peach-orange light; strong low sunlight shafts cast sharp geometric patches of light on walls and floor. "
        "Cinematic film framing. Only one of each character in the image. Objects, food and germs never have faces or eyes. "
        "Not 3D, not Pixar, not anime, not photographic. Vertical 9:16. No text, no letters, no numbers, no watermark.")
SHEET = " Single waist-up portrait of this one person facing the camera, neutral expression, plain pale blue background, only one person, no other views."
KEY = ("A style key for a 2D animated film: a young doctor in a white lab coat at a wooden lab bench with a microscope and glass bottles at night, warm desk lamp, navy window. " + LOOK)
CHARS = {
 'BARRY': "A young doctor in his early thirties from 1984: tall and thin, big dark wavy hair, large square glasses, long nose, friendly stubborn smile, white lab coat over a brown knitted vest, beige shirt and a thin dark tie, brown trousers.",
 'OLDB': "The same man twenty years older: grey wavy hair, large glasses, a few wrinkles, proud kind smile, dark formal suit with a white bow tie.",
 'DOC': "An older skeptical doctor: bald round head with grey side hair, bushy grey eyebrows, big red nose, small round glasses, grey suit with a white lab coat open over it.",
 'WIFE': "A woman in her early thirties from 1984: curly brown shoulder-length hair, warm face, pink cardigan over a cream blouse, blue jeans.",
}
LAB = "A 1984 hospital research lab at night: wooden benches, a brass microscope, glass bottles and petri dishes, a green-shaded desk lamp, tall window with a navy night sky."
# 13/12 : plus de clé de style en référence : Agnes recopiait sa composition (le médecin au labo) sur tous les plans
# (n°, phrase(s) dite(s), image Agnes, références, action Wan avec la caméra)
SHOTS = [
 ("Il avale un verre rempli de bactéries. Exprès.", "Extreme close-up of {BARRY} drinking a glass of cloudy green liquid in one go, tiny green spiral bacteria swimming in the glass, eyes squeezed shut, warm lamp light from the side, navy lab behind.", ['BARRY', '@loc_lab'],
  "He tilts the glass and gulps the cloudy green liquid, his eyes squeeze shut. Fast push-in toward his face."),
 ("Tous les médecins du monde lui disent qu'il a tort.", "{DOC} alone in front, pointing at the camera and shaking his head; behind him a crowd of very different doctors (men and women, young and old, thin and fat, varied hair colours, all in suits, none of them bald or looking like him) sitting in a wooden lecture hall, golden light shafts from high windows.", ['DOC'],
  "The doctors shake their heads and wag their fingers. The camera tracks quickly from left to right along the crowd."),
 ("C'est un jeune médecin, en Australie. Nous sommes en 1984.", "A low 1980s hospital building in Australia at sunset with eucalyptus trees and a red-orange sky, {BARRY} small in front walking with a briefcase.", ['BARRY'],
  "He walks toward the hospital door with his briefcase. The camera cranes up from the trees to the sky."),
 ("À l'époque, tout le monde est sûr d'une chose : l'ulcère de l'estomac, c'est le stress.", "A stressed office worker in a short-sleeved shirt and tie at a desk covered in tall piles of paper, both hands on his belly, a glowing red spot on his stomach, ringing phone, warm lamp, navy shadows.", [],
  "He clutches his belly and the red spot pulses, the paper piles wobble. Slow push-in."),
 ("Trop de travail. Trop de soucis. Trop d'acide.", "Cutaway of the same office worker's belly: a cartoon stomach full of bubbling bright yellow-green acid, steam rising, dark navy background.", [],
  "The acid bubbles up and splashes inside the stomach. The camera tilts down along the stomach."),
 ("Lui, avec un collègue, a trouvé autre chose : une petite bactérie en forme de spirale, cachée dans l'estomac des malades.", "{BARRY} and a second younger doctor in a lab coat bent over a brass microscope at night, the green desk lamp lighting their faces.", ['BARRY', '@loc_lab'],
  "He looks into the microscope, then looks up excited at his colleague. The camera tracks slowly from right to left."),
 (None, "Macro view through a microscope: green spiral-shaped bacteria wiggling on soft pink stomach lining, round circular vignette, light from below.", [],
  "The spiral bacteria wiggle and swim across the pink lining. Slow push-in."),
 ("« Une bactérie ? Dans de l'acide ? Impossible. »", "Close-up of {DOC} laughing with his head thrown back, belly shaking, in the wooden lecture hall with golden light.", ['DOC'],
  "He laughs with his head thrown back and his belly shakes. Quick push-in toward his face."),
 ("Il présente son idée. On se moque de lui.", "{BARRY} at a wooden lectern pointing at a projected slide of a spiral bacterium, rows of old doctors laughing in the dark lecture hall, projector beam.", ['BARRY', 'DOC'],
  "The doctors laugh and point while he keeps pointing at the slide. The camera tracks from right to left over the audience."),
 ("Il écrit aux revues. Refusé.", "Close-up of a desk: an envelope and a typed letter, a big red rubber stamp coming down on the letter, warm lamp light.", [],
  "The red stamp slams down on the letter and lifts again. Quick push-in."),
 ("Il essaie sur des cochons. Rien.", "{BARRY} in a sunny farm pig pen holding a baby bottle of green liquid toward three pink pigs, golden afternoon light, wooden fence.", ['BARRY'],
  "The pigs drink from the bottle and wag their tails. The camera tracks from left to right along the fence."),
 ("Les cochons, eux, vont très bien.", "Three healthy happy pink pigs in the pen, one pig in front stares straight into the camera with a deadpan face, golden light.", [],
  "Two pigs wiggle happily while the front pig blinks slowly at the camera. Very slow push-in."),
 ("Alors il choisit le seul cobaye qui ne peut pas dire non : lui-même.", "{BARRY} in the lab at night looking at himself in a small mirror on the wall and pointing at his own chest with a determined face.", ['BARRY', '@loc_lab'],
  "He points at himself in the mirror and nods once. The camera tracks to the right around him."),
 ("Il verse les bactéries dans un bouillon trouble, et il boit tout.", "{BARRY} at the lab bench pouring a small test tube of green bacteria into a glass of cloudy broth, green lamp light, navy window.", ['BARRY', '@loc_lab'],
  "He pours the green tube into the glass and the broth swirls. The camera cranes down to the glass."),
 ("Sa femme n'est pas au courant.", "{WIFE} at a cosy 1980s kitchen table at night reading a newspaper with a cup of tea, calm and unaware, warm lamp light.", ['WIFE'],
  "She turns a page and sips her tea calmly. Slow lateral track from left to right."),
 ("Quelques jours plus tard, il a mal. Il vomit chaque matin.", "{BARRY} at dawn in a small bathroom holding his belly with a pale greenish face and puffed cheeks, wobbly lines around him, blue morning light.", ['BARRY'],
  "He clutches his belly and his cheeks puff, he sways. Quick push-in toward his face."),
 ("Son haleine fait fuir tout le monde.", "{BARRY} in a hospital corridor saying hello, green stink lines coming from his mouth, two nurses leaning away and pinching their noses.", ['BARRY'],
  "The nurses lean back and pinch their noses as he waves. The camera tracks from right to left."),
 ("On regarde dans son estomac. La bactérie est partout.", "Inside view of a stomach: inflamed red-pink lining with many green spiral bacteria everywhere, a small endoscope camera light shining in from above.", [],
  "The light moves across the lining and the bacteria wiggle everywhere. The camera pushes forward through the stomach."),
 ("Il avait raison.", "{BARRY} in the lab holding up a photo print with a big triumphant smile, green lamp light, navy window.", ['BARRY', '@loc_lab'],
  "He raises the photo and smiles wide. Fast push-in toward his face."),
 ("Il prend des antibiotiques, et il guérit.", "Close-up of {BARRY} swallowing a white pill with a glass of water, the green bacteria in a small cutaway of his belly fleeing, morning light.", ['BARRY'],
  "He swallows the pill and the bacteria flee out of the frame. Slow tilt down to his belly."),
 ("Aujourd'hui, la plupart des ulcères se soignent en une ou deux semaines d'antibiotiques.", "A bright modern pharmacy counter with a box of pills and a smiling patient taking the box, soft daylight, painted shelves behind.", [],
  "The patient takes the box and smiles. The camera tracks from left to right along the shelves."),
 ("21 ans après ce verre, il reçoit le prix Nobel de médecine.", "{OLDB} on a stage in a grand golden concert hall receiving a gold medal and a diploma, applauding audience in the dark, warm spotlights.", ['OLDB'],
  "He holds up the gold medal while the audience applauds. The camera cranes up toward the golden ceiling."),
 ("Son nom : Barry Marshall.", "{OLDB} smiling and raising an empty drinking glass like a toast, golden light behind him.", ['OLDB'],
  "He raises the empty glass with a proud smile. Slow push-in."),
]
def sub(t): return t.replace('{BARRY}', 'the young doctor from the character reference').replace('{OLDB}', 'the older man from the character reference').replace('{DOC}', 'the bald old doctor from the character reference').replace('{WIFE}', 'the woman from the character reference')
mode = sys.argv[1] if len(sys.argv) > 1 else 'plan'
PICK = {1, 3, 6, 10, 13}
if mode in ('plan', 'sample'):
    im = {'loc_lab': {'prompt': LAB + ' Empty, no people. ' + LOOK, 'refs': []}}
    for i, (say, img, refs, act) in enumerate(SHOTS, 1):
        take = ' Each person looks exactly like their reference portrait (face, hair, clothes, adult proportions); use only their look, not the pose or background, and draw each person once.' if any(not r.startswith('@') for r in refs) else ''
        if mode == 'sample' and i not in PICK: continue
        look = LOOK if '{' in img or any(not r.startswith('@') for r in refs) else LOOK.split(' Characters are')[0] + ' Environments' + LOOK.split(' Environments', 1)[1] + ' No people in this shot.'
        im[f'zv_{i:02d}'] = {'prompt': sub(img) + take + ' ' + look, 'refs': refs}
    J = {"engine": "agnes", "size": [768, 1344], "style": "", "img_ver": "n1", "pause": 20,
         "chars": {k: v + SHEET + ' ' + LOOK for k, v in CHARS.items()}, "images": im}
    json.dump(J, open('prompts/tcszw.json' if mode == 'sample' else 'prompts/tcszv.json', 'w'), indent=1, ensure_ascii=False)
    if mode == 'plan': json.dump([{'n': f'zv_{i:02d}', 'say': s} for i, (s, *_ ) in enumerate(SHOTS, 1)], open('plans/zelva_zv1.json', 'w'), indent=1, ensure_ascii=False)
    print(len(im), 'images +', len(CHARS), 'fiches + clé de style')
else:
    H = json.load(open('prompts/hfk3.json'))
    for i, (say, img, refs, act) in enumerate(SHOTS, 1):
        n = f'zv_{i:02d}'
        if not os.path.exists(f'images/tcszv/{n}.jpg'): continue
        nb = len([r for r in refs if not r.startswith('@')])
        who = ("Exactly %d character%s, the same as in the image; nobody enters or leaves the frame. Mouths stay closed." % (nb, 's' if nb > 1 else '')) if nb else "Only what is already drawn moves; nothing turns into a person."
        H['videos'][n] = {'image': f'images/tcszv/{n}.jpg', 'prompt': act + " Lively motion at normal speed, not slow motion; the camera never stops moving. " + who +
                          " Keep exactly the 2D hand-inked cartoon look of the image: black ink outlines, flat colours, painted background, same colours and lighting in every frame."}
    json.dump(H, open('prompts/hfk3.json', 'w'), indent=1, ensure_ascii=False)
    print('clips Kaggle :', len([k for k in H['videos'] if k.startswith('zv_')]))
