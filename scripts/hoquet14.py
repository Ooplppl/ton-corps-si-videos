"""Méthode v2 - hoquet, first ~14.5 s, version 3 (feedback 18:59): hero fully vector (vhero.py), real torso silhouette,
thin ribs behind the lungs, no stomach, contrasted label, ground under the hero, reading pauses (only idle animation)
after « diaphragme » and after the HIC (silence inserted in the voice)."""
import sys, math, json, subprocess, numpy as np, cv2, cairo
sys.path.insert(0, '/home/claude/tcs')
from vhero import VHero, REST as VREST, COL as VCOL
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30; MARGIN = .07
FONT = '/root/.fonts/baloo.ttf'
def F(s): return ImageFont.truetype(FONT, max(1, int(s)))
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
C = {k: hx(v) for k, v in dict(night='#0F071E', indigo='#1E0B46', violet='#381787', vviolet='#653BD6', sky='#45C0EF', cyan='#A6EFF0',
     orange='#F59E20', yellow='#F7E477', salmon='#F39C97', red='#CF4949', green='#54B55D', magenta='#E15FC3', white='#E7E7F5',
     dorange='#C9740E', dsalmon='#D9767F', pink='#F38FB8', beige='#EFC3AC', dbeige='#D39C86', body='#2A1468', body2='#331A7C',
     rib='#8E76F0', slate='#494D7C', dslate='#2E2F5A').items()}
def clamp01(x): return max(0.0, min(1.0, x))
def back_out(u, s=1.7): u = clamp01(u); u -= 1; return u * u * ((s + 1) * u + s) + 1
def pop(t, t0, n=9): return 0.0 if t < t0 else back_out((t - t0) * FPS / n)
def sine_io(u): u = clamp01(u); return .5 - .5 * math.cos(math.pi * u)

# ---------------------------------------------------------------- voice with inserted reading pauses
WJ = json.load(open('/tmp/pp/words6.json')); LINES = json.load(open('/home/claude/ton-corps-si-videos/voice_jobs/tcs06.json'))['lines']
WORDS = []
for li in range(3):
    toks = [x for x in WJ['words'] if x[0] == li]; sw = LINES[li].replace('…', ' ').split()
    lens = np.cumsum([0] + [len(x) + 1 for x in sw]); tl = np.cumsum([0] + [len(x[1]) + 1 for x in toks])
    for k, w_ in enumerate(sw):
        f = lens[k] / lens[-1] * tl[-1]; j = min(len(toks) - 1, int(np.searchsorted(tl, f, 'right') - 1))
        WORDS.append([li, w_, toks[j][2] + (f - tl[j]) / max(1, tl[j + 1] - tl[j]) * (toks[j][3] - toks[j][2])])
def w(word, k=0): return [x for x in WORDS if x[1].lower().strip('.,?!:;\'').startswith(word.lower())][k][2]
INS = [(w("c'est") - .06, .75)]            # silence after « diaphragme. »
for t_ins, g in INS:
    for x in WORDS:
        if x[2] >= t_ins: x[2] += g
T_COUP = w('coup'); T_END = T_COUP + 1.45      # pause after the HIC
T_HOOK = 2.45; T_CLOSE = w('parfois') - .2; T_CONTR = w('contracte')
LUNG_T = w('poumons') - .05; DOME_T = w('dôme') - .05; EYES_T = w('diaphragme')

# ---------------------------------------------------------------- hero animation: channels, key poses, timing rules
V = VHero()
POSE = {
    'rest':      dict(l_a=12, l_b=-10, r_a=10, r_b=6, lean=0, tw=0, head=0, shl=0, shr=0, ry=0),
    'chest':     dict(l_a=10, l_b=-8, r_a=22, r_b=-118, lean=-2, head=-4, shr=6),
    'belly':     dict(l_a=16, l_b=-104, r_a=34, r_b=-82, lean=4, head=8, tw=.2),
    'dome':      dict(l_a=30, l_b=-80, r_a=118, r_b=-36, lean=-4, head=-8, tw=-.2, shr=10),
    'point':     dict(l_a=84, l_b=4, r_a=34, r_b=-82, lean=-6, head=-8, tw=-.6, shl=8),
    'breath':    dict(l_a=14, l_b=-12, r_a=20, r_b=-120, lean=-5, head=-10, shl=18, shr=22, ry=-8),
    'attention': dict(l_a=34, l_b=-82, r_a=60, r_b=96, lean=3, head=4, tw=.2),
    'worried':   dict(l_a=16, l_b=-108, r_a=14, r_b=-4, lean=5, head=10, shl=10, shr=12),
    'flex':      dict(l_a=78, l_b=96, r_a=30, r_b=-80, lean=-3, head=-6, tw=-.3, shl=12),
    'shrug':     dict(l_a=30, l_b=70, r_a=34, r_b=60, lean=2, head=8, shl=22, shr=24),
    'startle':   dict(l_a=126, l_b=30, r_a=26, r_b=-70, lean=-6, head=-12, shl=26, shr=22, ry=-38),
}
HANDS = {'rest': ('open', 'open'), 'chest': ('open', 'belly'), 'belly': ('belly', 'hip'), 'dome': ('hip', 'open'), 'point': ('point', 'hip'),
         'breath': ('open', 'belly'), 'flex': ('fist', 'hip'), 'shrug': ('open', 'open'), 'attention': ('hip', 'point'), 'worried': ('belly', 'open'), 'startle': ('open', 'fist')}
KEYS = []   # (t_start, t_arrive, pose_name) ; fast move 6 frames, back.out overshoot, then a moving hold
def key(name, on, move=6): KEYS.append((on - move / FPS, on, name))
FACE = []   # (t, emotion)
key('chest', .55); key('chest', 1.25); FACE += [(0, 'neutral'), (w('hoquet') - .05, 'surprised'), (2.2, 'neutral')]
key('belly', w('poumons')); key('flex', w('muscle')); key('dome', w('dôme')); FACE += [(w('dôme') - .1, 'curious')]
key('point', w('diaphragme')); FACE += [(w('diaphragme') - .1, 'neutral')]
key('breath', w('respirer')); FACE += [(w('respirer') - .1, 'happy')]
key('rest', w('respirer') + 1.1, 10)
key('attention', w('parfois')); FACE += [(w('parfois') - .1, 'neutral')]
key('worried', T_CONTR); key('shrug', w('seul')); FACE += [(T_CONTR - .1, 'worried')]
key('startle', T_COUP, 4); FACE += [(T_COUP - .05, 'surprised')]
key('rest', T_COUP + .55, 9); FACE += [(T_COUP + .9, 'neutral')]
JOLTS = [(.62, .5), (w('hoquet'), 1.0)]           # hiccup jolts in the hook (shoulders up + squash)
EMO = {'neutral': dict(brow_up=0, brow_tilt=0, eye_open=1.0, mouth='neutral'), 'surprised': dict(brow_up=8, brow_tilt=0, eye_open=1.18, mouth='o'),
       'curious': dict(brow_up=3, brow_tilt=-1, eye_open=1.0, mouth='neutral'), 'happy': dict(brow_up=2, brow_tilt=0, eye_open=.8, mouth='smile'),
       'worried': dict(brow_up=4, brow_tilt=4, eye_open=1.0, mouth='worried')}
BLINKS = list(np.cumsum(np.random.RandomState(4).uniform(2, 4.5, 12)))

def pose_at(t):
    """key poses: 6-frame move with back.out landing ON the word ; hold = moving hold (micro motion) ; idle breathing/sway"""
    cur = {**VREST, **POSE['rest']}; prev = dict(cur)
    for t0, t1, name in KEYS:
        if t < t0: break
        tgt = {**cur, **POSE[name]}
        if t >= t1 + .45: prev, cur = tgt, tgt; continue
        u = (t - t0) / (t1 - t0)
        k = back_out(u * .62, 1.4) if u < 1.6 else 1.0
        cur = {c: cur[c] + (tgt[c] - cur[c]) * min(k, 1.12) for c in cur}
        break
    p = dict(cur); hands = ('open', 'open')
    for t0, t1, name in KEYS:
        if t >= t0 + (t1 - t0) * .5: hands = HANDS[name]
    br = math.sin(2 * math.pi * t / 3.4)
    p['lean'] += .8 * br; p['shl'] += 2 * (br + 1); p['shr'] += 2 * (br + 1); p['head'] += 1.5 * math.sin(t * 1.3)
    for c, ph in (('l_a', 0), ('r_a', 1.3), ('l_b', 2.1), ('r_b', .7)): p[c] += 1.6 * math.sin(t * 2.1 + ph)   # moving hold
    p['rx'] = 5 * math.sin(2 * math.pi * t / 5.0); p['ry'] = p.get('ry', 0) + 6       # weight sway, knees never locked
    for tj, k in JOLTS:
        u = t - tj
        if 0 <= u < .5:
            j = math.sin(math.pi * clamp01(u / .12)) if u < .12 else math.exp(-(u - .12) * 9) * math.cos((u - .12) * 26) * .4
            p['shl'] += 24 * k * j; p['shr'] += 28 * k * j; p['head'] -= 10 * k * j; p['ry'] -= 18 * k * j; p['sqy'] = 1 + .07 * k * j; p['sqx'] = 1 - .05 * k * j
    u = t - T_COUP   # HIC: anticipation squash, stretch, landing squash
    if -.12 <= u < .6:
        s = (-.08 * sine_io((u + .12) / .12)) if u < 0 else (.09 * math.sin(math.pi * clamp01(u / .2)) if u < .2 else -.06 * math.sin(math.pi * clamp01((u - .2) / .25)) if u < .45 else 0)
        p['sqy'] = 1 + s; p['sqx'] = 1 - s * .7
    return p, hands

def face_at(t):
    cur = [e for e in FACE if e[0] <= t]; e1 = EMO[cur[-1][1]]; e0 = EMO[cur[-2][1]] if len(cur) > 1 else e1
    u = sine_io((t - cur[-1][0]) * FPS / 5); f = {k: e0[k] + (e1[k] - e0[k]) * u for k in ('brow_up', 'brow_tilt', 'eye_open')}
    f['mouth'] = e1['mouth'] if u > .5 else e0['mouth']
    bl = any(0 <= t - b < 3 / FPS for b in BLINKS); f['eye_open'] *= 0.0 if bl else 1.0
    f['look'] = (-1, 0) if T_HOOK < t else (0, 0); return f

def secondary(t):
    """hair and hood follow with a delay (spring on the head / lean velocity)"""
    a0, _ = pose_at(t); a1, _ = pose_at(t - .1); a2, _ = pose_at(t - .2)
    return {'hair': -(a0['head'] - a1['head']) * .9 - (a1['head'] - a2['head']) * .4, 'hood': -(a0['lean'] - a1['lean']) * 1.6 - (a0['shr'] - a1['shr']) * .3}

def draw_hero(ctx, t, feet, scale):
    p, hands = pose_at(t)
    # ground: platform + soft shadow right under the feet
    ctx.save(); ctx.translate(*feet); ctx.scale(1, .22); ctx.set_source_rgba(*C['dslate'], .9); ctx.arc(0, 0, 170 * scale, 0, 2 * math.pi); ctx.fill(); ctx.restore()
    ctx.save(); ctx.translate(feet[0] + p['rx'] * scale, feet[1] - 4); ctx.scale(1, .2); ctx.set_source_rgba(0, 0, 0, .35); ctx.arc(0, 0, 110 * scale * (1 + p['ry'] / 400), 0, 2 * math.pi); ctx.fill(); ctx.restore()
    V.draw(ctx, p, face_at(t), origin=feet, scale=scale, hands=hands, hist=secondary(t))

# ---------------------------------------------------------------- scene
def particles(ctx, t, n, col, seed, alpha=.5, rmin=2, rmax=7, up=16):
    rng = np.random.RandomState(seed)
    for i in range(n):
        x = rng.uniform(0, W); y0 = rng.uniform(0, H); r = rng.uniform(rmin, rmax); sp = rng.uniform(.4, 1.2); ph = rng.uniform(0, 6.3)
        ctx.set_source_rgba(*col, alpha * (.6 + .4 * math.sin(t * 1.7 + ph))); ctx.arc(x + 10 * math.sin(t * .7 + ph), (y0 - t * up * sp) % H, r, 0, 2 * math.pi); ctx.fill()

def breath_phase(t):
    b = .5 - .5 * math.cos(2 * math.pi * t / 2.5)
    if t >= T_CONTR - .02:
        u = (t - T_CONTR) * FPS
        b = max(b, 1.55 * (1 - math.exp(-u / 2.5)) if u < 18 else 1.55 * math.exp(-(u - 18) / 20) + b * (1 - math.exp(-(u - 18) / 20)))
    return b

def body_path(ctx, X):
    """real torso silhouette: neck, rounded shoulders, chest, waist, hips"""
    ctx.new_path(); ctx.move_to(X - 62, 120); ctx.line_to(X + 62, 120)
    ctx.curve_to(X + 64, 250, X + 90, 300, X + 200, 318); ctx.curve_to(X + 300, 332, X + 352, 380, X + 350, 470)    # right shoulder (round)
    ctx.curve_to(X + 346, 700, X + 300, 950, X + 268, 1120); ctx.curve_to(X + 260, 1200, X + 300, 1300, X + 310, 1400)  # waist -> hip
    ctx.curve_to(X + 150, 1450, X - 150, 1450, X - 310, 1400)
    ctx.curve_to(X - 300, 1300, X - 260, 1200, X - 268, 1120); ctx.curve_to(X - 300, 950, X - 346, 700, X - 350, 470)
    ctx.curve_to(X - 352, 380, X - 300, 332, X - 200, 318); ctx.curve_to(X - 90, 300, X - 64, 250, X - 62, 120); ctx.close_path()

def draw_body(ctx, t, cam):
    z, cx, cy = cam; ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)
    X = 385; b = breath_phase(t)
    rg = cairo.RadialGradient(X, 720, 0, X, 720, 600 * (1 + .03 * math.sin(t * 2.4)))
    rg.add_color_stop_rgba(0, *C['pink'], .55); rg.add_color_stop_rgba(1, *C['pink'], 0); ctx.set_source(rg); ctx.rectangle(-600, -600, 2400, 3200); ctx.fill()
    body_path(ctx, X); ctx.set_source_rgb(*C['body']); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgb(*C['body2']); ctx.new_path(); ctx.arc(X + 560, 760, 420, 0, 2 * math.pi); ctx.fill()           # one flat shadow
    # ribs: thin semi-transparent arcs BEHIND the lungs
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(7):
        y = 430 + i * 92; s = 1 + .03 * b; wdt = (290 - abs(i - 2) * 9) * s
        for side in (-1, 1):
            ctx.set_source_rgba(*C['rib'], .45); ctx.set_line_width(9); ctx.new_path(); ctx.move_to(X + side * 24, y - 26)
            ctx.curve_to(X + side * wdt * .7, y - 64, X + side * wdt, y + 18, X + side * wdt * .84, y + 82); ctx.stroke()
    ctx.set_source_rgba(*C['rib'], .4); ctx.set_line_width(14); ctx.new_path(); ctx.move_to(X, 400); ctx.line_to(X, 900); ctx.stroke()
    # trachea: pink-beige ringed tube
    ctx.set_source_rgb(*C['beige']); ctx.rectangle(X - 34, 110, 68, 330); ctx.fill(); ctx.set_source_rgb(*C['dbeige']); ctx.set_line_width(8)
    for y in np.arange(130, 430, 28): ctx.new_path(); ctx.save(); ctx.translate(X, y); ctx.scale(1, .35); ctx.arc(0, 0, 34, 0, math.pi); ctx.restore(); ctx.stroke()
    # lungs: breathing loop 1 -> 1.08, gasp on 'contracte'
    for side, dl in ((-1, 0), (1, 3)):
        k = back_out(((t - LUNG_T) * FPS - dl) / 9) if t > LUNG_T + dl / FPS else 0
        if k <= 0: continue
        sc = k * (1 + .08 * b); ox = X + side * 26; oy = 690
        ctx.save(); ctx.translate(ox, oy); ctx.scale(sc, sc * (1 + .02 * b)); ctx.translate(-ox, -oy)
        ctx.new_path(); ctx.move_to(ox, oy - 260)
        ctx.curve_to(ox + side * 145, oy - 310, ox + side * 255, oy - 120, ox + side * 245, oy + 120)
        ctx.curve_to(ox + side * 240, oy + 225, ox + side * 115, oy + 255, ox + side * 30, oy + 205)
        ctx.curve_to(ox + side * 5, oy + 110, ox + side * 24, oy - 110, ox, oy - 260); ctx.close_path()
        ctx.set_source_rgb(*C['salmon']); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ctx.set_source_rgb(*C['dsalmon']); ctx.arc(ox + side * 320, oy + 40, 215, 0, 2 * math.pi); ctx.fill(); ctx.restore()
        ctx.set_source_rgb(*C['red']); ub = clamp01((t - LUNG_T - .25) / .7)
        for i, (p0, p1, lw) in enumerate([((0, -235), (55, -120), 16), ((55, -120), (105, -10), 13), ((105, -10), (140, 110), 9), ((55, -120), (160, -160), 9), ((105, -10), (190, -36), 8), ((105, -10), (86, 140), 8)]):
            u = clamp01(ub * 6 - i)
            if u <= 0: break
            x0, y0 = ox + side * p0[0], oy + p0[1]; x1, y1 = ox + side * p1[0], oy + p1[1]
            ctx.set_line_width(lw); ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); ctx.stroke()
        ctx.restore()
    # diaphragm dome, attached to the lowest ribs, down when inflating ; flattens ON 'contracte'
    ap = pop(t, DOME_T)
    if ap > 0:
        dy = 30 * min(b, 1.0); sq = 1.0; eyes = pop(t, EYES_T, 8); wide = 0.0
        if t >= T_CONTR - .02:
            u = (t - T_CONTR) * FPS; sq = .8 if u < 3 else .8 + .2 * back_out((u - 3) / 12, 2.4); dy += 55 * (1 if u < 3 else 1 - .35 * back_out((u - 3) / 12)); wide = 1.0
        ya = 1010 + dy; wd = 325
        ctx.save(); ctx.translate(X, ya); ctx.scale(ap, ap * sq); ctx.translate(-X, -ya)
        ctx.new_path(); ctx.move_to(X - wd, ya + 36); ctx.curve_to(X - wd * .9, ya - 220, X + wd * .9, ya - 220, X + wd, ya + 36)
        ctx.curve_to(X + wd * .5, ya + 8, X - wd * .5, ya + 8, X - wd, ya + 36); ctx.close_path()
        ctx.set_source_rgb(*C['orange']); ctx.fill_preserve(); ctx.save(); ctx.clip(); ctx.set_source_rgb(*C['dorange']); ctx.rectangle(X - wd, ya - 26, 2 * wd, 110); ctx.fill(); ctx.restore()
        if eyes > 0:
            bl = any(0 <= t - x < 3 / FPS for x in BLINKS)
            for ex in (-1, 1):
                r = 24 * eyes * (1 + .4 * wide); ctx.set_source_rgb(*C['white']); ctx.save(); ctx.translate(X + ex * 76, ya - 90); ctx.scale(1, .1 if bl else 1)
                ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); ctx.fill()
                if not bl: ctx.set_source_rgb(*C['night']); ctx.arc(X + ex * 76 - 6, ya - 87, r * (.45 - .12 * wide), 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*C['red']); ctx.save(); ctx.translate(X, ya - 40); ctx.scale(1, .5 + 1.2 * wide); ctx.arc(0, 0, 16 * eyes, 0, math.pi * (2 if wide else 1)); ctx.restore(); ctx.fill()
        ctx.restore()
        ctx.set_source_rgba(*C['rib'], .7); ctx.set_line_width(10)
        for side in (-1, 1): ctx.new_path(); ctx.move_to(X + side * (wd - 26), ya - 16); ctx.line_to(X + side * (wd + 14), ya + 54); ctx.stroke()
    # air arrows in the trachea while inhaling
    if t > LUNG_T + .5 and (math.sin(2 * math.pi * t / 2.5) > 0 or T_CONTR <= t < T_CONTR + .4):
        ctx.set_line_width(13)
        for k in range(3):
            ph = (t * 1.8 + k / 3) % 1; yy = 60 + 300 * ph; ctx.set_source_rgba(*C['cyan'], math.sin(math.pi * ph)); ctx.new_path(); ctx.move_to(X - 28, yy - 24); ctx.line_to(X, yy); ctx.line_to(X + 28, yy - 24); ctx.stroke()
    ctx.restore(); ctx.restore()

def draw_room(ctx, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *C['yellow']); g.add_color_stop_rgb(.8, *C['orange']); ctx.set_source(g); ctx.paint()
    ctx.set_source_rgb(*C['sky']); ctx.rectangle(110, 560, 300, 380); ctx.fill(); ctx.set_source_rgb(*C['cyan']); ctx.rectangle(110, 560, 300, 140); ctx.fill()
    ctx.set_source_rgb(*C['white']); ctx.set_line_width(20); ctx.rectangle(110, 560, 300, 380); ctx.stroke(); ctx.move_to(260, 560); ctx.line_to(260, 940); ctx.stroke()
    ctx.set_source_rgb(*C['magenta']); ctx.rectangle(730, 600, 220, 290); ctx.fill(); ctx.set_source_rgb(*C['green']); ctx.arc(840, 745, 66, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*C['dorange']); ctx.rectangle(0, 1560, W, 400); ctx.fill()                       # floor
    ctx.set_source_rgb(*C['vviolet']); ctx.rectangle(-20, 1330, 330, 240); ctx.fill(); ctx.set_source_rgb(*C['white']); ctx.rectangle(-20, 1300, 250, 70); ctx.fill()   # bed corner
    particles(ctx, t, 18, C['white'], 9, .35, 2, 5, 10)

# ---------------------------------------------------------------- info layer
def clampx(x, half): return min(max(x, W * MARGIN + half), W * (1 - MARGIN) - half)
def clampy(y, half): return min(max(y, H * MARGIN + half), H * (1 - MARGIN) - half)
def label(im, text, anchor, at, t0, t):
    if t < t0: return
    d = ImageDraw.Draw(im); u = clamp01((t - t0) * FPS / 12); f = F(58); tw = d.textlength(text, font=f); pw, ph = tw + 56, 92
    bx, by = clampx(at[0], pw / 2), clampy(at[1], ph / 2); ax, ay = anchor
    d.ellipse((ax - 9, ay - 9, ax + 9, ay + 9), fill=(247, 228, 119)); d.line((ax, ay, ax + (bx - ax) * u, ay + (by - ay) * u), fill=(247, 228, 119), width=6)
    k = pop(t, t0 + 12 / FPS)
    if k <= 0: return
    f = F(58 * k); tw = d.textlength(text, font=f); pw, ph = tw + 56 * k, 92 * k   # light pill on the dark body: strong contrast
    d.rounded_rectangle((bx - pw / 2, by - ph / 2, bx + pw / 2, by + ph / 2), radius=ph / 2, fill=(247, 228, 119)); d.text((bx - tw / 2, by - ph / 2 + 8 * k), text, font=f, fill=(15, 7, 30))
def bubble(im, text, x, y, t0, t, t1=None, tail=-1):
    if t < t0 or (t1 and t > t1): return
    k = pop(t, t0) * (1 - (clamp01((t - t1 + .2) * 5) if t1 else 0))
    if k <= 0: return
    d = ImageDraw.Draw(im); f = F(84 * k); tw = d.textlength(text, font=f); pw, ph = tw + 70 * k, 130 * k
    x, y = clampx(x, pw / 2), clampy(y, ph / 2 + 50)
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=40 * k, fill=(30, 11, 70))
    d.polygon([(x + tail * 30 * k, y + ph / 2 - 4), (x - tail * 10 * k, y + ph / 2 - 4), (x + tail * 45 * k, y + ph / 2 + 50 * k)], fill=(30, 11, 70))
    d.text((x - tw / 2, y - ph / 2 + 14 * k), text, font=f, fill=(247, 228, 119))
def hook_title(im, lines, t, alpha):
    if alpha <= .02: return
    Lr = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(Lr); y = 170; sizes = [140, 215]
    for i, ln in enumerate(lines):
        s = pop(t, .12 + .09 * i); sz = sizes[i] * s
        if s <= .02: continue
        f = F(sz); tw = d.textlength(ln, font=f); mw = W * (1 - 2 * MARGIN)
        if tw > mw: f = F(sz * mw / tw); tw = d.textlength(ln, font=f)
        x = (W - tw) / 2; j = 8 * math.sin(t * 41 + i) if t < 2.0 else 0
        d.text((x - 12 + j, y), ln, font=f, fill=(0, 230, 255, 170), stroke_width=int(22 * s), stroke_fill=(0, 230, 255, 120))
        d.text((x + 12 - j, y), ln, font=f, fill=(255, 40, 160, 170), stroke_width=int(22 * s), stroke_fill=(255, 40, 160, 120))
        d.text((x, y), ln, font=f, fill=(200, 242, 90), stroke_width=int(22 * s), stroke_fill=(15, 7, 30)); y += sz
    if alpha < 1: Lr.putalpha(Lr.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(Lr)
def subtitle(im, t):
    cur = [x for x in WORDS if x[2] <= t]
    if not cur: return
    li = cur[-1][0]; line = [x for x in WORDS if x[0] == li]; k = line.index(cur[-1])
    if t > cur[-1][2] + .7: return
    txt = ' '.join(x[1] for x in line[k // 3 * 3:k // 3 * 3 + 3]); d = ImageDraw.Draw(im); f = F(56); tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, H * .9), txt, font=f, fill=(231, 231, 245), stroke_width=6, stroke_fill=(15, 7, 30))

def to_pil(s):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy(); al = a[..., 3:4].astype(np.float32)
    rgb = np.where(al > 0, a[..., :3] * 255.0 / np.maximum(al, 1), 0).clip(0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]), 'RGBA')

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    if t < T_HOOK:
        draw_room(ctx, t); draw_hero(ctx, t, (W * .56, 1700), 1.25); im = to_pil(s)
        hook_title(im, ['POURQUOI TU AS', 'LE HOQUET ?'], t, 1 - clamp01((t - 1.95) / .4))
        bubble(im, 'hic !', W * .82, 820, w('hoquet') + .02, t, 2.4)
    else:
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *C['indigo']); g.add_color_stop_rgb(1, *C['night']); ctx.set_source(g); ctx.paint()
        particles(ctx, t, 34, C['cyan'], 7, .4, 2, 6, 20)
        close = t >= T_CLOSE; cam = (1.0, W / 2, H / 2) if not close else (1.28, 470, 900)
        sh = (7 * math.sin(t * 120), 7 * math.cos(t * 97)) if 0 <= t - T_COUP < 3 / FPS else (0, 0)
        ctx.save(); ctx.translate(*sh); draw_body(ctx, t, cam); ctx.restore()
        if close:
            u = (t - T_COUP) * 2.2
            if 0 < u < 1:
                ctx.set_source_rgba(*C['yellow'], 1 - u); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                for i in range(8):
                    a = 2 * math.pi * i / 8 + .2; r1 = 320 + 140 * u; cx0, cy0 = W * .42, H * .52
                    ctx.new_path(); ctx.move_to(cx0 + r1 * math.cos(a), cy0 + r1 * math.sin(a)); ctx.line_to(cx0 + (r1 + 90) * math.cos(a), cy0 + (r1 + 90) * math.sin(a)); ctx.stroke()
            draw_hero(ctx, t, (W * .83, 1760), .98)
        else:
            draw_hero(ctx, t, (W * .84, 1740), .95)
        im = to_pil(s)
        if not close: label(im, 'Diaphragme', (385 - 250, 1040), (W * .22, 1250), EYES_T + .1, t)
        else: bubble(im, 'HIC !', W * .36, 700, T_COUP + .03, t, tail=1)
        if t < T_HOOK + 8 / FPS:
            prev = frame(T_HOOK - .01).convert('RGBA'); u = sine_io((t - T_HOOK) * FPS / 8); r = int(60 + 1350 * u)
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W * .56 - r, 1150 - r, W * .56 + r, 1150 + r), fill=255); prev.paste(im, (0, 0), m); im = prev
    subtitle(im, t)
    return im.convert('RGB')

def activity_report():
    """share of time with only background animation (no entry, no gesture move, no camera change, no jolt)"""
    ev = []
    for t0, t1, n in KEYS: ev.append((t0, t1 + .3))
    for tj, k in JOLTS: ev.append((tj, tj + .5))
    for x in (LUNG_T, DOME_T, EYES_T): ev.append((x, x + .7))
    ev += [(T_HOOK, T_HOOK + .3), (T_CLOSE, T_CLOSE + .1), (T_CONTR, T_CONTR + .6), (T_COUP - .12, T_COUP + .6), (0, .5)]
    ts = np.arange(0, T_END, 1 / FPS); busy = np.zeros(len(ts), bool)
    for a, b in ev: busy |= (ts >= a) & (ts < b)
    return 1 - busy.mean()

def audio(path):
    sys.path.insert(0, '/home/claude/ton-corps-si-videos/scripts'); from pad import pad_mood, ambience, SR
    n = int(T_END * SR); mix = np.zeros(n); voice = np.zeros(n)
    for f, t0 in WJ['files']:
        a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', '0', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), np.float32).copy()
        for t_ins, g in INS:   # cut the line at the pause point and shift the rest
            rel = t_ins - t0
            if 0 < rel < len(a) / SR:
                k = int(rel * SR); a = np.concatenate([a[:k], np.zeros(int(g * SR), np.float32), a[k:]])
            elif rel <= 0: t0 += g
        i = int(t0 * SR); e = min(n, i + len(a)); voice[i:e] += a[:e - i]
    env = np.convolve(np.abs(voice), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = np.convolve(np.where(env > .01, .045, .085), np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
    bed = pad_mood(T_END + 1, 'curieux')[:n] * duck + ambience(T_END + 1, 'vent')[:n] * duck * .25; rng = np.random.RandomState(1)
    def blip(t, f0=900, d=.12, g=.16):
        k = int(d * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * (f0 + 1200 * x / d) * x) * np.exp(-x * 40) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def whoosh(t, d=.3, g=.14):
        k = int(d * SR); s_ = np.convolve(rng.normal(0, 1, k), np.ones(30) / 30, 'same') * np.sin(np.pi * np.arange(k) / k) * g; i = int(max(0, t) * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def thump(t, g=.45):
        k = int(.18 * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    thump(.62, .3); thump(w('hoquet')); whoosh(T_HOOK - .05); blip(LUNG_T, 700); blip(DOME_T, 600); blip(EYES_T, 1100, g=.1)
    whoosh(T_CONTR - .05, .25, .16); thump(T_COUP, .6); blip(T_COUP + .03, 1300, g=.1)
    out = voice + bed * .55 + mix; out = out / (np.abs(out).max() + 1e-9) * .9
    import soundfile as sf; sf.write(path, out.astype(np.float32), SR)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    print('reading pauses: %.0f %% of the time' % (100 * activity_report()), 'T_END', round(T_END, 2))
    if mode == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = [frame(t).resize((270, 480)) for t in ts]
        sh = Image.new('RGB', (270 * len(tiles), 480))
        for k, tl in enumerate(tiles): sh.paste(tl, (270 * k, 0))
        sh.save('/tmp/pp/h14.jpg', quality=85); print('ok')
    else:
        vw = cv2.VideoWriter('/tmp/pp/h14_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
        for i in range(int(T_END * FPS)): vw.write(cv2.cvtColor(np.array(frame(i / FPS)), cv2.COLOR_RGB2BGR))
        vw.release(); audio('/tmp/pp/h14.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/pp/h14_v.mp4', '-i', '/tmp/pp/h14.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '/home/claude/Hoquet_v3_14s.mp4'])
        print('video ok')
