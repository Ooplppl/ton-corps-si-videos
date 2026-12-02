"""Cut-out puppet demo on the real voice of tcs05 (lines 0-4): one gesture per idea, alternating character shots and
illustration shots, expressions + lip sync, feet planted, auto framing that keeps head and hands inside the frame."""
import sys, math, json, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/tcs'); sys.path.insert(0, '/tmp/pp')
from puppet import *; from spec_tt import *
from PIL import Image, ImageDraw, ImageFilter
R = '/home/claude/ton-corps-si-videos/images/'
def spring(x, k=7, d=4.5): x = max(x, 0); return 1 - math.exp(-d * x) * math.cos(k * x)
L = build_layers(Image.open('/tmp/mt/tt_rig.png'), SPEC); P = Puppet(L, SPEC, EYES); FC = Face(L['head'], FACE)
WJ = json.load(open('/tmp/pp/words.json')); WORDS = WJ['words']; T = WJ['T'] + .4
def w(word, k=0):
    hits = [x for x in WORDS if x[1].lower().strip(".,?!'").startswith(word.lower())]; return hits[k][2]
HAND = {k: make_hand(R + f'tcstest/hand_{k}.jpg', P, s) for k, s in [('five', 'r'), ('point', 'r'), ('two', 'r')]}
HANDL = {k: make_hand(R + f'tcstest/hand_{k}.jpg', P, 'l') for k in ('five', 'point')}
def cutout(path, h):
    im = np.array(Image.open(path).convert('RGB')).astype(int); g = (im[..., 1] - np.maximum(im[..., 0], im[..., 2]) > 40).astype(np.uint8)
    ff = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
    for p in [(0, 0), (g.shape[1] - 1, 0), (0, g.shape[0] - 1), (g.shape[1] - 1, g.shape[0] - 1)]: cv2.floodFill(g, ff, p, 2)
    a = np.where(g == 2, 0, 255).astype(np.uint8); o = Image.fromarray(np.dstack([im.astype(np.uint8), a])); o = o.crop(o.getbbox())
    return o.resize((max(1, int(o.width * h / o.height)), h), Image.LANCZOS)
loupe = cutout(R + 'tcstest/loupe.jpg', 150)
# loupe prop on the right hand: handle in the palm, lens beyond the fingers (rest coords, follows the hand)
wr = np.array(P.J['r_wri']); el = np.array(P.J['r_elb']); dd = (wr - el) / np.linalg.norm(wr - el)
lp = loupe.rotate(-math.degrees(math.atan2(dd[0], -dd[1])) + 45, expand=True, resample=Image.BICUBIC)
c = wr + dd * 95; LOUPE = (bleed(np.array(lp)), (int(c[0] - lp.width / 2), int(c[1] - lp.height / 2)))
nerve = cutout(R + 'tcs05/nerve.jpg', 1500); vessels = cutout(R + 'tcs05/vessels.jpg', 900); balloon = cutout(R + 'tcs05/balloon.jpg', 520)
bath = Image.open(R + 'tcstest/bathroom.jpg').convert('RGB'); nerves_bg = Image.open(R + 'tcs05/bg_nerves.jpg').convert('RGB')

REST = {'l_up': 18, 'r_up': -18, 'l_lo': 12, 'r_lo': -12}
tr = Track(REST); EMOS = []; SW = []; PROPS = []
def emo(t0, t1, e): EMOS.append((t0, t1, e))
def swap(t0, t1, piece, lay): SW.append((t0, t1, piece, lay))
def bounce(t, depth=14):  # small knee bounce on a strong gesture
    tr.at(t, {}, 'inout'); tr.at(t + .12, {'ry': depth}, 'inout'); tr.at(t + .34, {'ry': 0}, 'inout')

# A "Pourquoi tes doigts fripent dans l'eau ?" -> looks at his raised left hand (open palm), curious
a, r = pose_at(P, tr, 0)
tA = w('pourquoi')
tr.gesture(0, .4, {'l_up': 5, 'l_lo': -125, 'head': -12, 'torso': 3}, 'cubic', hold=.7, on=w('doigts')); swap(tr.peak - .4, tr.end + .2, 'l_hand', HANDL['five'])
emo(0, 2.0, 'curious'); bounce(w('frippent'))
# B "On croit que la peau gonfle ... Faux." -> shrug (worried) then finger wag + head shake (angry), bounce
tr.gesture(0, .3, {'l_up': 10, 'r_up': -10, 'l_lo': 95, 'r_lo': -95, 'head': 8, 'torso': 0}, 'cubic', hold=.5, on=w('croit') + .1)
emo(2.0, 4.6, 'worried')
tF = w('faux')
tr.gesture(0, .3, {'r_up': -105, 'r_lo': -95, 'head': 0, 'l_up': 18, 'l_lo': 12}, 'cubic', on=tF); print('faux peak', round(tr.peak,2), 'word', tF); swap(tr.peak - .3, tF + 1.1, 'r_hand', HAND['point'])
for i in range(3): tr.at(tF + .1 + .26 * i, {'r_hand': 11, 'head': 6}).at(tF + .23 + .26 * i, {'r_hand': -11, 'head': -6})
tr.at(tF + .85, {'r_hand': 0, 'head': 0}); emo(4.6, 5.8, 'angry'); bounce(tF)
tr.gesture(tF + .95, .35, REST, 'cubic')
# C (illustration) "Le vrai responsable..." -> the nerve on the nerve-network plate
# D "...système nerveux." -> startle: anticipation crouch, hop, hands up, surprised
tN = w('nerveux')
tr.gesture(tN - .55, .2, {'l_up': 60, 'r_up': -60, 'ry': 22}, 'inout', antic=0)
tr.at(tN + .1, {'ry': -55, 'lfy': -45, 'rfy': -45, 'l_up': 100, 'r_up': -100, 'l_lo': 40, 'r_lo': -40, 'torso': -2}, 'inout')
tr.at(tN + .45, {'ry': 26, 'lfy': 0, 'rfy': 0, 'l_up': 70, 'r_up': -70, 'l_lo': 60, 'r_lo': -60}, 'inout')
tr.at(tN + .9, {'ry': 0, **REST}, 'inout'); emo(tN - .4, tN + 1.1, 'surprised')
swap(tN - .1, tN + .8, 'l_hand', HANDL['five']); swap(tN - .1, tN + .8, 'r_hand', HAND['five'])
# E "Après environ 5 minutes" -> counts: shows five fingers ; "tes nerfs envoient un ordre" -> touches his own forearm
t5 = w('5')
tr.gesture(0, .35, {'r_up': -100, 'r_lo': -55, 'head': -6}, 'cubic', hold=.6, on=t5); swap(tr.peak - .3, tr.end + .15, 'r_hand', HAND['five'])
emo(9.6, 11.6, 'happy')
tr.gesture(tr.end, .3, REST, 'cubic')
tE = w('envoie')
a, r = pose_at(P, tr, tE); G = P.fk(a, r); tgt = P.point(G, 'head', (345, 75))       # taps his temple: the order comes from the brain
a2 = dict(a); P.arm_ik(a2, r, 'r', tgt + np.array([25, 30]))
tr.gesture(0, .35, {'r_up': a2['r_up'], 'r_lo': a2['r_lo'], 'head': -8, 'torso': 2}, 'cubic', hold=.6, on=tE); emo(11.6, 13.0, 'curious')
swap(tE - .2, tr.end + .1, 'r_hand', HAND['point'])
tr.gesture(tr.end, .3, {**REST, 'head': 0, 'torso': 0}, 'cubic')
# F (illustration + hero small) "Rétrécissez !" -> vessels squeeze, hero orders it with an extended pointing arm, angry
tR = w('rétréciss')
tr.gesture(0, .3, {'r_up': -75, 'r_lo': -10, 'torso': -4, 'head': -5}, 'cubic', hold=.8, on=tR); swap(tr.peak - .3, tr.end, 'r_hand', HAND['point'])
emo(13.0, 15.6, 'angry'); bounce(tR, 18)
tr.gesture(tr.end, .3, {**REST, 'torso': 0, 'head': 0}, 'cubic')
# G "Le bout de tes doigts perd un peu de volume, mais la peau ne rétrécit pas" -> magnifier over his left fingertips
tG = w('bout')
tr.gesture(0, .4, {'l_up': -5, 'l_lo': -120, 'head': 10}, 'cubic', on=tG + .2); swap(tr.peak - .3, w('pas') + .4, 'l_hand', HANDL['five'])
a, r = pose_at(P, tr, tG + .5); G = P.fk(a, r); tip = P.point(G, 'l_hand', (40, 470))
print('left fingertips at', tip)
a2 = dict(a); P.arm_ik(a2, r, 'r', tip + np.array([70, 40])); print('loupe arm', round(a2['r_up']), round(a2['r_lo']))
tr.gesture(0, .4, {'r_up': a2['r_up'], 'r_lo': a2['r_lo']}, 'cubic', hold=2.2, on=tG + .7)
LOUPE_T = (tr.peak - .5, w('pas') + .3); emo(15.6, 18.4, 'curious'); emo(18.4, 19.9, 'worried')
for i in range(2): tr.at(w('pas') - .2 + .2 * i, {'head': -10}).at(w('pas') - .1 + .2 * i, {'head': 4})
tr.gesture(w('pas') + .35, .4, {**REST, 'head': 0}, 'cubic')
# H "Elle se plisse, comme un ballon qui se dégonfle." -> points at the balloon next to him, happy
tB = w('comme')
tr.gesture(0, .35, {'r_up': -70, 'r_lo': -20, 'head': -10, 'torso': -3}, 'cubic', hold=1.0, on=tB + .2); swap(tB - .2, tr.end, 'r_hand', HAND['point'])
emo(19.9, T, 'happy')
tr.gesture(tr.end, .35, {**REST, 'head': 0, 'torso': 0}, 'cubic')

SHOTS = [(0, 2.05, 'char', 'medium'), (2.05, 5.9, 'char', 'wide'), (5.9, tN - .45, 'nerve', None), (tN - .45, 9.55, 'char', 'close'),
         (9.55, 13.0, 'char', 'medium'), (13.0, 15.6, 'vessels', None), (15.6, 19.85, 'char', 'close'), (19.85, T, 'balloon', 'medium')]
OW, OH = 540, 960; SP = 1.45; PX0, PY0 = 255 - 360 * SP, 905 - 1075 * SP; FLOOR = 905
CAM = {'wide': (.58, 266, 420), 'medium': (.95, 255, 470), 'close': (1.5, 255, 250)}
BL = blink_times(T, 7)
# voice envelope for lip sync
pcm = []
for f, t0 in WJ['files']:
    a_ = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', '0', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-']), np.float32); pcm.append((t0, a_))
ENV = np.zeros(int(T * 30) + 10)
for t0, a_ in pcm:
    for i in range(len(a_) // 533):
        k = int(t0 * 30) + i
        if k < len(ENV): ENV[k] = np.sqrt(np.mean(a_[i * 533:(i + 1) * 533] ** 2))
ENV = np.convolve(ENV / (ENV.max() + 1e-9), np.ones(3) / 3, 'same')

def state(t):
    a, r = pose_at(P, tr, t, knees=4.0, sway=7.0); sw = {p: lay for t0, t1, p, lay in SW if t0 <= t < t1}
    e = next((x[2] for x in EMOS if x[0] <= t < x[1]), 'neutral')
    props = [('r_hand', LOUPE)] if LOUPE_T[0] <= t < LOUPE_T[1] else []
    return a, r, sw, e, props

def key_points(a, r):   # head top/sides + both hands (fingertips) in world coords
    G = P.fk(a, r); pts = [P.point(G, 'head', p) for p in [(255, 0), (175, 90), (335, 90), (255, 200)]]
    for s, tip in (('l', (15, 500)), ('r', (501, 500))):
        pts += [P.point(G, s + '_hand', tip), P.point(G, s + '_hand', P.J[s + '_wri']), P.point(G, s + '_lo', P.J[s + '_elb'])]
    return np.array(pts)

def cam_for(t):
    sh = next(s for s in SHOTS if s[0] <= t < s[1]) if t < SHOTS[-1][1] else SHOTS[-1]
    z, cx, cy = CAM[sh[3] or 'medium']; u = (t - sh[0]) / max(sh[1] - sh[0], .1); z *= 1 + .05 * ease(u)
    return sh, z, cx, cy

# ---- auto framing: zoom out / shift so that head and hands keep a 7 % safety margin, smoothed over time
N = int(T * 30); ZS = np.zeros(N); CX = np.zeros(N); CY = np.zeros(N)
for i in range(N):
    t = i / 30; sh, z, cx, cy = cam_for(t)
    if sh[2] == 'char':
        a, r, *_ = state(t); kp = key_points(a, r); m = .07
        for _ in range(12):
            sx = OW / 2 + (kp[:, 0] - cx) * z; sy = OH * .55 + (kp[:, 1] - cy) * z
            ok = (sx.min() >= OW * m) & (sx.max() <= OW * (1 - m)) & (sy.min() >= OH * m) & (sy.max() <= OH * (1 - m))
            if ok: break
            bw = (kp[:, 0].max() - kp[:, 0].min()); bh = (kp[:, 1].max() - kp[:, 1].min())
            z = min(z, OW * (1 - 2 * m) / max(bw, 1), OH * (1 - 2 * m) / max(bh, 1)); cx = (kp[:, 0].max() + kp[:, 0].min()) / 2 * .6 + cx * .4
            cy_need = (kp[:, 1].min() - OH * m / z) + OH * .55 / z
            cy = min(cy, cy_need) if sy.min() < OH * m else cy
    ZS[i], CX[i], CY[i] = z, cx, cy
for i in range(N):   # within a shot: min zoom over +-0.5 s, then smooth centre
    sh = cam_for(i / 30)[0]; lo, hi = max(0, i - 15), min(N, i + 16)
    idx = [j for j in range(lo, hi) if cam_for(j / 30)[0] == sh]; ZS[i] = min(ZS[idx]); CX[i] = np.mean(CX[idx]); CY[i] = np.mean(CY[idx])

def render_char(f, t, z, cx, cy, scale_hero=1.0, at=None):
    a, r, sw, e, props = state(t)
    talk = float(ENV[min(int(t * 30), len(ENV) - 1)]); bl = 1.0 if any(0 <= t - b < .1 for b in BL) else 0.0
    head = FC.draw(e, talk * .9, bl)
    im, pad, G = P.render(a, r, swap=sw, props=props, head_tex=head)
    def w2s(p): return (OW / 2 + (p[0] - cx) * z, OH * .55 + (p[1] - cy) * z) if at is None else (at[0] + (p[0] - 255) * z, at[1] + (p[1] - FLOOR) * z)
    fe = feet_world(P, a, r); fx = (fe[0][0] + fe[1][0]) / 2; spread = abs(fe[1][0] - fe[0][0]) + 150
    lift = max(0.0, FLOOR - max(fe[0][1], fe[1][1]) - 5)   # shadow stays on the floor, right under the feet, shrinks in the air
    k = max(.45, 1 - lift / 120); p = w2s((fx, FLOOR + 4)); sd = Image.new('RGBA', f.size, (0, 0, 0, 0))
    ImageDraw.Draw(sd).ellipse((p[0] - spread / 2 * z * k, p[1] - 14 * z * k, p[0] + spread / 2 * z * k, p[1] + 14 * z * k), fill=(10, 20, 40, 95))
    f.alpha_composite(sd.filter(ImageFilter.GaussianBlur(3)))
    im = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR); p0 = w2s((-pad, -pad))
    f.alpha_composite(im, (int(p0[0]), int(p0[1])))
    return a, r

def plate_in_world(img, z, cx, cy, sp, px0, py0):
    def w2s(p): return (OW / 2 + (p[0] - cx) * z, OH * .55 + (p[1] - cy) * z)
    p0 = w2s((px0, py0)); bg = img.resize((int(img.width * sp * z), int(img.height * sp * z)), Image.BILINEAR)
    f = Image.new('RGBA', (OW, OH), (20, 60, 70, 255)); f.paste(bg, (int(p0[0]), int(p0[1]))); return f

def frame(i):
    t = i / 30; sh = cam_for(t)[0]; kind = sh[2]; u = (t - sh[0]) / max(sh[1] - sh[0], .1)
    if kind == 'char':
        z, cx, cy = ZS[i], CX[i], CY[i]; f = plate_in_world(bath, z, cx, cy, SP, PX0, PY0); render_char(f, t, z, cx, cy)
    elif kind == 'nerve':     # illustration: nerve network plate, the nerve character pops in and pulses
        f = nerves_bg.resize((int(OW * 1.1), int(OH * 1.1))).crop((int(OW * .05 * (1 - u)), 0, int(OW * .05 * (1 - u)) + OW, OH)).convert('RGBA')
        s = spring(u * 3.2) * (1 + .04 * math.sin(t * 9)); n2 = nerve.resize((max(1, int(nerve.width * s * .55)), max(1, int(nerve.height * s * .55))))
        f.alpha_composite(n2, (int(OW / 2 - n2.width / 2), int(OH * .52 - n2.height / 2)))
    elif kind == 'vessels':   # illustration: vessels squeeze on "rétrécissez", hero small at the bottom giving the order
        f = Image.new('RGBA', (OW, OH), (243, 160, 122, 255)); d = ImageDraw.Draw(f)
        for k_ in range(9): d.ellipse((60 * k_ - 40, 80 + 90 * (k_ % 3), 60 * k_ + 60, 160 + 90 * (k_ % 3)), fill=(236, 140, 104, 255))
        sq = 1 - .45 * ease((t - (tR - .1)) / .5) if t > tR - .1 else 1.0
        v2 = vessels.resize((max(1, int(vessels.width * .62 * sq)), int(vessels.height * .62)))
        f.alpha_composite(v2, (int(OW * .6 - v2.width / 2), int(OH * .1)))
        render_char(f, t, .42, 0, 0, at=(OW * .27, OH * .97))
    else:                     # balloon in the bathroom, hero points at it
        z, cx, cy = .62, 380, 430; f = plate_in_world(bath, z, cx, cy, SP, PX0, PY0)
        dg = 1 - .35 * ease((t - (w('dégonfle') - .2)) / .8) if t > w('dégonfle') - .2 else 1.0
        b2 = balloon.resize((max(1, int(balloon.width * z * dg)), max(1, int(balloon.height * z * (.6 + .4 * dg)))))
        bx = OW / 2 + (690 - cx) * z + 3 * math.sin(t * 7); by = OH * .55 + (720 - cy) * z
        f.alpha_composite(b2, (int(bx - b2.width / 2), int(by - b2.height)))
        render_char(f, t, z, cx, cy)
    return f

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    # checks: angle jumps, and head/hand margin in character shots
    prev = None; jumps = []
    for i in range(N):
        a, r, *_ = state(i / 30)
        if prev is not None:
            j = max(abs(wrap(a[k] - prev[k])) for k in a)
            if j > 25: jumps.append((round(i / 30, 2), round(j)))
        prev = a
    print('jumps >25:', jumps)
    if mode == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = []
        for t in ts: tiles.append(frame(int(t * 30)).convert('RGB').resize((270, 480)))
        sh = Image.new('RGB', (270 * len(tiles), 480))
        for k, tl in enumerate(tiles): sh.paste(tl, (270 * k, 0))
        sh.save('/tmp/pp/sheet2.jpg', quality=85); print('sheet ok')
    else:
        vw = cv2.VideoWriter('/tmp/pp/demo2_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 30, (OW, OH))
        for i in range(N): vw.write(cv2.cvtColor(np.array(frame(i).convert('RGB')), cv2.COLOR_RGB2BGR))
        vw.release(); print('video ok')
