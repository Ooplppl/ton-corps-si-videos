"""v7 renderer: AI keyframes (Kurzgesagt-like) animated in code: punch-in + camera move per shot, white flash cuts,
twinkling sparkles, label pills, hook in extreme close-up with big glowing title and a reaction swap, 2-word subtitles,
voice + ducked vocal pad + SFX. Streams frames straight to ffmpeg (low disk). usage: python3 gen7.py tcs02 [sheet]"""
import sys, os, json, math, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/tcs'); sys.path.insert(0, '/home/claude/ton-corps-si-videos/scripts')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/ton-corps-si-videos/'; W, H, FPS = 1080, 1920, 30
import glob as _g
os.makedirs('/home/claude/tcs', exist_ok=True); os.makedirs('/tmp/pp', exist_ok=True)
_PL = {}
for _f in sorted(_g.glob(R + 'plans/plans*.json')) + [x for x in ('/home/claude/tcs/plans7.json', '/home/claude/tcs/plans8.json') if os.path.exists(x)]: _PL.update(json.load(open(_f)))
V = sys.argv[1]; PL = _PL[V]
LINES = json.load(open(f'{R}voice_jobs/{V}.json'))['lines']
FONT = '/root/.fonts/baloo.ttf' if os.path.exists('/root/.fonts/baloo.ttf') else R + 'scripts/fonts/baloo.ttf'
def F(s): return ImageFont.truetype(FONT, max(1, int(s)))
def clamp01(x): return max(0.0, min(1.0, x))
def back_out(u, s=1.7): u = clamp01(u) - 1; return u * u * ((s + 1) * u + s) + 1
def pop(t, t0, n=9): return 0.0 if t < t0 else back_out((t - t0) * FPS / n)
def sine_io(u): return .5 - .5 * math.cos(math.pi * clamp01(u))
YEL, WHITE, CY = (247, 228, 119), (255, 255, 255), (166, 239, 240)
# ---------------------------------------------------------------- voice + word timings
SR = 16000; GAP = .55   # method v2: ~10 real pauses/min, reading pauses
def dec(f, sr=SR): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', '0', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(sr), '-']), np.float32).copy()
def vfile(i):   # voix Gemini : morceaux .wav contigus (sans blanc ajouté ni coupé) ; sinon l'ancien .mp3 par phrase
    w = f'{R}voices/{V}/{i:02d}.wav'; return w if os.path.exists(w) else f'{R}voices/{V}/{i:02d}.mp3'
CONT = os.path.exists(f'{R}voices/{V}/cuts.json')   # une seule prise continue découpée : on la remet bout à bout, sans pause entre les phrases
cache = f'/home/claude/tcs/words_{V}.json'
if os.path.exists(cache): WT = json.load(open(cache))
else:
    from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8'); WT = []
    for i in range(len(LINES)):
        a = dec(vfile(i)); segs, _ = m.transcribe(a, language='fr', word_timestamps=True)
        WT.append({'dur': len(a) / SR, 'w': [[x.word.strip(), x.start, x.end] for s in segs for x in s.words]})
    json.dump(WT, open(cache, 'w'))
T0 = []; t = .15
for i, wt in enumerate(WT): T0.append(t); t += wt['dur'] + (0 if CONT else GAP) + (.35 if i == 0 else 0)   # 9/12 : sans GAP la prise Gemini reste continue (plus de coupures entre les plans)
T_END = t + .6
WORDS = []   # script words with times (proportional alignment on whisper tokens)
for i, wt in enumerate(WT):
    sw = []
    for x in LINES[i].replace('…', ' ').split():
        if sw and not any(c.isalnum() for c in x): sw[-1] += '\u00a0' + x   # French ' !' / ' ?' / ' :' stick to the previous word
        else: sw.append(x)
    toks = wt['w'] or [['x', 0, wt['dur']]]
    ls = np.cumsum([0] + [len(x) + 1 for x in sw]); tl = np.cumsum([0] + [len(x[0]) + 1 for x in toks])
    for k, x in enumerate(sw):
        f = ls[k] / ls[-1] * tl[-1]; j = min(len(toks) - 1, int(np.searchsorted(tl, f, 'right') - 1))
        WORDS.append([i, x, T0[i] + toks[j][1] + (f - tl[j]) / max(1, tl[j + 1] - tl[j]) * (toks[j][2] - toks[j][1])])
# ---------------------------------------------------------------- shots
def img(p, z=1.12):
    im = Image.open(R + 'images/' + p).convert('RGB'); s = max(W / im.width, H / im.height) * z
    return np.array(im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS))
SHOTS = []   # (t0, t1, image path, label, move index)
LAYERS = {}   # 13/12 plans « calques » : index du plan -> objets découpés animés en code (méthode Nik Popov)
for li, row in enumerate(PL['lines'], 1):
    a, b = T0[li] - GAP / 2, (T0[li + 1] - GAP / 2) if li + 1 < len(T0) else T_END
    if len(row) == 1: cuts = [a, b]
    else:   # cut at the word nearest the middle of the line
        ws = [x[2] for x in WORDS if x[0] == li]; mid = (a + b) / 2; c = min(ws[1:], key=lambda x: abs(x - mid)) - .08 if len(ws) > 1 else mid; cuts = [a, c, b]
    for k, sh in enumerate(row):
        if len(sh) > 2 and sh[2]: LAYERS[len(SHOTS)] = sh[2]
        SHOTS.append((cuts[k], cuts[k + 1], sh[0], sh[1], len(SHOTS)))
T_HOOK = SHOTS[0][0]
CACHE = {}
def get(p):
    if p not in CACHE:
        if len(CACHE) > 3: CACHE.pop(next(iter(CACHE)))
        CACHE[p] = img(p)
    return CACHE[p]

CLIPS = {}
def lut_to(src, ref):
    L = np.zeros((3, 256), np.uint8)
    for c in range(3):
        hs = np.bincount(src[..., c].ravel(), minlength=256).cumsum() / src[..., c].size
        hr = np.bincount(ref[..., c].ravel(), minlength=256).cumsum() / ref[..., c].size
        L[c] = np.clip(np.searchsorted(hr, hs), 0, 255)
    idt = np.arange(256)   # 12/12 : correction limitée (±24) : un clip dont le cadrage change ne doit plus virer au vert/rouge (lune « solarisée »)
    return np.clip(idt + np.clip(L.astype(int) - idt, -24, 24), 0, 255).astype(np.uint8)
FLAT = os.environ.get('FLAT', '1') == '1'   # nettoyage « aplats » : supprime les couleurs qui bavent
_PAL = {}
def flatten(img, ref, k=None):
    """edge-preserving smoothing + soft snap to the keyframe's 24-colour palette (flat vector look, no smeared colours)"""
    k = k or id(ref)
    if k not in _PAL:
        Z = cv2.resize(ref, (270, 480)).reshape(-1, 3).astype(np.float32)
        _PAL[k] = cv2.kmeans(Z, 24, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 2, cv2.KMEANS_PP_CENTERS)[2]
    cent = _PAL[k]; sm = cv2.bilateralFilter(cv2.resize(img, (540, 960), interpolation=cv2.INTER_AREA), 9, 40, 9)
    px = sm.reshape(-1, 3).astype(np.float32); d = ((px[:, None, :] - cent[None]) ** 2).sum(-1); i = d.argmin(1)
    w = (np.clip(1 - (np.sqrt(d[np.arange(len(i)), i]) - 10) / 30, 0, 1) * .8)[:, None]
    out = (px * (1 - w) + cent[i] * w).reshape(sm.shape).astype(np.uint8)
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_LANCZOS4)
def clip(p, n=None):
    """Wan clip of this keyframe (videos/hfk2/<name>.mp4), colour-locked to the keyframe; None if missing"""
    n = n or os.path.basename(p)[:-4]; f = f'{R}videos/hfk3/{n}.mp4'   # Wan 2.2 seulement (AnimeGen abandonné)   # Kaggle GPU (12 steps, cleaner) first
    if not os.path.exists(f): f = f'{R}videos/hfk2/{n}.mp4'
    if not os.path.exists(f) or n in BAD: return None
    if n not in CLIPS:
        if len(CLIPS) > 1: CLIPS.pop(next(iter(CLIPS)))
        cap = cv2.VideoCapture(f); fr = []
        while True:
            ok, x = cap.read()
            if not ok: break
            fr.append(cv2.cvtColor(cv2.resize(x, (W, H)), cv2.COLOR_BGR2RGB))
        ref = np.array(Image.open(R + 'images/' + p).convert('RGB').resize((W, H)))
        if n in TRIM: fr = fr[:max(8, int(len(fr) * TRIM[n]))]   # coupe la fin d'un clip où un intrus entre dans l'image
        lk = [(lambda L: np.stack([L[c][x[..., c]] for c in range(3)], -1))(lut_to(x[::4, ::4], ref[::4, ::4])) for x in fr]   # colour lock frame by frame (skin never drifts)
        CLIPS[n] = [flatten(x, ref, n) for x in lk] if FLAT else lk
    return CLIPS[n]
BAD = set()
TRIM = json.load(open(R + 'clip_trim.json')) if os.path.exists(R + 'clip_trim.json') else {}
for _b in ('/home/claude/tcs/bad_clips.json', R + 'bad_clips.json'):
    if os.path.exists(_b): BAD |= set(json.load(open(_b)))
MOVES = [(1.00, 1.08, 0, 0), (1.10, 1.02, 0, 0), (1.04, 1.06, 0, -70), (1.05, 1.05, 60, 0), (1.04, 1.10, 0, 30), (1.08, 1.03, -50, 0)]
def cam(arr, z, dx, dy, rot=0.0, cy=.55, bv=None):
    M = cv2.getRotationMatrix2D((arr.shape[1] / 2, arr.shape[0] * cy), rot, z)
    M[0, 2] += (W - arr.shape[1]) / 2 + dx; M[1, 2] += (H - arr.shape[0]) / 2 + dy
    return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT if bv is None else cv2.BORDER_CONSTANT, borderValue=bv or 0)
# ---------------------------------------------------------------- overlays
def star(d, x, y, r, col=WHITE):
    d.polygon([(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22), (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)], fill=col)
def twinkles(f, t, seed, n=9, ymax=H * .7):
    d = ImageDraw.Draw(f); rng = np.random.RandomState(seed)
    for k in range(n):
        x, y, r0, ph, sp = rng.uniform(50, W - 50), rng.uniform(60, ymax), rng.uniform(12, 30), rng.uniform(0, 6.3), rng.uniform(3, 6)
        r = r0 * max(0, math.sin(t * sp + ph))
        if r > 2: star(d, x, y, r)
def dots(f, t, seed, n=26):
    d = ImageDraw.Draw(f); rng = np.random.RandomState(seed)
    for i in range(n):
        x, y, r, ph = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 5), rng.uniform(0, 6.3); k = .5 + .5 * math.sin(t * 2.2 + ph)
        yy = (y - 14 * t) % H; d.ellipse((x - r * k, yy - r * k, x + r * k, yy + r * k), fill=YEL if i % 3 == 0 else WHITE)
def burst(f, x, y, t, t0, r0=150, n=16, col=YEL):
    u = (t - t0) / .7
    if not 0 <= u < 1: return
    d = ImageDraw.Draw(f); e = 1 - (1 - u) ** 3
    for i in range(n):
        a = 2 * math.pi * i / n + .3 * (i % 2); r = r0 + 170 * e * (1 + .25 * (i % 3)); s = 9 * (1 - u) + 3
        for k in range(3):
            rr = r - k * 26; d.ellipse((x + rr * math.cos(a) - s, y + rr * math.sin(a) - s, x + rr * math.cos(a) + s, y + rr * math.sin(a) + s), fill=col)
def shock(f, x, y, t, t0, r0, col=YEL, n=12):
    u = (t - t0) / .45
    if not 0 <= u < 1: return
    d = ImageDraw.Draw(f); e = 1 - (1 - u) ** 2
    for i in range(n):
        a = 2 * math.pi * i / n + .15; r1 = r0 + 120 * e; L = 80 * (1 - u)
        d.line((x + r1 * math.cos(a), y + r1 * math.sin(a), x + (r1 + L) * math.cos(a), y + (r1 + L) * math.sin(a)), fill=col, width=12)
PILLC = [YEL, CY, (255, 170, 200), (180, 255, 170)]
def pill(f, text, x, y, t0, t, k_i=0):
    k = pop(t, t0, 9)
    if k <= 0: return
    num = None
    if len(text) > 2 and text[0].isdigit() and text[1] == ' ': num, text = text[0], text[2:]
    d = ImageDraw.Draw(f); size = 64; ft = F(size * k); tw = d.textlength(text, font=ft); pw, ph = tw + 70 * k, size * 1.55 * k
    if num:   # rond numéroté collé à gauche de la pastille
        r = ph * .62; cx = x - pw / 2 - r * .35
        d.ellipse((cx - r + 5, y - r + 7, cx + r + 5, y + r + 7), fill=(20, 8, 50)); d.ellipse((cx - r, y - r, cx + r, y + r), fill=(255, 196, 40))
        nw = d.textlength(num, font=ft); d.text((cx - nw / 2, y - ph / 2 + size * .16 * k), num, font=ft, fill=(40, 14, 60)); x += r * .5
    d.rounded_rectangle((x - pw / 2 + 6, y - ph / 2 + 8, x + pw / 2 + 6, y + ph / 2 + 8), radius=ph / 2, fill=(20, 8, 50))
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=ph / 2, fill=PILLC[k_i % 4]); d.text((x - tw / 2, y - ph / 2 + size * .16 * k), text, font=ft, fill=(40, 14, 60))
def bubble(f, text, x, y, t0, t, t1=99, size=90):
    if t < t0 or t > t1: return
    k = pop(t, t0, 8)
    d = ImageDraw.Draw(f); ft = F(size * k); tw = d.textlength(text, font=ft); pw, ph = tw + 50 * k, size * 1.6 * k
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=ph * .4, fill=WHITE)
    d.polygon([(x - 30 * k, y + ph / 2 - 3), (x - 6 * k, y + ph / 2 - 3), (x - 44 * k, y + ph / 2 + 34 * k)], fill=WHITE)
    d.text((x - tw / 2, y - ph / 2 + size * .18 * k), text, font=ft, fill=(40, 14, 60))
def title_lines():
    ws = LINES[0].replace('…', '').split(); big = ws[-2:] if len(ws[-1]) <= 2 else ws[-1:]
    rest = ws[:len(ws) - len(big)]; half = (len(rest) + 1) // 2 if len(rest) > 3 else len(rest)   # titre court : une seule ligne avant le mot-clé
    out = [' '.join(rest[:half]), ' '.join(rest[half:]), ' '.join(big)]
    return [(x.upper(), s, c) for x, s, c in zip(out, (140, 115, 240), ((255, 230, 90), (120, 240, 255), (190, 255, 80))) if x]
TL = title_lines()
def big_title(f, t, alpha):
    if alpha <= .02: return
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); y = 110
    for i, (txt, sz, col) in enumerate(TL):
        k = pop(t, .05 + .12 * i, 8); s = sz * k
        if k <= .02: y += sz; continue
        ft = F(s); tw = d.textlength(txt, font=ft)
        if tw > W * .9: ft = F(s * W * .9 / tw); tw = d.textlength(txt, font=ft)
        x = (W - tw) / 2; wob = 6 * math.sin(t * 7 + i)
        d.text((x - 14, y + wob), txt, font=ft, fill=(255, 40, 170, 200), stroke_width=int(26 * k), stroke_fill=(255, 40, 170, 140))
        d.text((x + 14, y + wob), txt, font=ft, fill=(0, 220, 255, 200), stroke_width=int(26 * k), stroke_fill=(0, 220, 255, 140))
        d.text((x, y + wob), txt, font=ft, fill=col, stroke_width=int(24 * k), stroke_fill=(25, 8, 50)); y += ft.size * .92
    G = L.filter(ImageFilter.GaussianBlur(26)); f.alpha_composite(Image.fromarray((np.array(G) * [1, 1, 1, .7]).astype(np.uint8)))
    if alpha < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    f.alpha_composite(L); twinkles(f, t, 5, 14, 700)
def subtitle(f, t):
    cur = [x for x in WORDS if x[2] <= t]
    if not cur or t > cur[-1][2] + .7 or cur[-1][0] == 0: return
    li = cur[-1][0]; line = [x for x in WORDS if x[0] == li]; k = line.index(cur[-1]); g = k // 2 * 2
    txt = ' '.join(x[1] for x in line[g:g + 2]).translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789'))
    d = ImageDraw.Draw(f); ft = F(60); tw = d.textlength(txt, font=ft)
    d.text(((W - tw) / 2, H * .74), txt, font=ft, fill=WHITE, stroke_width=6, stroke_fill=(20, 8, 40))
# ---------------------------------------------------------------- hook
HA, HB = img(PL['hook'][0], 1.0), img(PL['hook'][1], 1.0)
T_REACT = [x[2] for x in WORDS if x[0] == 0][max(0, len([x for x in WORDS if x[0] == 0]) - 2)]   # reaction on the second-to-last word
def jolt(t):
    u = t - T_REACT
    if not 0 <= u < .6: return 0.0
    return math.sin(math.pi * clamp01(u / .1)) if u < .1 else math.exp(-(u - .1) * 9) * math.cos((u - .1) * 26) * .4
def hclip(t, i):
    """hook clip (videos/hfk3/<V>_hA|hB.mp4) frame at local time t, played 1.15x, ping-pong; None if no clip"""
    cl = clip(PL['hook'][i], f'{V}_h' + 'AB'[i])
    if cl is None: return None
    n_ = len(cl); ph = (max(0, t) * 30) % (2 * n_ - 2); k = int(ph if ph < n_ - 1 else 2 * n_ - 2 - ph)
    return np.ascontiguousarray(cl[k])
def rays(f, t, x, y, n=14, a=38):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); r = 2200
    for i in range(n):
        th = 2 * math.pi * i / n + t * .9; w = math.pi / n * .55
        d.polygon([(x, y), (x + r * math.cos(th - w), y + r * math.sin(th - w)), (x + r * math.cos(th + w), y + r * math.sin(th + w))], fill=(255, 240, 180, a))
    A = np.array(L.getchannel('A'), np.float32) * np.clip(1.4 - np.arange(H)[:, None] / 520, 0, 1)   # rays only around the title (top), never over the face
    L.putalpha(Image.fromarray(A.astype(np.uint8))); f.alpha_composite(L)
def bokeh(f, t, seed=4, n=9):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); rng = np.random.RandomState(seed)
    for i in range(n):
        x0, y0, r, sp, ph = rng.uniform(0, W), rng.uniform(0, H * .45), rng.uniform(20, 55), rng.uniform(60, 160), rng.uniform(0, 6.3)
        x = (x0 + sp * t * (1 if i % 2 else -1)) % (W + 200) - 100; y = y0 + 40 * math.sin(t * 2 + ph)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 22) if i % 3 else (255, 230, 90, 30))
    f.alpha_composite(L)
KHOOK = PL.get('hook_style') == 'k'   # hook v8 (analyse d'un short Kurzgesagt) : sujet lumineux sur fond sombre, spirale, lettres qui rebondissent, chute + bouffée de fumée
def spiral(f, t, cx=W / 2, cy=H * .5):
    """rotating magenta/violet spiral arms, drawn only on the dark background (never over the glowing subject)"""
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); k = 1 - clamp01((t - T_REACT) / .25)   # collapses at the beat
    if k <= 0: return
    for arm in range(9):
        pts = [(cx + r * k * math.cos(arm * .698 + t * 2.2 + r / 260), cy + r * k * math.sin(arm * .698 + t * 2.2 + r / 260)) for r in range(40, 1500, 30)]
        d.line(pts, fill=(255, 60, 170, 150) if arm % 2 else (150, 60, 255, 130), width=46)
    L = L.filter(ImageFilter.GaussianBlur(10)); a = np.asarray(f.convert('L'), np.float32)
    m = np.clip((70 - a) / 50, 0, 1)   # only where the frame is dark
    L.putalpha(Image.fromarray((np.asarray(L.getchannel('A'), np.float32) * m).astype(np.uint8))); f.alpha_composite(L)
def bouncy_title(f, t, alpha):
    """letters pop one by one with a tilt and a fake 3D extrusion, like the reference hook"""
    if alpha <= .02: return
    L = Image.new('RGBA', (W, H)); y = 120; n = 0
    for txt, sz, col in TL:
        ft = F(sz); tw = ImageDraw.Draw(L).textlength(txt, font=ft)
        if tw > W * .9: ft = F(sz * W * .9 / tw); tw = ImageDraw.Draw(L).textlength(txt, font=ft)
        dd = ImageDraw.Draw(L); adv = lambda i, ch: dd.textlength(ch, font=ft) * (2.4 if ch == ' ' and txt[i + 1:i + 2] not in ('?', '!', ':') else 1.04)
        tot = sum(adv(i, c) for i, c in enumerate(txt))
        if tot > W * .92: ft = F(ft.size * W * .92 / tot); tot = sum(adv(i, c) for i, c in enumerate(txt))
        x = (W - tot) / 2
        for ci, ch in enumerate(txt):
            cw = ImageDraw.Draw(L).textlength(ch, font=ft); k = pop(t, .04 + .035 * n, 7); n += 1
            if ch != ' ' and k > .02:
                g = Image.new('RGBA', (int(cw * 1.6) + 40, int(ft.size * 1.6) + 40)); gd = ImageDraw.Draw(g)
                for e in range(7, 0, -1): gd.text((20, 20 + e * 3), ch, font=ft, fill=(60, 20, 120))   # extrusion
                gd.text((20, 20), ch, font=ft, fill=col, stroke_width=4, stroke_fill=(30, 10, 60))
                rot = (5 * math.sin(n * 2.1) + 3 * math.sin(t * 5 + n)) * (1 if k >= 1 else 2 - k)
                g = g.rotate(rot, resample=Image.BICUBIC, expand=False).resize((max(1, int(g.width * k)), max(1, int(g.height * k))))
                L.alpha_composite(g, (int(x + cw / 2 - g.width / 2 + 10), int(y + ft.size * .6 - g.height / 2 + 4 * math.sin(t * 6 + n))))
            x += adv(ci, ch)
        y += ft.size * .95
    G = L.filter(ImageFilter.GaussianBlur(22)); f.alpha_composite(Image.fromarray((np.array(G) * [1, 1, 1, .6]).astype(np.uint8)))
    if alpha < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    f.alpha_composite(L)
def puff(f, t, t0, x=W / 2, y=H * .8):
    u = (t - t0) / .7
    if not 0 <= u < 1: return
    d = ImageDraw.Draw(f); rng = np.random.RandomState(3)
    for i in range(22):
        a = math.pi * (i / 21); r = 120 + 420 * (1 - (1 - u) ** 3) * rng.uniform(.6, 1); s = (70 + 40 * rng.rand()) * (1 - u * .8)
        d.ellipse((x + r * math.cos(a) * (-1 if i % 2 else 1) - s, y - r * .25 * math.sin(a) - s, x + r * math.cos(a) * (-1 if i % 2 else 1) + s, y - r * .25 * math.sin(a) + s), fill=(255, 255, 255, int(255 * (1 - u))))
def hook(t):
    if KHOOK: return hook_k(t)
    """Kurzgesagt-like hook: everything moves - animated close-up (Kaggle clip if any), fast punch-in, drifting parallax bokeh,
    rotating light rays behind the slamming title, hard reaction cut with shake + burst, zoom-blur exit into the first shot"""
    react = t >= T_REACT; j = jolt(t)
    z = 1.05 + .30 * (1 - back_out(t / .3, 2.0)) + .08 * t / T_HOOK + .05 * abs(j)
    sh = (14 * math.sin(t * 90), 14 * math.cos(t * 77)) if 0 <= t - T_REACT < .18 else (0, 0)
    src = hclip(t - T_REACT if react else t, 1 if react else 0)
    if src is None: src = HB if react else HA; dx, dy = 10 * math.sin(t * 2.3), 8 * math.cos(t * 1.9)
    else: dx, dy = 0, 0
    f = Image.fromarray(cam(src, z, dx + sh[0], dy + sh[1] - 30 * j, 2.5 * j + .8 * math.sin(t * 1.7), .62)).convert('RGBA')
    rays(f, t, W / 2, 330, a=60); bokeh(f, t)
    burst(f, W / 2, 1300, t, T_REACT, 260, 18); shock(f, W / 2, 1250, t, T_REACT, 420)
    for k in range(len(TL)): shock(f, W / 2, 300, t, .05 + .12 * k + .2, 260, WHITE, 10)   # each title line lands with a ring
    if 0 <= t - T_REACT < 2 / FPS: f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 50)))
    dots(f, t * 3, 9); big_title(f, t, 1 - clamp01((t - (T_HOOK - .45)) / .3))
    u = (t - (T_HOOK - .22)) / .22
    if u > 0:   # zoom-blur exit
        a = np.asarray(f.convert('RGB')).astype(np.float32); acc = a.copy()
        for q in range(1, 5): acc += cam(a.astype(np.uint8), 1 + .06 * q * u, 0, 0).astype(np.float32)
        f = Image.fromarray((acc / 5).astype(np.uint8)).convert('RGBA'); f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(120 * u))))
    return f
def hook_k(t):
    react = t >= T_REACT; u = t - T_REACT
    src = hclip(u if react else t, 1 if react else 0)
    if src is None: src = HB if react else HA
    elif PL.get('hook_mask_top'):   # cache un faux texte généré en haut du clip (sous le titre)
        src = src.copy(); hh = int(src.shape[0] * PL['hook_mask_top']); g = np.linspace(1, 0, 60)[:, None, None]
        src[:hh] = (10, 8, 34); src[hh:hh + 60] = (src[hh:hh + 60] * (1 - g) + np.array((10, 8, 34)) * g).astype(np.uint8)
    z = 1.04 + .25 * (1 - back_out(t / .35, 2.0)) + .06 * t / T_HOOK
    spin = (35 * t + 60 * t * t) if PL.get('hook_spin') else .6 * math.sin(t * 1.5)   # hook_spin : le monde entier tourne de plus en plus vite
    if not react: f = Image.fromarray(cam(src, z + (.1 if PL.get('hook_spin') else 0), 6 * math.sin(t * 2), 0, spin, .55, (10, 8, 34) if PL.get('hook_spin') else None)).convert('RGBA')
    else:   # the new scene drops in from the top with a bounce, over the old one
        f = Image.fromarray(cam(HA if hclip(t, 0) is None else hclip(t, 0), z, 0, 0)).convert('RGBA')
        dy = int(-H * (1 - back_out(u / .32, 1.3))); top = Image.fromarray(cam(src, z, 0, 0, 0, .55)).convert('RGBA')
        f.paste(top, (0, dy))   # plain shift, no mirrored border
    spiral(f, t); bokeh(f, t)
    puff(f, t, T_REACT + .28); burst(f, W / 2, H * .5, t, T_REACT + .3, 300, 18, CY)
    if 0 <= u - .3 < 3 / FPS: f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 90)))
    dots(f, t * 3, 9); bouncy_title(f, t, 1 - clamp01((t - (T_HOOK - .45)) / .3))
    v = (t - (T_HOOK - .22)) / .22
    if v > 0:
        a = np.asarray(f.convert('RGB')).astype(np.float32); acc = a.copy()
        for q in range(1, 5): acc += cam(a.astype(np.uint8), 1 + .06 * q * v, 0, 0).astype(np.float32)
        f = Image.fromarray((acc / 5).astype(np.uint8)).convert('RGBA'); f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(120 * v))))
    return f

SPR = {}
def sprite(p, w):
    """objet dessiné seul par Agnes, détouré (rembg, gardé en cache), redimensionné à la largeur w"""
    key = (p, int(w))
    if key in SPR: return SPR[key]
    cp = R + 'images/cut/' + os.path.basename(p)[:-4] + '.png'
    if not os.path.exists(cp):
        from rembg import remove, new_session
        global _RS
        try: _RS
        except NameError: _RS = new_session('u2net')
        os.makedirs(os.path.dirname(cp), exist_ok=True); remove(Image.open(R + 'images/' + p).convert('RGB'), session=_RS).save(cp)
    im = Image.open(cp).convert('RGBA'); bb = im.getbbox() or (0, 0, im.width, im.height); im = im.crop(bb)
    h = max(2, int(im.height * w / max(1, im.width)))
    if h > H * .5: w = w * H * .5 / h; h = int(H * .5)   # objet très haut (jauge) : on limite sa hauteur
    im = im.resize((max(2, int(w)), h), Image.LANCZOS)
    a = np.asarray(im.split()[-1]).astype(np.float32); halo = cv2.GaussianBlur(a, (0, 0), max(4, w * .06))   # lueur douce derrière l'objet (style néon)
    pad = int(w * .15); g = np.zeros((h + 2 * pad, int(w) + 2 * pad, 4), np.uint8); g[..., :3] = 255
    g[..., 3] = np.clip(cv2.copyMakeBorder(halo, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0) * .45, 0, 255).astype(np.uint8)
    out = Image.fromarray(g, 'RGBA'); out.alpha_composite(im, (pad, pad)); SPR[key] = out
    if len(SPR) > 40: SPR.pop(next(iter(SPR)))
    return out
def put(f, spr, x, y, sc=1.0, rot=0.0, alpha=1.0):
    if sc <= .02 or alpha <= .01: return
    s_ = spr if abs(sc - 1) < .01 and not rot else spr.resize((max(2, int(spr.width * sc)), max(2, int(spr.height * sc))), Image.BILINEAR)
    if rot: s_ = s_.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 1: s_ = s_.copy(); s_.putalpha(s_.split()[-1].point(lambda v: int(v * alpha)))
    f.alpha_composite(s_, (int(x - s_.width / 2), int(y - s_.height / 2)))
def layered(mi, t, t0, t1):
    sp = LAYERS[mi]; u = t - t0; d = max(.5, t1 - t0); e = clamp01(u / d)
    f = Image.fromarray(cam(get(SHOTS[mi][2]), 1.0 + .07 * sine_io(e), 0, 0)).convert('RGBA')   # le fond avance doucement, les objets restent : effet de profondeur
    for k, it in enumerate(sp['items']):
        a_ = it.get('a', 'pop'); sp_ = sprite(it['img'], it.get('s', .4) * W); x, y = it.get('x', .5) * W, it.get('y', .55) * H; ti = .2 + .45 * k   # un objet nouveau toutes les ~0,5 s
        k_ = back_out((u - ti) * FPS / 10) if u > ti else 0.0; n = it.get('n', 6); rng = np.random.default_rng(mi * 7 + k)
        if a_ in ('rain', 'out', 'in'):
            ph = rng.random(n); ang = rng.random(n) * 6.283; xs = rng.uniform(.15, .85, n)
            for j in range(n):
                q = ((u - ti) * .6 + ph[j]) % 1.0 if u > ti else -1
                if q < 0: continue
                if a_ == 'rain': put(f, sp_, xs[j] * W, -60 + q * (H * .75), 1.0, 0, min(1, (1 - q) * 3))
                else:
                    r = (q if a_ == 'out' else 1 - q) * W * .45; put(f, sp_, x + math.cos(ang[j]) * r, y + math.sin(ang[j]) * r, 1.0, 0, min(1, (1 - q) * 2.5) if a_ == 'out' else min(1, q * 4))
            continue
        sc, dx, dy, rot = k_, 0.0, 6 * math.sin(u * 2.2 + k), 0.0
        if a_ == 'pulse': sc *= 1 + .06 * math.sin(u * 7.5)
        elif a_ == 'grow': sc *= .35 + .65 * sine_io(e)
        elif a_ == 'shrink': sc *= 1 - .3 * sine_io(e); rot = 3 * math.sin(u * 9) * e
        elif a_ == 'swell': sc *= .72 + .33 * sine_io(e)
        elif a_ == 'drift': dx = (e - .5) * W * .5
        elif a_ == 'spin': rot = u * 40
        put(f, sp_, x + dx, y + dy, sc, rot)
    return np.asarray(f.convert('RGB'))
PILL_Y = int(H * .13)   # 11/12 (analyse Kurzgesagt) : l'étiquette est un badge en haut de l'image, au-dessus du sujet
NUMW = {'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5, 'six': 6, 'sept': 7, 'huit': 8, 'neuf': 9, 'dix': 10, 'onze': 11, 'douze': 12, 'quinze': 15, 'vingt': 20, 'trente': 30,
        'cinquante': 50, 'cent': 100, 'mille': 1000, 'million': 1000000, 'millions': 1000000, 'milliard': 10 ** 9, 'milliards': 10 ** 9}
UNITS = ('secondes', 'seconde', 'minutes', 'minute', 'heures', 'heure', 'h', '%', 'fois', 'ans', 'jours', 'kilos', 'kg', 'mètres', 'mètre', 'km', 'litres', 'litre', 'degrés', '°c', 'muscles', 'os', 'battements', 'cellules', 'personnes', 'mots', 'gouttes', 'grammes', 'g', 'cm', 'mm', 'mille', 'millions', 'milliards', 'centimètre', 'centimètres')
def _num(w):
    w = w.lower().strip('.,!?:;«»"\u00a0 ')
    if any(c.isdigit() for c in w): return w
    return str(NUMW[w]) if w in NUMW else None
NUMS = []   # (temps, texte) : un badge chiffré qui saute au moment où le chiffre est dit (rythme Kurzgesagt : un élément nouveau toutes les 1-2 s)
for k, (li, w, tw) in enumerate(WORDS):
    if li == 0: continue
    n_ = _num(w)
    if not n_ or (NUMS and tw - NUMS[-1][0] < 1.6): continue
    nxt = WORDS[k + 1][1].lower().strip('.,!?:;\u00a0') if k + 1 < len(WORDS) and WORDS[k + 1][0] == li else ''
    NUMS.append((tw, n_ + (' ' + nxt if nxt in UNITS else '')))
def num_badge(f, t, lab_has_num):
    for t0, txt in NUMS:
        u = t - t0
        if not 0 <= u < 1.9 or lab_has_num: continue
        k = pop(t, t0, 8); a = 1 - clamp01((u - 1.6) / .3)
        digits = ''.join(c for c in txt.split(' ')[0] if c.isdigit())
        shown = txt
        if digits and len(digits) <= 7 and u < .5:   # le chiffre « compte » jusqu'à sa valeur
            val = int(int(digits) * sine_io(u / .5)); shown = txt.replace(digits, str(val), 1)
        d = ImageDraw.Draw(f); size = 110 * k; ft = F(size); tw = d.textlength(shown, font=ft); x, y = W / 2, H * .24
        pw, ph = tw + 80 * k, size * 1.35
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((x - pw / 2 + 8, y - ph / 2 + 10, x + pw / 2 + 8, y + ph / 2 + 10), radius=ph * .3, fill=(20, 8, 50, int(255 * a)))
        dl.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=ph * .3, fill=(255, 170, 40, int(255 * a)))
        dl.text((x - tw / 2, y - ph / 2 + size * .12), shown, font=ft, fill=(40, 14, 60, int(255 * a)))
        f.alpha_composite(lay.rotate(-4 * (1 - k) + 2, center=(x, y)))
SIM = {}
def similar(i):   # deux plans qui se suivent avec la même composition (scène « SAME ») : fondu doux au lieu d'une coupe
    if i <= 0 or i in LAYERS or (i - 1) in LAYERS: return False   # plans calques : pas de fondu sur le fond nu
    if i not in SIM:
        a = cv2.resize(get(SHOTS[i - 1][2]), (54, 96)).astype(np.float32); b = cv2.resize(get(SHOTS[i][2]), (54, 96)).astype(np.float32)
        SIM[i] = float(np.abs(a - b).mean()) < 28
    return SIM[i]
def frame(t):
    if t < T_HOOK: f = hook(t)
    else:
        s = [x for x in SHOTS if x[0] <= t][-1]; t0, t1, p, lab, mi = s; u = (t - t0) / max(.1, t1 - t0)
        z0, z1, dx, dy = MOVES[mi % len(MOVES)]; e = sine_io(u)
        pk = 0 if similar(mi) else 1; z = z0 + (z1 - z0) * e + .10 * pk * (1 - back_out((t - t0) / .4, 2.2))   # punch-in at the cut (pas dans une même scène)
        cl = None if mi in LAYERS else clip(p)
        if mi in LAYERS: f = Image.fromarray(layered(mi, t, t0, t1)).convert('RGBA')
        elif cl is not None:   # real animation: play the clip (slowed to fill the shot), camera almost still
            n_ = len(cl); ph = ((t - t0) * 26) % (2 * n_ - 2); k = ph if ph < n_ - 1 else 2 * n_ - 2 - ph   # ping-pong at 0.85x: lively, never frozen
            a_, b_ = cl[int(k)], cl[min(n_ - 1, int(k) + 1)]; m_ = k - int(k)
            src = (a_ * (1 - m_) + b_ * m_).astype(np.uint8); z = 1.0 + .03 * e + .06 * pk * (1 - back_out((t - t0) / .4, 2.2))
            f = Image.fromarray(cam(src, z, 0, 0)).convert('RGBA')
        else: f = Image.fromarray(cam(get(p), z, dx * e + 5 * math.sin(t * 1.3), dy * e + 4 * math.cos(t * 1.1))).convert('RGBA')
        # 9/12 : plus de paillettes ni de points par-dessus les plans (les références sont en aplats nets) ; étiquette sous les visages, au-dessus des sous-titres
        if lab: pill(f, lab, W / 2, PILL_Y, t0 + .25, t, mi); burst(f, W / 2, PILL_Y, t, t0 + .25, 120, 12)
        num_badge(f, t, bool(lab) and any(c.isdigit() for c in lab))
        if similar(mi) and 0 <= t - t0 < 10 / FPS:   # même scène : l'image « évolue » (fondu de 0,33 s), sans coupe ni flash
            prev = SHOTS[mi - 1]; pz = MOVES[(mi - 1) % len(MOVES)]; q = sine_io((t - t0) * FPS / 10)
            old = Image.fromarray(cam(get(prev[2]), pz[1], pz[2], pz[3])).convert('RGBA'); f = Image.blend(old, f, q)
        elif mi % 3 == 1 and 0 <= t - t0 < 8 / FPS and mi > 0:   # Kurzgesagt-like loupe reveal: the new shot opens in a growing ringed circle
            prev = SHOTS[mi - 1]; pz = MOVES[(mi - 1) % len(MOVES)]
            base = Image.fromarray(cam(get(prev[2]), pz[1], pz[2], pz[3])).convert('RGBA'); q = sine_io((t - t0) * FPS / 8); r = 40 + 1250 * q
            cx, cy = W / 2, H * .5; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
            base.paste(f, (0, 0), m); ImageDraw.Draw(base).ellipse((cx - r, cy - r, cx + r, cy + r), outline=(166, 239, 240), width=18); f = base
        elif mi % 3 == 0 and mi > 0 and 0 <= t - t0 < 7 / FPS:   # whip pan : l'ancien plan file à gauche, le nouveau arrive de la droite
            q = sine_io((t - t0) * FPS / 7); prev = SHOTS[mi - 1]; pz = MOVES[(mi - 1) % len(MOVES)]
            old = cam(get(prev[2]), pz[1], pz[2], pz[3]); new = np.asarray(f.convert('RGB')); off = int(W * q)
            comp = np.concatenate([old[:, off:], new[:, :off]], axis=1) if off > 0 else old
            k_ = 31; comp = cv2.blur(comp, (k_, 1)) if 0.1 < q < 0.9 else comp
            f = Image.fromarray(np.ascontiguousarray(comp)).convert('RGBA')
        elif mi % 3 == 2 and 0 <= t - t0 < 3 / FPS: f.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(110 * (1 - (t - t0) * FPS / 3)))))
    subtitle(f, t)
    return f.convert('RGB')
# ---------------------------------------------------------------- audio
def audio(path):
    from pad import pad_mood, ambience, SR as ASR
    n = int(T_END * ASR); voice = np.zeros(n); mix = np.zeros(n); rng = np.random.RandomState(1)
    for i in range(len(WT)):
        a = dec(vfile(i), ASR); k = int(T0[i] * ASR); e = min(n, k + len(a)); voice[k:e] += a[:e - k]
    env = np.convolve(np.abs(voice), np.ones(int(.25 * ASR)) / int(.25 * ASR), 'same'); duck = np.convolve(np.where(env > .01, .045, .085), np.ones(int(.2 * ASR)) / int(.2 * ASR), 'same')
    bed = pad_mood(T_END + 1, 'curieux')[:n] * duck + ambience(T_END + 1, 'vent')[:n] * duck * .25
    def add(t, s_):
        i = int(max(0, t) * ASR); m_ = min(len(s_), n - i)
        if m_ > 0: mix[i:i + m_] += s_[:m_]
    def blip(t, f0=900, d=.12, g=.14): x = np.arange(int(d * ASR)) / ASR; add(t, np.sin(2 * np.pi * (f0 + 1200 * x / d) * x) * np.exp(-x * 40) * g)
    def whoosh(t, d=.3, g=.12): k = int(d * ASR); add(t, np.convolve(rng.normal(0, 1, k), np.ones(30) / 30, 'same') * np.sin(np.pi * np.arange(k) / k) * g)
    def thump(t, g=.5): x = np.arange(int(.18 * ASR)) / ASR; add(t, np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25) * g)
    for k in range(len(TL)): blip(.05 + .12 * k, 600 + 200 * k, g=.1)
    thump(T_REACT); blip(T_REACT + .02, 1300, g=.1)
    for t0, t1, p, lab, mi in SHOTS:
        whoosh(t0 - .12) if mi % 3 else blip(t0, 300, .06, .05)
        if lab: blip(t0 + .25, 700 + 100 * (mi % 4))
    out = voice + bed * .55 + mix; out = out / (np.abs(out).max() + 1e-9) * .9
    import soundfile as sf; sf.write(path, out.astype(np.float32), ASR)
if __name__ == '__main__':
    os.makedirs('/home/claude/out7', exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == 'sheet':
        ts = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [.3, T_REACT + .1] + [(a + b) / 2 for a, b, *_ in SHOTS]
        tl = [frame(x).resize((180, 320)) for x in ts]; sh = Image.new('RGB', (180 * min(len(tl), 10), 320 * ((len(tl) + 9) // 10)))
        for k, x in enumerate(tl): sh.paste(x, (180 * (k % 10), 320 * (k // 10)))
        sh.save(f'/tmp/pp/{V}_sheet.jpg', quality=85); print('ok', round(T_END, 1), 's', len(SHOTS), 'plans')
    else:
        wav = f'/tmp/pp/{V}.wav'; audio(wav); out = f'/home/claude/out7/{V}_v7.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                              '-vf', 'eq=saturation=1.18:contrast=1.06', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', out + '.tmp.mp4'], stdin=subprocess.PIPE)
        for i in range(int(T_END * FPS)): p.stdin.write(np.asarray(frame(i / FPS)).tobytes())
        p.stdin.close(); p.wait(); os.replace(out + '.tmp.mp4', out); os.remove(wav); print('video ok', out, round(T_END, 1))
