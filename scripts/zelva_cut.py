"""Montage de la vidéo test « style Zelva » : clips Wan (videos/hfk3/zv_NN.mp4, sinon l'image fixe), caméra qui ne s'arrête jamais
(chaîne de mouvements courts reliés par des panoramiques rapides), sous-titres jaunes de 1 à 4 mots, bruit de « whoosh » sur chaque panoramique.
Pas de voix pour ce test : chaque phrase dure le temps d'une lecture normale (~2,6 mots/s).
usage : python3 scripts/zelva_cut.py  -> /home/claude/out7/zv1.mp4"""
import json, math, os, re, subprocess, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
W, H, FPS = 1080, 1920, 30
FONT = R + 'scripts/fonts/baloo.ttf'
PLAN = json.load(open(R + 'plans/zelva_zv1.json'))
def ease(u): u = min(1, max(0, u)); return .5 - .5 * math.cos(math.pi * u)
# ---- timeline : une phrase = sa durée de lecture ; un plan sans phrase partage la phrase du plan précédent
segs = []
for s in PLAN:
    if s['say']: segs.append([s['say'], [s['n']]])
    else: segs[-1][1].append(s['n'])
SHOTS, CAPS, t = [], [], 0.25
for say, names in segs:
    words = say.split(); dur = max(2.2, len(words) / 2.6 + .35)
    # sous-titres : morceaux de 1 à 4 mots, coupés aux ponctuations
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or re.search(r'[.,:;!?»]$', w) or (len(cur) >= 3 and len(w) > 7): chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    tot = sum(len(' '.join(c)) for c in chunks); tc = t
    for c in chunks:
        d = (dur - .3) * len(' '.join(c)) / tot; CAPS.append((tc, tc + d, ' '.join(c).replace('«', '').replace('»', '').strip())); tc += d
    parts = [.62, .38] if len(names) == 2 else [1.0]
    for n, p in zip(names, parts): SHOTS.append([n, t, t + dur * p]); t += dur * p
T_END = t + .6; SHOTS[-1][2] = T_END
# ---- images et clips
def cover(img):
    h0, w0 = img.shape[:2]; s = max(W / w0, H / h0) * 1.22   # marge pour que la caméra puisse bouger
    return cv2.resize(img, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_AREA)
CL = {}
def frames(n):
    if n in CL: return CL[n]
    f = R + f'videos/hfk3/{n}.mp4'; fr = []
    if os.path.exists(f):
        cap = cv2.VideoCapture(f)
        while True:
            ok, x = cap.read()
            if not ok: break
            fr.append(cover(cv2.cvtColor(x, cv2.COLOR_BGR2RGB)))
    if not fr: fr = [cover(np.array(Image.open(R + f'images/tcszv/{n}.jpg').convert('RGB')))]
    if len(CL) > 2: CL.pop(next(iter(CL)))
    CL[n] = fr; return fr
# ---- caméra : 6 mouvements mesurés chez Zelva (travelling latéral 41 %, montée 20 %, poussée 16 %…), jamais deux fois le même d'affilée
MOVES = [('track_r', (-90, 0, 1.00), (90, 0, 1.04)), ('push', (0, 0, 1.00), (0, -20, 1.16)), ('crane', (0, 110, 1.02), (0, -110, 1.02)),
         ('track_l', (90, 0, 1.03), (-90, 0, 1.00)), ('push_fast', (0, 0, 1.0), (0, 0, 1.25)), ('tilt_down', (0, -100, 1.02), (0, 80, 1.05))]
KEYW = {'track from left to right': 0, 'tracks from left to right': 0, 'push-in': 1, 'cranes up': 2, 'crane up': 2, 'right to left': 3, 'fast push': 4, 'quick push': 4, 'tilt': 5, 'cranes down': 5}
H3 = json.load(open(R + 'prompts/hfk3.json'))['videos']
def move_of(i, n):
    p = H3.get(n, {}).get('prompt', '').lower()
    for k, m in KEYW.items():
        if k in p: return MOVES[m]
    return MOVES[i % len(MOVES)]
def cam(src, dx, dy, z):
    h0, w0 = src.shape[:2]; M = cv2.getRotationMatrix2D((w0 / 2, h0 / 2), 0, z); M[0, 2] += (W - w0) / 2 + dx; M[1, 2] += (H - h0) / 2 + dy
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def shot_frame(i, t):
    n, a, b = SHOTS[i]; fr = frames(n); d = b - a; u = (t - a) / d
    # le clip Wan est lu assez vite (le 14B rapide bouge au ralenti) : 16 i/s d'origine -> ~24 i/s, aller-retour s'il est trop court
    k = (t - a) * 24; L = len(fr); k = k % (2 * L - 2) if L > 1 else 0; k = k if k < L else 2 * L - 2 - k
    src = fr[int(min(L - 1, k))]
    # deux mouvements par plan s'il dure plus de 3 s (Zelva : mouvements de 0,5 à 2 s, enchaînés)
    m1 = move_of(i, n); m2 = MOVES[(MOVES.index(m1) + 2) % len(MOVES)]
    if d > 3.0 and u > .55: m, uu = m2, (u - .55) / .45
    else: m, uu = m1, (u / .55 if d > 3.0 else u)
    (x0, y0, z0), (x1, y1, z1) = m[1], m[2]; e = ease(uu)
    return cam(src, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, z0 + (z1 - z0) * e)
WHIP = .14
def frame(t):
    i = max(j for j, s in enumerate(SHOTS) if s[1] <= t or j == 0)
    f = shot_frame(i, t)
    # panoramique rapide flou entre deux plans (cache la coupe)
    for j in (i, i + 1):
        if 0 < j < len(SHOTS):
            c = SHOTS[j][1]; v = (t - c) / WHIP
            if -1 < v < 1:
                sgn = 1 if j % 2 else -1; off = int(sgn * W * .5 * (1 - abs(v)) * (1 if v < 0 else -1))
                f = cv2.blur(np.roll(f, off, axis=1), (61, 1))
    return f
def caption(img, t):
    cur = [c for c in CAPS if c[0] <= t < c[1]]
    if not cur: return img
    a, b, txt = cur[0]; k = min(1, (t - a) / .09); size = int(86 * (.85 + .15 * k))
    im = Image.fromarray(img); d = ImageDraw.Draw(im); ft = ImageFont.truetype(FONT, size)
    lines, line = [], ''
    for w in txt.split():
        if d.textlength((line + ' ' + w).strip(), font=ft) > W * .82 and line: lines.append(line); line = w
        else: line = (line + ' ' + w).strip()
    lines.append(line); y = H * .70
    for ln in lines:
        tw = d.textlength(ln, font=ft); d.text(((W - tw) / 2, y), ln, font=ft, fill=(255, 214, 10), stroke_width=9, stroke_fill=(15, 10, 25)); y += size * 1.1
    return np.array(im)
# ---- rendu
os.makedirs('/home/claude/out7', exist_ok=True); tmp = '/home/claude/out7/zv1_v.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
for fi in range(int(T_END * FPS)):
    t = fi / FPS; p.stdin.write(caption(frame(t), t).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
# ---- son : un « whoosh » (bruit filtré qui monte puis descend) sur chaque panoramique, rien d'autre (test sans voix ni musique)
SR = 44100; au = np.zeros(int(T_END * SR) + SR, np.float32); rng = np.random.default_rng(1)
for j in range(1, len(SHOTS)):
    c = SHOTS[j][1]; n = int(.38 * SR); x = rng.standard_normal(n).astype(np.float32)
    env = np.sin(np.linspace(0, math.pi, n)) ** 2; k = 40 + int(30 * math.sin(j)); x = np.convolve(x, np.ones(k) / k, 'same') * env * .5
    s0 = max(0, int((c - .2) * SR)); au[s0:s0 + n] += x[:len(au) - s0]
au = np.clip(au, -1, 1); wv = '/home/claude/out7/zv1_a.wav'
with wave.open(wv, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((au * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', wv, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-shortest', '/home/claude/out7/zv1.mp4'], check=True)
print('video ok /home/claude/out7/zv1.mp4', round(T_END, 1), 's,', len(SHOTS), 'plans')
