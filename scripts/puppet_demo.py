import sys, math, numpy as np, cv2, time
sys.path.insert(0, '/home/claude/tcs'); sys.path.insert(0, '/tmp/pp')
from puppet import *; from spec_tt import *
from PIL import Image, ImageDraw
L = build_layers(Image.open('/tmp/mt/tt_rig.png'), SPEC); P = Puppet(L, SPEC, EYES)
REST = {'l_up': 18, 'r_up': -18, 'l_lo': 10, 'r_lo': -10}
tr = Track(REST); c = 0.0
# --- S1 (0-3.4): walks in from the left (real steps: feet lift and land), stops, weight on one leg
stride = 80; tr.at(0, {'rx': -640, 'lfx': -640, 'rfx': -640})
x = -640; k = 0
while x < 0:
    s = 'l' if k % 2 == 0 else 'r'; x2 = min(0, x + stride); t0 = .36 * k
    tr.at(t0 + .18, {s + 'fy': -38, s + 'fx': (x + x2) / 2 + 20, 'rx': (x + x2) / 2, 'l_up': 18 + (14 if s == 'r' else -6), 'r_up': -18 + (-14 if s == 'l' else 6)}, 'inout')
    tr.at(t0 + .36, {s + 'fy': 0, s + 'fx': x2 + 40 if x2 < 0 else 0, 'rx': x2}, 'inout'); x = x2; k += 1
c = .36 * k + .1; tr.at(c, {'lfx': 0, 'rfx': 0, 'rx': 0, 'l_up': 18, 'r_up': -18}, 'inout')
tr.gesture(c + .2, .5, {'rx': 22, 'pelvis': -4, 'torso': 3, 'head': -5}, 'inout', antic=0, hold=.5); c = tr.end   # weight on the right leg
# --- S2: waves at the camera, then points at the clock (IK, elbow bend fixed)
tr.gesture(c, .45, {'r_up': -128, 'r_lo': -35, 'head': 6, 'rx': 0, 'pelvis': 0, 'torso': 0}, 'back'); c = tr.end + .05
T_WAVE = c + .16
for i in range(3): tr.at(c + .16, {'r_lo': -10}).at(c + .32, {'r_lo': -50}); c += .32
tr.gesture(c + .1, .35, REST, 'cubic', hold=.2); c = tr.end
a, r = pose_at(P, tr, c); P.arm_ik(a, r, 'r', (760, 360))
tr.gesture(c, .35, {'r_up': a['r_up'], 'r_lo': a['r_lo'], 'head': -12, 'torso': -4}, 'back', hold=.7); c = tr.end; T_POINT = c - .3
tr.gesture(c, .35, {**REST, 'head': 0, 'torso': 0}, 'cubic'); c = tr.end + .2
# --- S3 (close-up): scratches his head, hand at the SIDE of the head, arm drawn in front
S3a = c
a, r = pose_at(P, tr, c); P.arm_ik(a, r, 'l', (178, 40))
tr.gesture(c, .4, {'l_up': a['l_up'], 'l_lo': a['l_lo'], 'head': 9, 'l_hand': 15}, 'back'); c = tr.end; lo = a['l_lo']
T_SCR = c + .12
for i in range(3): tr.at(c + .12, {'l_lo': lo - 10, 'l_hand': 30}).at(c + .24, {'l_lo': lo, 'l_hand': 10}); c += .24
tr.gesture(c + .1, .35, {**REST, 'head': 0, 'l_hand': 0}, 'cubic', hold=.3); c = tr.end
S3 = (S3a, c)
# --- S4: the clock rings -> startle: anticipation crouch, jump (feet leave the floor), land, settle, shrug
t_ring = c
tr.gesture(c, .2, {'ry': 30, 'torso': 4}, 'inout', antic=0); c = tr.end
tr.at(c + .42, {'ry': -95, 'lfy': -70, 'rfy': -70, 'l_up': 132, 'r_up': -132, 'l_lo': 25, 'r_lo': -25, 'head': -8, 'torso': -3}, 'inout'); c += .42
T_JUMP = c + .1; tr.at(c + .2, {'ry': -100, 'lfy': -60, 'rfy': -60}, 'inout'); c += .2
tr.at(c + .42, {'ry': 38, 'lfy': 0, 'rfy': 0, 'l_up': 60, 'r_up': -60, 'torso': 5}, 'inout'); c += .42   # landing, knees absorb
tr.at(c + .45, {'ry': 0, **REST, 'torso': 0, 'head': 0}, 'inout'); c += .6
tr.gesture(c, .3, {'l_up': 12, 'r_up': -12, 'l_lo': 95, 'r_lo': -95, 'head': -10, 'ry': -8}, 'back', hold=.6); c = tr.end; T_SHRUG = c - .3
tr.gesture(c, .35, {**REST, 'head': 0, 'ry': 0}, 'cubic'); c = tr.end + .4
T = c
shots = [(0, 4.2, 'wide'), (4.2, S3[0], 'medium'), (S3[0], t_ring, 'close'), (t_ring, T, 'wide')]
# ---------------- checks + control sheet (6 frames with the largest gestures)
prev = None; bad = []; mot = []
for i in range(int(T * 30)):
    t = i / 30; a, r = pose_at(P, tr, t)
    if prev:
        j = max(abs(wrap(a[k] - prev[k])) for k in a)
        if j > 25: bad.append((round(t, 2), round(j)))
        mot.append((sum(abs(wrap(a[k] - prev[k])) for k in a) + abs(r[1] - pr[1]) * .3, t))
    prev, pr = a, r
print('jumps >25deg:', bad)
mot.sort(reverse=True); picks = []
for m, t in mot:
    if all(abs(t - p) > .5 for p in picks): picks.append(t)
    if len(picks) == 6: break
tiles = []
picks = [1.0, T_WAVE, T_POINT, T_SCR, T_JUMP, T_SHRUG]
for t in sorted(picks):
    a, r = pose_at(P, tr, t); im, pad, G = P.render(a, r); d = ImageDraw.Draw(im)
    for n, (par, pj) in TREE.items():
        if par: d.line([tuple(G[par][1] + pad), tuple(G[n][1] + pad)], fill=(255, 40, 40, 255), width=4)
        d.ellipse((G[n][1][0] + pad - 6, G[n][1][1] + pad - 6, G[n][1][0] + pad + 6, G[n][1][1] + pad + 6), fill=(255, 220, 0, 255))
    bg = Image.new('RGBA', im.size, (40, 25, 80, 255)); bg.alpha_composite(im); bg = bg.crop((100, 0, im.width - 100, im.height))
    ImageDraw.Draw(bg).text((10, 10), f't={t:.2f}s', fill=(255, 255, 255, 255)); tiles.append(bg.convert('RGB').resize((bg.width // 2, bg.height // 2)))
sh = Image.new('RGB', (sum(x.width for x in tiles), tiles[0].height)); x = 0
for tl in tiles: sh.paste(tl, (x, 0)); x += tl.width
sh.save('/tmp/pp/control.jpg', quality=85); print('T', round(T, 2), 'shots', [(round(a, 1), round(b, 1), n) for a, b, n in shots])
if '--render' not in sys.argv: sys.exit()
# ---------------- scene: room plate (parallax) + clock prop on the floor + camera per shot (wide / medium / close)
OW, OH = 540, 960
room = Image.open('/home/claude/ton-corps-si-videos/images/tcstest/room_empty.jpg').convert('RGB')
SP = 1.3; PX0, PY0 = 255 - 320 * SP, 905 - 1100 * SP           # plate placed in WORLD space: rug under the feet
def cut(path, h):
    im = np.array(Image.open(path).convert('RGB')).astype(int); g = (im[..., 1] - np.maximum(im[..., 0], im[..., 2]) > 40).astype(np.uint8)
    ff = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
    for p in [(0, 0), (g.shape[1] - 1, 0), (0, g.shape[0] - 1), (g.shape[1] - 1, g.shape[0] - 1)]: cv2.floodFill(g, ff, p, 2)
    a = np.where(g == 2, 0, 255).astype(np.uint8); o = Image.fromarray(np.dstack([im.astype(np.uint8), a])); o = o.crop(o.getbbox())
    return o.resize((int(o.width * h / o.height), h), Image.LANCZOS)
clock = cut('/home/claude/ton-corps-si-videos/images/tcs02/clock.jpg', 150); CLK = (723, 595)   # on the nightstand
CAM = {'wide': (.62, 317, 327), 'medium': (1.0, 450, 488), 'close': (1.6, 255, 300)}
bl = blink_times(T, 5)
vw = cv2.VideoWriter('/tmp/pp/demo.mp4', cv2.VideoWriter_fourcc(*'mp4v'), 30, (OW, OH))
for i in range(int(T * 30)):
    t = i / 30; sh = next(s for s in shots if s[0] <= t < s[1] + 1e-6) if t < shots[-1][1] else shots[-1]
    z, cx, cy = CAM[sh[2]]; u = (t - sh[0]) / max(sh[1] - sh[0], .1); z *= 1 + .06 * ease(u)        # slow dolly-in inside the shot
    def w2s(p): return (OW / 2 + (p[0] - cx) * z, OH * .55 + (p[1] - cy) * z)
    p0 = w2s((PX0, PY0)); bg = room.resize((int(room.width * SP * z), int(room.height * SP * z)), Image.BILINEAR)
    f = Image.new('RGBA', (OW, OH), (20, 10, 40, 255)); f.paste(bg, (int(p0[0]), int(p0[1])))
    # floor shadow + clock prop (shakes when it rings)
    sx = 6 * math.sin(t * 70) if t_ring <= t < t_ring + 1.2 else 0
    cl = clock.resize((int(clock.width * z), int(clock.height * z))); p = w2s((CLK[0] + sx, CLK[1]))
    f.alpha_composite(cl, (int(p[0] - cl.width / 2), int(p[1] - cl.height)))
    a, r = pose_at(P, tr, t); im, pad, G = P.render(a, r, blink=any(0 <= t - b < .12 for b in bl))
    sd = Image.new('RGBA', f.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sd); fp = w2s((255 + r[0], 905)); hgt = max(.4, 1 - max(0, -r[1]) / 160)
    ds.ellipse((fp[0] - 150 * z * hgt, fp[1] - 18 * z, fp[0] + 150 * z * hgt, fp[1] + 18 * z), fill=(10, 0, 30, 90)); f.alpha_composite(sd)
    im = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR); p0 = w2s((-pad, -pad))
    f.alpha_composite(im, (int(p0[0]), int(p0[1]))) if p0[0] > -im.width and p0[0] < OW else None
    vw.write(cv2.cvtColor(np.array(f.convert('RGB')), cv2.COLOR_RGB2BGR))
vw.release(); print('rendered')
