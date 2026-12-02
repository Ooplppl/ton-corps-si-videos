"""Full 'Ton corps sans eau' explainer (vertical 1080x1920, 30 fps): layered flat-vector assets animated in code.
usage: python3 render_full.py <assets_dir> <voice_dir> <voice_job.json> <out.mp4>"""
import sys, os, json, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PLANF, A, VD, OUT = sys.argv[1:5]
PL = json.load(open(PLANF))
W, H, FPS = 1080, 1920, 30
FONT = '/root/.fonts/baloo.ttf'
rng = np.random.default_rng(5)
def F(s): return ImageFont.truetype(FONT, max(1, int(s)))
_SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')  # Baloo has no subscript digits
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def spring(x, k=7, d=4.5): x = max(x, 0); return 1 - math.exp(-d * x) * math.cos(k * x)
def lerp(a, b, t): return a + (b - a) * t

# ---------------- assets ----------------
def bgimg(name, scale=1.15):
    im = Image.open(f'{A}/{name}.jpg').convert('RGB'); return im.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
def cutout(name, h):
    im = np.array(Image.open(f'{A}/{name}.jpg').convert('RGB')).astype(np.int16)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    lab = (g - np.maximum(r, b) > 40).astype(np.uint8); ff = np.zeros((lab.shape[0] + 2, lab.shape[1] + 2), np.uint8)
    for (x, y) in [(0, 0), (lab.shape[1] - 1, 0), (0, lab.shape[0] - 1), (lab.shape[1] - 1, lab.shape[0] - 1), (lab.shape[1] // 2, 0), (lab.shape[1] // 2, lab.shape[0] - 1)]:
        if lab[y, x] == 1: cv2.floodFill(lab, ff, (x, y), 2)
    alpha = np.where(lab == 2, 0, 255).astype(np.uint8)
    alpha = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3), np.uint8)), (5, 5), 0)
    spill = im[..., 1] > np.maximum(im[..., 0], im[..., 2]); im[..., 1] = np.where(spill & (alpha < 250), np.maximum(im[..., 0], im[..., 2]), im[..., 1])
    o = Image.fromarray(np.dstack([im.clip(0, 255).astype(np.uint8), alpha]), 'RGBA'); o = o.crop(o.getbbox())
    return o.resize((int(o.width * h / o.height), h), Image.LANCZOS)
def heart_sprite(h=520):
    s = 4; c = Image.new('RGBA', (h * s, h * s), (0, 0, 0, 0)); d = ImageDraw.Draw(c); u = h * s
    col, sh = (237, 75, 164, 255), (196, 48, 128, 255)
    d.ellipse((u * .08, u * .12, u * .52, u * .56), fill=sh); d.ellipse((u * .48, u * .12, u * .92, u * .56), fill=sh)
    d.polygon([(u * .1, u * .42), (u * .9, u * .42), (u * .5, u * .92)], fill=sh)
    d.ellipse((u * .1, u * .1, u * .5, u * .5), fill=col); d.ellipse((u * .5, u * .1, u * .9, u * .5), fill=col)
    d.polygon([(u * .12, u * .36), (u * .88, u * .36), (u * .5, u * .86)], fill=col)
    d.ellipse((u * .2, u * .17, u * .32, u * .25), fill=(255, 180, 215, 255))
    for ex in (.37, .63):
        d.ellipse((u * (ex - .07), u * .3, u * (ex + .07), u * .48), fill=(255, 255, 255, 255))
        d.ellipse((u * (ex - .035), u * .36, u * (ex + .035), u * .45), fill=(9, 19, 75, 255))
    d.arc((u * .44, u * .5, u * .56, u * .58), 200, 340, fill=(9, 19, 75, 255), width=u // 70)
    d.ellipse((u * .74, u * .26, u * .8, u * .36), fill=(140, 220, 255, 255))  # sweat drop
    return c.resize((h, h), Image.LANCZOS)

def place(canvas, spr, cx, cy, sx=1.0, sy=None, rot=0, alpha=1.0, anchor='bottom'):
    sy = sx if sy is None else sy; s = spr
    if sx != 1 or sy != 1: s = s.resize((max(1, int(s.width * sx)), max(1, int(s.height * sy))), Image.BILINEAR)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * alpha)))
    y = cy - s.height if anchor == 'bottom' else cy - s.height / 2
    canvas.alpha_composite(s, (int(cx - s.width / 2), int(y)))

def cam(img, t, z0, z1, x0=.5, x1=.5, y0=.5, y1=.5):
    e = ease(t); z = lerp(z0, z1, e); cw, ch = W / z, H / z
    cx = (img.width - cw) * lerp(x0, x1, e); cy = (img.height - ch) * lerp(y0, y1, e)
    return img.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert('RGBA')

def grad(c1, c2):
    y = np.linspace(0, 1, H)[:, None, None]; a = np.array(c1)[None, None] * (1 - y) + np.array(c2)[None, None] * y
    return Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)).convert('RGBA')
def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def particles(c, t, n=30, col=(140, 220, 255), seed=1, up=60, size=(3, 9)):
    r = np.random.default_rng(seed); d = ImageDraw.Draw(c, 'RGBA')
    for i in range(n):
        x = r.uniform(0, W) + 20 * math.sin(t * .8 + i); y = (r.uniform(0, H) - up * t * r.uniform(.5, 1.5)) % H
        s = r.uniform(*size); a = int(140 + 90 * math.sin(t * 2 + i)); d.ellipse((x - s, y - s, x + s, y + s), fill=col + (max(30, a),))

def pill(c, text, x, y, col, pop, size=46):
    text = text.translate(_SUB)
    if pop <= 0: return
    s = spring(pop * 3.2); f = F(size * s); d = ImageDraw.Draw(c)
    w = d.textlength(text, font=f); h = size * s * 1.25; pad = size * .55 * s
    d.rounded_rectangle((x - w / 2 - pad, y - h / 2, x + w / 2 + pad, y + h / 2), radius=h / 2, fill=col + (255,))
    d.text((x - w / 2, y - h * .62), text, font=f, fill=(255, 255, 255))
def arrow(c, x0, y0, x1, y1, col=(255, 255, 255), k=1.0):
    if k <= 0: return
    d = ImageDraw.Draw(c); x1, y1 = lerp(x0, x1, ease(k)), lerp(y0, y1, ease(k))
    d.line((x0, y0, x1, y1), fill=col, width=10); a = math.atan2(y1 - y0, x1 - x0)
    d.polygon([(x1, y1), (x1 - 34 * math.cos(a - .5), y1 - 34 * math.sin(a - .5)), (x1 - 34 * math.cos(a + .5), y1 - 34 * math.sin(a + .5))], fill=col)
def bubble(c, text, x, y, pop):
    text = text.translate(_SUB)
    if pop <= 0: return
    s = spring(pop * 3); f = F(56 * s); d = ImageDraw.Draw(c); w = d.textlength(text, font=f); h = 90 * s
    d.rounded_rectangle((x - w / 2 - 34 * s, y - h, x + w / 2 + 34 * s, y), radius=30 * s, fill=(255, 255, 255))
    d.polygon([(x - 20 * s, y - 2), (x + 10 * s, y - 2), (x - 30 * s, y + 40 * s)], fill=(255, 255, 255))
    d.text((x - w / 2, y - h * .92), text, font=f, fill=(9, 19, 75))
def title(c, lines_, pop, y0=330, size=120, col=(255, 210, 68)):
    for i, ln in enumerate(lines_):
        s = spring((pop - i * .12) * 2.6)
        if s <= 0.02: continue
        f = F(size * s); d = ImageDraw.Draw(c); w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y0 + i * size * 1.05), ln, font=f, fill=col, stroke_width=int(16 * s), stroke_fill=(9, 19, 75))
def hook_title(c, lines_, pop, alpha, size=150):
    # refs: huge stacked title (3-4 lines), lime/yellow fill, thick dark outline, RGB-split jitter, first ~2.5 s
    if alpha <= .02: return
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L); y = 210
    for i, ln in enumerate(lines_):
        sc = spring((pop - i * .1) * 2.8)
        if sc <= .02: continue
        f = F(size * sc * (1.18 if i == len(lines_) - 1 else 1)); w = d.textlength(ln, font=f)
        if w > W - 80: f = F(size * sc * (1.18 if i == len(lines_) - 1 else 1) * (W - 80) / w); w = d.textlength(ln, font=f)
        x = (W - w) / 2; jx = 7 * math.sin(pop * 37 + i) if pop < 2.4 else 0
        d.text((x - 9 + jx, y), ln, font=f, fill=(0, 230, 255, 170), stroke_width=int(18 * sc), stroke_fill=(0, 230, 255, 120))
        d.text((x + 9 - jx, y), ln, font=f, fill=(255, 40, 160, 170), stroke_width=int(18 * sc), stroke_fill=(255, 40, 160, 120))
        d.text((x, y), ln, font=f, fill=(214, 255, 60), stroke_width=int(18 * sc), stroke_fill=(16, 8, 40))
        y += size * sc * 1.02
    if alpha < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * alpha)))
    c.alpha_composite(L)
def stat(c, x, y, value, label, pop, col=(36, 60, 219)):
    if pop <= 0: return
    s = spring(pop * 3); d = ImageDraw.Draw(c); w, h = 520 * s, 300 * s
    d.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), radius=40 * s, fill=(255, 255, 255))
    f = F(150 * s); tw = d.textlength(value, font=f); d.text((x - tw / 2, y - h * .5), value, font=f, fill=col)
    f2 = F(48 * s); tw = d.textlength(label, font=f2); d.text((x - tw / 2, y + h * .14), label, font=f2, fill=(9, 19, 75))
def chart(c, t, v_to, alarm_from=2.0):
    """mini graph: % of body weight lost as water (x) -> danger (curve), drawn progressively up to v_to."""
    d = ImageDraw.Draw(c); x0, y0, w, h = 150, 650, 780, 620
    d.rounded_rectangle((x0 - 50, y0 - 120, x0 + w + 50, y0 + h + 120), radius=40, fill=(240, 246, 220))
    d.line((x0, y0 + h, x0 + w, y0 + h), fill=(9, 19, 75), width=8); d.line((x0, y0, x0, y0 + h), fill=(9, 19, 75), width=8)
    f = F(40)
    for v in (0, 2, 5, 10):
        xx = x0 + w * v / 10; d.text((xx - 20, y0 + h + 20), f'{v} %', font=f, fill=(9, 19, 75))
    d.text((x0, y0 - 100), 'Eau perdue (% du poids)', font=F(42), fill=(9, 19, 75))
    pts = []
    for i in range(101):
        v = 10 * i / 100
        if v > v_to * ease(t): break
        pts.append((x0 + w * v / 10, y0 + h - h * (v / 10) ** 1.6))
    if v_to >= 9: d.rectangle((x0 + w * .82, y0, x0 + w, y0 + h), fill=(255, 210, 210))
    if len(pts) > 1:
        d.line(pts, fill=(237, 75, 164), width=14, joint='curve'); px, py = pts[-1]; d.ellipse((px - 22, py - 22, px + 22, py + 22), fill=(255, 133, 29))

def caption(c, text, pop):
    text = text.translate(_SUB)
    if not text: return
    d = ImageDraw.Draw(c); f = F(62); w = d.textlength(text, font=f)
    d.text(((W - w) / 2, H - 520), text, font=f, fill=(255, 255, 255), stroke_width=5, stroke_fill=(9, 19, 75))


PAL = [((30, 11, 75), (59, 21, 128)), ((59, 21, 128), (90, 31, 168)), ((46, 190, 240), (69, 201, 243)), ((42, 45, 181), (106, 31, 176)), ((95, 216, 232), (54, 194, 247)), ((90, 31, 168), (138, 79, 224)), ((21, 167, 168), (30, 143, 168)), ((106, 16, 120), (156, 30, 142)), ((11, 10, 31), (26, 18, 64)), ((79, 168, 245), (46, 123, 224))]
REFBG = os.environ.get('REFBG', '1') == '1'  # refs: flat colour / soft gradient backgrounds, no patterns
_FLATC = {}
def flatbg(pal):
    if pal in _FLATC: return _FLATC[pal]
    c1, c2 = PAL[pal % len(PAL)]; yy = np.linspace(0, 1, H)[:, None, None]
    a = (np.array(c1)[None, None] * (1 - yy) + np.array(c2)[None, None] * yy) * np.ones((1, W, 1))
    X, Y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)); r = np.sqrt(X ** 2 + ((Y + .1) * .8) ** 2)
    a = a + 26 * np.clip(1 - r, 0, 1)[..., None] - 18 * np.clip(r - .9, 0, 1)[..., None]  # soft glow behind the subject + light vignette
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA'); _FLATC[pal] = im; return im
def flashy(style, pal, t):
    if REFBG and style not in ('stars', 'split'): return flatbg(pal % len(PAL)).copy()
    c1, c2 = PAL[pal % len(PAL)]; c = Image.new('RGBA', (W, H), c1 + (255,)); d = ImageDraw.Draw(c)
    lt = tuple(min(255, int(v * 1.12 + 18)) for v in c1)
    if style == 'rays':
        a0 = t * 4
        for i in range(18):
            a = math.radians(a0 + i * 20); b = math.radians(a0 + i * 20 + 10); cx, cy = W / 2, H * .45
            d.polygon([(cx, cy), (cx + 3000 * math.cos(a), cy + 3000 * math.sin(a)), (cx + 3000 * math.cos(b), cy + 3000 * math.sin(b))], fill=lt + (255,))
    elif style == 'waves':
        for j in range(14):
            y0 = j * 160 - 80; pts = [(x, y0 + 22 * math.sin(x / 70 + t * 1.2 + j)) for x in range(0, W + 20, 20)]
            d.line(pts, fill=c2 + (255,), width=22)
    elif style == 'dots':
        for j in range(16):
            for i in range(9):
                x = i * 130 + (65 if j % 2 else 0); y = (j * 130 + t * 15) % (H + 130) - 65; d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=c2 + (255,))
    elif style == 'zigzag':
        for j in range(12):
            y0 = j * 180 + (t * 20) % 180 - 180; pts = [(x, y0 + (40 if (x // 60) % 2 else -40)) for x in range(0, W + 120, 60)]
            d.line(pts, fill=c2 + (255,), width=18)
    elif style == 'grid':
        c.paste(Image.new('RGBA', (W, H), c1 + (255,))); hz = H * .42
        for i in range(-12, 13):
            d.line((W / 2 + i * 40, hz, W / 2 + i * 260, H), fill=c2 + (255,), width=6)
        for j in range(1, 14):
            y = hz + (H - hz) * ((j + (t * .6) % 1) / 14) ** 2; d.line((0, y, W, y), fill=c2 + (255,), width=6)
    elif style == 'blobs':
        for j, (r, col) in enumerate([(900, c2), (700, lt), (480, c1)]):
            pts = [(W / 2 + (r + 60 * math.sin(a * 5 + t * 2 + j)) * math.cos(a), H * .5 + (r + 60 * math.sin(a * 5 + t * 2 + j)) * math.sin(a) * 1.2) for a in np.linspace(0, 2 * math.pi, 90)]
            d.polygon(pts, fill=col + (255,))
    elif style == 'split':
        d.polygon([(0, 0), (W, 0), (W, H * .35), (0, H * .62)], fill=c2 + (255,))
    elif style == 'stars':
        c.paste(grad(c1, c2)); particles(c, t, 70, (255, 255, 255), 11, up=20, size=(2, 6))
    return c

def shake(c, t, amp):
    if amp <= 0: return c
    dx, dy = int(amp * math.sin(t * 61)), int(amp * math.cos(t * 47)); return ImageChops_offset(c, dx, dy)
def ImageChops_offset(c, dx, dy):
    from PIL import ImageChops
    return ImageChops.offset(c, dx, dy)


# ---------------- load (from plan) ----------------
BG = {k: bgimg(k, 1.25) for k in PL.get('plates', {}) if os.path.exists(f'{A}/{k}.jpg')}
S = {}
for k, h in PL.get('sprites', {}).items():
    if os.path.exists(f'{A}/{k}.jpg'): S[k] = cutout(k, h)
    elif os.path.exists(f'{A}/ref_{k.upper()}.jpg'): S[k] = cutout(f'ref_{k.upper()}', h)
lines = PL['lines']
segs = []; t = 0.4
for i in range(len(lines)):
    f0 = f'{VD}/{i:02d}.mp3'; f = f'/tmp/vfast_{i:02d}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f0, '-af', 'atempo=1.1,silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', f], check=True)
    d = dur(f); segs.append((t, t + d, f, lines[i])); t += d + 0.12
TOTAL = t + 1.0

import difflib, unicodedata
from faster_whisper import WhisperModel
_wm = WhisperModel('small', device='cpu', compute_type='int8')
def _norm(w): return ''.join(ch for ch in unicodedata.normalize('NFD', w.lower()) if ch.isalnum())
SW = {}
for li, (a_, b_, f_, txt) in enumerate(segs):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f_, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    ws = [(w.word.strip(), w.start, w.end) for sg in _wm.transcribe(np.frombuffer(pcm, np.float32), language='fr', word_timestamps=True)[0] for w in sg.words]
    sw = txt.replace('…', '… ').split(); st = [None] * len(sw)
    A = [_norm(w) for w in sw]; B = [_norm(w[0]) for w in ws]
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for k in range(blk.size): st[blk.a + k] = ws[blk.b + k][1]
    known = [(i, x) for i, x in enumerate(st) if x is not None]
    if not known: known = [(0, 0.0)]
    for i in range(len(st)):  # interpolate the words whisper heard differently
        if st[i] is None:
            lo = max([k for k in known if k[0] < i], default=(-1, 0.0)); hi = min([k for k in known if k[0] > i], default=(len(st), b_ - a_))
            st[i] = lo[1] + (hi[1] - lo[1]) * (i - lo[0]) / (hi[0] - lo[0])
    SW[li] = st
def wtime(li, wi):
    st = SW[li]; return segs[li][0] + (st[wi] if wi < len(st) else segs[li][1] - segs[li][0])
chunks = []
for li, (a, b, f, txt) in enumerate(segs):
    sw = txt.replace('…', '… ').split(); grp = []
    for j, w in enumerate(sw):
        grp.append(j)
        if len(grp) == 3 or w.endswith(('.', ',', '?', '!', '…', ':')) or j == len(sw) - 1:
            t0 = wtime(li, grp[0]); t1 = wtime(li, grp[-1] + 1) if grp[-1] + 1 < len(sw) else b
            chunks.append((t0, t1, ' '.join(sw[x] for x in grp))); grp = []

# ---------------- generic shots ----------------
NAVY, INDIGO, ROYAL, PURPLE, CYAN, ORANGE, PINK, YELLOW, LBLUE = [hexc(x) for x in ('#11052E', '#371066', '#243CDB', '#6513AB', '#36C2F7', '#E55325', '#E53494', '#F4C50A', '#84E3EE')]
COL = {'orange': ORANGE, 'pink': PINK, 'purple': PURPLE, 'cyan': (21, 167, 168), 'red': (220, 40, 60), 'yellow': (200, 150, 0), 'blue': ROYAL}
CUR = {'style': 'rays', 'pal': 0}
def BGX(t): return flashy(CUR['style'], CUR['pal'], t)
def spr(key): return S.get(key)
def put_char(c, key, t, u, sc=1.0, x=W / 2, y=.82, wob=0, ph=0):
    sp = spr(key)
    if sp is None: return
    # refs: subtle breathing (squash 1.5%, rise 6 px) + small sway; big hops only on 'wob' shots
    z = sc * (.6 + .4 * spring(u * 2.6)); b = math.sin(t * 2.2 + ph); b2 = math.sin(t * 5.3 + ph * 2)
    # refs: characters never freeze - breathing, head tilt, little hop on entry, slow drift, talk bob
    hop = 25 * abs(math.sin(t * 2.5 + ph)) if wob else 10 * (1 + b) / 2 + 60 * max(0, math.sin(min(u, .5) * 2 * math.pi)) * (u < .5)
    place(c, sp, x + wob * math.sin(t * 22) + 14 * math.sin(t * .9 + ph), H * y - hop - 4 * b2, z * (1 + .03 * b), z * (1 - .03 * b), rot=3.0 * b + 1.0 * b2)
def deco(c, sh, u):
    if sh.get('pill'): pill(c, sh['pill'], W / 2, sh.get('pill_y', 520), COL.get(sh.get('pill_col', 'orange'), ORANGE), u - .25, 58)
    if sh.get('bub'): bubble(c, sh['bub'], W * sh.get('bub_x', .62), sh.get('bub_y', 700), u - .35)
    if sh.get('alarm') and int(u * 5) % 2 == 0: c.alpha_composite(Image.new('RGBA', (W, H), (255, 40, 40, 80)))
def make_shot(sh):
    typ = sh.get('type', 'char')
    def fn(c, k, t, T):
        u = k * T
        if typ == 'plate' and sh.get('plate') in BG:
            mv = sh.get('move', 'push'); B = BG[sh['plate']]
            c.paste(cam(B, k, 1.0, 1.12, .5, .5, .55, .4) if mv == 'push' else cam(B, k, 1.0, 1.0, 0.0, 1.0, .5, .5) if mv == 'pan' else cam(B, k, 1.12, 1.0, .5, .5, .45, .55))
            particles(c, t, 18, (180, 220, 255), 3)
        else:
            c.paste(BGX(t))
        if typ == 'title':
            sp = spr(sh.get('char')); pb = ease((u - 2.3) / 1.0)
            if sp is not None:
                hs0, hs1 = 1.55 * H, .55 * H; hs = lerp(hs0, hs1, pb); z = hs / sp.height
                bot = lerp(.34 * H + hs0, .92 * H, pb); b = math.sin(t * 2.2)
                place(c, sp, W / 2 + 10 * math.sin(t * 1.3), bot - 8 * (1 + b) / 2, z * (1 + .02 * b), z * (1 - .02 * b), rot=1.5 * b)
            hook_title(c, sh['title'], u, 1 - ease((u - 2.2) / .6), size=sh.get('size', 150))
        elif typ == 'end':
            put_char(c, sh.get('char'), t, u, sh.get('scale', .9), y=sh.get('y', .92))
            title(c, sh['title'], u - .6, y0=260, size=104)
        elif typ == 'stat':
            if sh.get('char'): put_char(c, sh['char'], t, u, sh.get('scale', .8), y=sh.get('y', .9))
            a0, a1 = sh.get('from'), sh.get('to')
            val = sh['value'] if a0 is None else f"{int(round(lerp(a0, a1, ease(k * 1.5))))}{sh.get('suffix', '')}"
            stat(c, W / 2, 380, val, sh.get('label', ''), u - .1, COL.get(sh.get('col', 'blue'), ROYAL))
        elif typ == 'loupe':
            d = ImageDraw.Draw(c); r = 330 * spring(u * 2.5); cx, cy = W / 2, H * .45
            if r > 5:
                c0, c1 = hexc(sh.get('c0', '#FFF096')), hexc(sh.get('c1', '#CD821E')); col = tuple(int(lerp(a, b, ease(k * 1.3))) for a, b in zip(c0, c1))
                d.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=(255, 255, 255)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
                if sh.get('char') and spr(sh['char']) is not None:
                    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
                    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); put_char(lay, sh['char'], t, u, sh.get('scale', .9), y=.62)
                    c.paste(lay, (0, 0), Image.fromarray(np.minimum(np.array(m), np.array(lay.getchannel('A')))))
        elif typ == 'many':
            n = sh.get('n', 5)
            for i in range(n): put_char(c, sh['char'], t, u - i * .08, sh.get('scale', .55), x=W * (i + .5) / n, y=sh.get('y', .78), ph=i)
        elif typ in ('duo', 'trio'):
            ks = sh['chars']; n = len(ks)
            for i, kk in enumerate(ks): put_char(c, kk, t, u - i * .15, sh.get('scale', .7), x=W * (i + .5) / n, y=sh.get('y', .8), ph=i)
        else:
            # refs: varied framing - wide / medium / close-up cropped by the frame edge
            fr = sh.get('frame', ['wide', 'medium', 'close'][PL['shots'].index(sh) % 3] if not sh.get('extra') and not sh.get('with') else 'wide')
            HERO = next((s2.get('char') for s2 in PL['shots'] if s2.get('type') == 'title'), None)
            k0 = sh.get('char'); sp0 = spr(k0); hero = sp0 is not None and HERO and (k0 == HERO or k0.startswith(HERO + '_'))
            if not hero and fr == 'close': fr = 'medium'
            fz = {'wide': 1.0, 'medium': 1.3, 'close': 1.9}[fr]; z0 = sh.get('scale', 1.0) * fz
            if sp0 is not None and fr != 'wide':  # keep the head (hero) / the middle (object) inside the frame
                hpx = z0 * sp0.height; y0 = ((.24 * H + hpx) if hero else (.62 * H + hpx / 2)) / H
            else: y0 = sh.get('y', .82)
            for i, kk in enumerate([k0] + sh.get('extra', [])):
                put_char(c, kk, t, u - i * .2, z0 if i == 0 else sh.get('scale', 1.0) * .6, x=W / 2 if i == 0 else W * (.2 + .6 * (i % 2)), y=y0 if i == 0 else .5, wob=sh.get('wob', 0))
        if sh.get('with'):  # hero slides in from the left and reacts beside the object
            e = ease(min(1, max(0, (u - .15) * 2.2)))
            put_char(c, sh['with'], t, max(u - .15, 0), .5, x=lerp(-200, W * .2, e), y=.93, ph=1.3)
        deco(c, sh, u)
        if typ != 'plate':  # refs: slow continuous push-in on every shot (+5% over ~2 s)
            zf = 1 + .05 * min(1, u / 2.2)
            if zf > 1.002:
                cw, ch = int(W / zf), int(H / zf); x0, y0 = (W - cw) // 2, int((H - ch) * .45)
                c.paste(c.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR))
    return fn
PLAN = [(sh['line'], sh.get('w', 0), make_shot(sh), sh.get('bg', 'rays') if sh.get('type') != 'plate' else '', sh.get('pal', 0), sh.get('shake', 0), sh.get('flash', 0)) for sh in PL['shots']]
LINEBG = {}
for (li, wi, fn, st, pal, shk, fl) in PLAN:
    if st and li not in LINEBG: LINEBG[li] = (st, pal)
# refs: dark violet and bright flashy backgrounds alternate -> never two dark lines in a row
_DARK = {0, 1, 8}; _BRIGHT = [2, 7, 4, 6, 3, 9]; _bi = 0
for li in sorted(LINEBG):
    if li - 1 in LINEBG and LINEBG[li][1] in _DARK and LINEBG[li - 1][1] in _DARK:
        LINEBG[li] = (LINEBG[li][0], _BRIGHT[_bi % len(_BRIGHT)]); _bi += 1
PLAN = [(li, wi, fn, (LINEBG.get(li, (st, pal))[0] if st else st), (LINEBG.get(li, (st, pal))[1] if st else pal), shk, fl) for (li, wi, fn, st, pal, shk, fl) in PLAN]
SHOTS = []
for i, (li, wi, fn, st, pal, shk, fl) in enumerate(PLAN):
    a = 0 if i == 0 else wtime(li, wi) - .05
    SHOTS.append([a, None, fn, st, pal, shk, fl, li])
for i in range(len(SHOTS)): SHOTS[i][1] = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
SHOTS = [tuple(x) for x in SHOTS]
_TR = {'iris': ('iris', (W * .5, H * .45)), 'zoomin': ('zoomin', (W * .5, H * .5)), 'slide': ('slide', None), 'flash': ('flash', None), 'curtain': ('curtain', None), 'cut': ('cut', None)}
LINETRANS = {int(k): _TR[v] for k, v in PL.get('transitions', {}).items()}
CURTAIN = PL.get('curtain', next(iter(S)) if S else None)

def render_shot(idx, t):
    a, b, fn, st, pal, shk, fl, li = SHOTS[idx]; T = b - a; k = (t - a) / T
    CUR['style'] = st or 'rays'; CUR['pal'] = pal; c = Image.new('RGBA', (W, H), NAVY + (255,)); fn(c, k, t, T); u = t - a
    if shk: c = shake(c, t, shk * max(0, 1 - u / .6))
    return c.convert('RGBA')
def frame(t):
    idx = max(i for i, s_ in enumerate(SHOTS) if s_[0] <= t) if t >= SHOTS[0][0] else 0
    a, b, fn, st, pal, shk, fl, li = SHOTS[idx]; u = t - a
    c = render_shot(idx, t)
    newline = idx > 0 and SHOTS[idx - 1][7] != li
    tr, pt = LINETRANS.get(li, ('cut', None)) if newline else ('none', None)
    if tr == 'iris' and u < .32:
        prev = render_shot(idx - 1, t); r = 1700 * ease(u / .32) ** 1.4
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r), fill=255)
        ring = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((pt[0] - r, pt[1] - r, pt[0] + r, pt[1] + r), outline=(255, 255, 255, 255), width=14)
        prev.paste(c, (0, 0), m); prev.alpha_composite(ring); c = prev
    elif tr == 'zoomin':
        if u < .2:  # dive into the previous shot's object
            prev = render_shot(idx - 1, t); z = 1 + 5 * (u / .2) ** 2; cx, cy = pt
            cw, ch = W / z, H / z; c = prev.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
        elif u < .45:
            z = 1 + .4 * (1 - ease((u - .2) / .25)); cc = c.resize((int(W * z), int(H * z)), Image.BILINEAR); c = cc.crop(((cc.width - W) // 2, (cc.height - H) // 2, (cc.width - W) // 2 + W, (cc.height - H) // 2 + H))
    elif tr == 'flash':
        if u < .1:
            prev = render_shot(idx - 1, t); prev.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * u / .1)))); c = prev
        elif u < .3: c.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - (u - .1) / .2)))))
    elif tr == 'slide' and u < .3:
        prev = render_shot(idx - 1, t); e = ease(u / .3); y = int(H * e)
        out = Image.new('RGBA', (W, H)); out.paste(prev, (0, -y)); out.paste(c, (0, H - y)); c = out
    elif tr == 'curtain' and u < .4:
        prev = render_shot(idx - 1, t); e = u / .4; spr = S[CURTAIN].resize((900, int(900 * S[CURTAIN].height / S[CURTAIN].width)), Image.BILINEAR)
        x = int(-spr.width + (W + spr.width * 1.6) * e); m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, max(0, x + spr.width // 2), H), fill=255)
        prev.paste(c, (0, 0), m); prev.alpha_composite(spr, (x, int(H / 2 - spr.height / 2))); c = prev
    if fl and u < .12 and tr not in ('flash',): c.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(220 * (1 - u / .12)))))
    for (ca, cb, txt) in chunks:
        if ca <= t < cb: caption(c, txt, t - ca)
    return c.convert('RGB'), None

# ---------------- render ----------------
if os.environ.get('SHEET'):
    ts = [float(x) for x in os.environ['SHEET'].split(',')]
    ims = [frame(x)[0].resize((270, 480)) for x in ts]; sheet = Image.new('RGB', (270 * min(8, len(ims)), 480 * math.ceil(len(ims) / 8)))
    for i, im in enumerate(ims): sheet.paste(im, ((i % 8) * 270, (i // 8) * 480))
    sheet.save('/tmp/sheet.jpg'); print('sheet', TOTAL); sys.exit()
p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '/tmp/tcs_v.mp4'], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)): p.stdin.write(np.asarray(frame(i / FPS)[0]).tobytes())
p.stdin.close(); p.wait()

import soundfile as sf
from pad import pad, SR
mix = np.zeros(int(TOTAL * SR) + SR)
for (a, b, f, _) in segs:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, '-ar', str(SR), '-ac', '1', '/tmp/l.wav'], check=True)
    v, _ = sf.read('/tmp/l.wav'); s = int(a * SR); mix[s:s + len(v)] += v
from pad import pad_mood, hum_pulse, ambience
LINEMOOD = {i: tuple(x) for i, x in enumerate(PL.get('moods', [['curieux', None]] * len(lines)))}
bed = np.zeros(len(mix))
for li, (a, b, f, _) in enumerate(segs):
    a0 = 0 if li == 0 else a - .15; b0 = segs[li + 1][0] if li + 1 < len(segs) else TOTAL
    mood, amb = LINEMOOD.get(li, ('curieux', None)); L = b0 - a0 + .6
    part = pad_mood(L, mood) * .9
    if mood == 'joyeux': part = part * .7 + hum_pulse(L) * .35
    if amb: part = part + ambience(L, amb) * (.25 if amb == 'eau' else .35)
    fade = np.minimum(1, np.minimum(np.arange(len(part)) / (.3 * SR), (len(part) - np.arange(len(part))) / (.3 * SR)))
    i0 = int(a0 * SR); e = min(len(bed), i0 + len(part)); bed[i0:e] += (part * fade)[:e - i0]
env = np.full(len(mix), 0.075)
for (a, b, f, _) in segs: env[int(a * SR):int(b * SR)] = 0.028
env = np.convolve(env, np.ones(SR // 4) / (SR // 4), 'same'); mix += bed * env
def blip(t, f0=900, d=.12, g=.22):
    n = int(d * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * (f0 + 1200 * x / d) * x) * np.exp(-x * 40) * g; i = int(t * SR); mix[i:i + n] += s[:max(0, len(mix) - i)]
def whoosh(t, d=.3, g=.16):
    n = int(d * SR); s = np.convolve(rng.normal(0, 1, n), np.ones(30) / 30, 'same') * np.sin(np.pi * np.arange(n) / n) * g; i = int(max(0, t) * SR); mix[i:i + n] += s[:max(0, len(mix) - i)]
def thump(t, g=.5):
    n = int(.18 * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25) * g; i = int(t * SR); mix[i:i + n] += s[:max(0, len(mix) - i)]
for i, (a, b, fn, *_r) in enumerate(SHOTS):
    if i and SHOTS[i - 1][7] != _r[-1] and LINETRANS.get(_r[-1], ('cut',))[0] != 'cut': whoosh(a - .1, .25, .1)
for i, (a, b, fn, *_r) in enumerate(SHOTS):  # small pop on each new subject
    blip(a + .05, 650 + 90 * (i % 5), .09, .09)
for (a, b, fn, *_r) in SHOTS[:0]:
    if False:
        tt = a
        while tt < b: bpm = lerp(70, 115, ease((tt - a) / (b - a) * 1.4)); thump(tt); thump(tt + .22, .3); tt += 60 / bpm
mix = mix / max(1, np.abs(mix).max() / 0.95)
sf.write('/tmp/tcs_a.wav', mix.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/tcs_v.mp4', '-i', '/tmp/tcs_a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
print('OUT', OUT, round(TOTAL, 2), len(SHOTS), 'shots'); print('LINES', [round(s_[0], 2) for i, s_ in enumerate(SHOTS) if i and SHOTS[i - 1][7] != s_[7]])
