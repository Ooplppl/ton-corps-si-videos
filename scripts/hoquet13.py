"""Méthode v2 - hoquet, first 13 s, version 2 (user feedback 15:36):
breathing loop + sudden contraction ON the word, torso cross-section (body outline, ribs, ringed trachea, dome attached
to the ribs), subject >= ~50 % of the screen, rubber-hose hero beside the torso with word-linked asymmetric key poses,
code-drawn face (no inpainting), hook in an orange/yellow bedroom then deep violet body interior, 7 % safe margins."""
import sys, math, json, subprocess, numpy as np, cv2, cairo
sys.path.insert(0, '/home/claude/tcs'); sys.path.insert(0, '/tmp/pp')
import puppet; puppet.SPEED_CAP = 22.0
from puppet import *; from spec_tt import *; from hose import HoseHero, _cairo_pil
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30; MARGIN = .07
FONT = '/root/.fonts/baloo.ttf'
def F(s): return ImageFont.truetype(FONT, max(1, int(s)))
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
C = {k: hx(v) for k, v in dict(night='#0F071E', indigo='#1E0B46', violet='#381787', vviolet='#653BD6', sky='#45C0EF', cyan='#A6EFF0',
     blue='#4988D2', orange='#F59E20', yellow='#F7E477', salmon='#F39C97', red='#CF4949', green='#54B55D', magenta='#E15FC3',
     white='#E7E7F5', dorange='#C9740E', dsalmon='#D9767F', pink='#F38FB8', beige='#EFC3AC', dbeige='#D39C86', body='#2A1468',
     body2='#33197A', rib='#7B5BE0').items()}
def clamp01(x): return max(0.0, min(1.0, x))
def back_out(u, s=1.7): u = clamp01(u); u -= 1; return u * u * ((s + 1) * u + s) + 1
def pop(t, t0, n=9): return 0.0 if t < t0 else back_out((t - t0) * FPS / n)
def sine_io(u): u = clamp01(u); return .5 - .5 * math.cos(math.pi * u)
def drift(t, ph, amp=3.0, per=2.2): return amp * math.sin(2 * math.pi * t / per + ph)

# ---------------------------------------------------------------- words
WJ = json.load(open('/tmp/pp/words6.json')); LINES = json.load(open('/home/claude/ton-corps-si-videos/voice_jobs/tcs06.json'))['lines']
WORDS = []
for li in range(3):
    toks = [x for x in WJ['words'] if x[0] == li]; sw = LINES[li].replace('…', ' ').split()
    lens = np.cumsum([0] + [len(x) + 1 for x in sw]); tl = np.cumsum([0] + [len(x[1]) + 1 for x in toks])
    for k, w_ in enumerate(sw):
        f = lens[k] / lens[-1] * tl[-1]; j = min(len(toks) - 1, int(np.searchsorted(tl, f, 'right') - 1))
        WORDS.append((li, w_, toks[j][2] + (f - tl[j]) / max(1, tl[j + 1] - tl[j]) * (toks[j][3] - toks[j][2])))
def w(word, k=0): return [x for x in WORDS if x[1].lower().strip('.,?!:;\'').startswith(word.lower())][k][2]
T_END = 13.1; T_HOOK = 2.45; T_CLOSE = 9.45
T_CONTR = w('contracte'); T_COUP = w('coup')

# ---------------------------------------------------------------- hero (rubber hose) + key poses
HERO = HoseHero(Image.open('/tmp/mt/tt_rig.png'), SPEC, [(228, 97, 10, 9), (271, 90, 10, 9)], (79, 72), (254, 129))
R = '/home/claude/ton-corps-si-videos/images/'
HP = {'point_l': make_hand(R + 'tcstest/hand_point.jpg', HERO.P, 'l'), 'point_r': make_hand(R + 'tcstest/hand_point.jpg', HERO.P, 'r')}
REST = {'l_up': 14, 'l_lo': -14, 'r_up': -10, 'r_lo': 22}                     # asymmetric rest (never a mirror)
POSE = {   # designed key poses (asymmetric): one arm acts, the other does something else
    'hic_chest': {'r_up': -6, 'r_lo': 118, 'l_up': 20, 'l_lo': -10, 'head': -10, 'torso': -3, 'shl': 10, 'shr': 16},
    'belly':     {'l_up': -10, 'l_lo': -112, 'r_up': -16, 'r_lo': 30, 'torso': 5, 'head': 10, 'shl': 4, 'shr': 0},
    'dome':      {'r_up': -112, 'r_lo': -48, 'l_up': 6, 'l_lo': -40, 'torso': -3, 'head': -8, 'shl': 0, 'shr': 10},
    'point':     {'l_up': 78, 'l_lo': 6, 'r_up': -36, 'r_lo': 112, 'torso': -6, 'head': -10, 'shl': 8, 'shr': 2},
    'breath':    {'r_up': -4, 'r_lo': 122, 'l_up': 22, 'l_lo': -26, 'torso': -4, 'head': -9, 'shl': 18, 'shr': 22, 'ry': -8},
    'attention': {'r_up': -96, 'r_lo': -96, 'l_up': -28, 'l_lo': -116, 'torso': 3, 'head': 4, 'shl': 0, 'shr': 8},
    'worried':   {'r_up': -12, 'r_lo': 110, 'l_up': 26, 'l_lo': -100, 'torso': 4, 'head': 12, 'shl': 12, 'shr': 12},
    'startle':   {'l_up': 118, 'l_lo': 34, 'r_up': -70, 'r_lo': -84, 'torso': -5, 'head': -14, 'shl': 26, 'shr': 22, 'ry': -40},
}
tr = Track({**REST, 'shl': 0, 'shr': 0}); HANDS = []; EMO = []
def key(name, on, hold=.8, dur=.22, hands=None, emo=None):
    """fast move (dur ~ 5-8 frames) with back.out overshoot, landing ON the word, then a moving hold"""
    tr.gesture(0, dur, POSE[name], 'back', antic=.1, hold=hold, on=on)
    if hands: HANDS.append((tr.peak - dur - .05, tr.end + .15, hands))
    if emo: EMO.append((tr.peak - dur - .1, emo))
def relax(dur=.4): tr.gesture(0, dur, {**REST, 'torso': 0, 'head': 0, 'shl': 0, 'shr': 0, 'ry': 0}, 'cubic', antic=0)
EMO.append((0, 'surprised'))
# hook: two hiccups, hand on chest, shoulders jump
key('hic_chest', .62, hold=.25, emo='surprised')
tr.at(w('hoquet') - .1, {}, 'inout'); tr.at(w('hoquet') + .02, {'ry': -24, 'shl': 26, 'shr': 30, 'head': -14, 'sqx': .94, 'sqy': 1.07}, 'out')
tr.at(w('hoquet') + .3, {'ry': 4, 'shl': 10, 'shr': 16, 'head': -8, 'sqx': 1.03, 'sqy': .97}, 'back'); tr.at(w('hoquet') + .55, {'ry': 0, 'sqx': 1, 'sqy': 1}, 'inout'); tr.end = w('hoquet') + .6
# body interior
key('belly', w('poumons'), hold=.5, emo='curious'); relax(.35)
key('dome', w('dôme'), hold=.35, emo='happy')
key('point', w('diaphragme'), hold=.9, hands={'l': HP['point_l']}, emo='proud')
key('breath', w('respirer'), hold=.8, emo='happy'); relax(.45)
key('attention', w('parfois'), hold=.6, hands={'r': HP['point_r']}, emo='curious')
key('worried', T_CONTR, hold=.7, emo='worried')
# HIC: anticipation squash, whole-body stretch + startle pose, landing squash, settle
tr.at(T_COUP - .12, {'sqx': 1.07, 'sqy': .92, 'ry': 10}, 'inout')
tr.at(T_COUP + .04, {**POSE['startle'], 'sqx': .93, 'sqy': 1.09}, 'out')
tr.at(T_COUP + .3, {'ry': 12, 'sqx': 1.06, 'sqy': .94, 'shl': 12, 'shr': 10}, 'cubic')
tr.at(T_COUP + .55, {'ry': 0, 'sqx': 1, 'sqy': 1, 'l_up': 60, 'l_lo': 40, 'r_up': -30, 'r_lo': -20}, 'back')
EMO.append((T_COUP - .05, 'surprised'))
BL = blink_times(T_END, 4)
EM = {'neutral': dict(raise_=0, tilt=0, mouth='neutral', eye=1.0), 'curious': dict(raise_=4, tilt=-1, mouth='o', eye=1.0),
      'surprised': dict(raise_=9, tilt=0, mouth='o', eye=1.12), 'worried': dict(raise_=5, tilt=5, mouth='worried', eye=1.0),
      'happy': dict(raise_=3, tilt=0, mouth='smile', eye=.88), 'proud': dict(raise_=2, tilt=-2, mouth='smile', eye=.85)}
def emotion(t):
    """emotion changes are eased over 5 frames (brows, eyes and mouth together)"""
    cur = [e for e in EMO if e[0] <= t]; e1 = EM[cur[-1][1]] if cur else EM['neutral']; e0 = EM[cur[-2][1]] if len(cur) > 1 else e1
    u = sine_io((t - cur[-1][0]) * FPS / 5) if cur else 1
    out = {k: e0[k] + (e1[k] - e0[k]) * u for k in ('raise_', 'tilt', 'eye')}; out['mouth'] = e1['mouth'] if u > .5 else e0['mouth']; return out

def hero(t, scale, feet_at):
    a, r = pose_at(tr_proxy, tr, t, knees=5, sway=6)
    s = tr.sample(t)
    for k in ('l_up', 'r_up', 'l_lo', 'r_lo'): a[k] += 1.8 * math.sin(t * 2.3 + hash(k) % 7)   # moving hold: micro motion
    hands = next((h for a0, a1, h in HANDS if a0 <= t < a1), {})
    bl = 1.0 if any(0 <= t - b < .08 for b in BL) else 0.0
    face = HERO.face(emotion(t), 0.0, bl, look=(-1 if t > 2.4 else 0, 0))
    im, pad = HERO.render(a, r, face, hands=hands, shoulder_up=(s['shl'], s['shr']), scale=scale, squash=(s['sqx'], s['sqy']))
    x0 = feet_at[0] - (pad + 255) * scale; y0 = feet_at[1] - (pad + 905) * scale
    return im, (int(x0), int(y0))
class _Proxy:   # pose_at needs J + leg_ik from the cut-out puppet
    def __init__(self, P): self.P = P; self.J = P.J
    def leg_ik(self, *a): return self.P.leg_ik(*a)
tr_proxy = HERO.P

# ---------------------------------------------------------------- cairo helpers
def surface(): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def particles(ctx, t, n, col, seed, alpha=.5, rmin=2, rmax=7, up=16):
    rng = np.random.RandomState(seed)
    for i in range(n):
        x = rng.uniform(0, W); y0 = rng.uniform(0, H); r = rng.uniform(rmin, rmax); sp = rng.uniform(.4, 1.2); ph = rng.uniform(0, 6.3)
        ctx.set_source_rgba(*col, alpha * (.6 + .4 * math.sin(t * 1.7 + ph))); ctx.arc(x + 10 * math.sin(t * .7 + ph), (y0 - t * up * sp) % H, r, 0, 2 * math.pi); ctx.fill()

def breath_phase(t):
    """lungs inflate/deflate in a loop: 0..1, sine, 2.5 s cycle ; sudden gasp on 'contracte'"""
    b = .5 - .5 * math.cos(2 * math.pi * t / 2.5)
    if t >= T_CONTR - .02:
        u = (t - T_CONTR) * FPS
        b = max(b, 1.55 * (1 - math.exp(-u / 2.5)) if u < 18 else 1.55 * math.exp(-(u - 18) / 20) + b * (1 - math.exp(-(u - 18) / 20)))
    return b

def draw_body(ctx, t, cam):
    """torso cross-section in world units (1080x1920 at cam=(1,0,0)) ; cam = (zoom, cx, cy) = world point at the screen centre"""
    z, cx, cy = cam; ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy)
    X = 375; top = 230; bot = 1500; b = breath_phase(t)
    # background halo (pink) behind the lungs
    rg = cairo.RadialGradient(X, 790, 0, X, 790, 620 * (1 + .03 * math.sin(t * 2.4)))
    rg.add_color_stop_rgba(0, *C['pink'], .55); rg.add_color_stop_rgba(1, *C['pink'], 0); ctx.set_source(rg); ctx.rectangle(-500, -500, 2200, 3000); ctx.fill()
    # body silhouette: neck, shoulders, chest, waist
    ctx.new_path(); ctx.move_to(X - 70, top - 40); ctx.line_to(X + 70, top - 40); ctx.line_to(X + 80, top + 40)
    ctx.curve_to(X + 260, top + 60, X + 350, top + 110, X + 355, top + 260)
    ctx.curve_to(X + 360, top + 650, X + 300, bot - 300, X + 290, bot); ctx.line_to(X - 290, bot)
    ctx.curve_to(X - 300, bot - 300, X - 360, top + 650, X - 355, top + 260)
    ctx.curve_to(X - 350, top + 110, X - 260, top + 60, X - 80, top + 40); ctx.close_path()
    ctx.set_source_rgb(*C['body']); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgb(*C['body2']); ctx.rectangle(X + 150, top - 100, 400, bot); ctx.fill()        # one flat shadow side
    # ribs: simple arcs, both sides, breathing with the lungs
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(*C['rib'])
    for i in range(7):
        y = top + 210 + i * 108; s = 1 + .03 * b; wdt = (300 - abs(i - 2) * 6) * s; lw = 20 - i
        for side in (-1, 1):
            ctx.set_line_width(lw); ctx.new_path(); ctx.move_to(X + side * 22, y - 30)
            ctx.curve_to(X + side * wdt * .7, y - 70, X + side * wdt, y + 20, X + side * wdt * .82, y + 90); ctx.stroke()
    ctx.set_source_rgb(*C['rib']); ctx.set_line_width(26); ctx.move_to(X, top + 150); ctx.line_to(X, top + 860); ctx.stroke()   # sternum
    # trachea: pink-beige tube with rings
    ty0, ty1 = top - 40, top + 300
    ctx.set_source_rgb(*C['beige']); ctx.rectangle(X - 36, ty0, 72, ty1 - ty0); ctx.fill()
    ctx.set_source_rgb(*C['dbeige'])
    for y in np.arange(ty0 + 18, ty1 - 10, 30): ctx.new_path(); ctx.save(); ctx.translate(X, y); ctx.scale(1, .35); ctx.arc(0, 0, 36, 0, math.pi); ctx.restore(); ctx.set_line_width(9); ctx.stroke()
    # lungs (scale 1 -> 1.08 on the breathing loop, a gasp on 'contracte')
    for side, dl in ((-1, 0), (1, 3)):
        k = back_out(((t - LUNG_T) * FPS - dl) / 9) if t > LUNG_T + dl / FPS else 0
        if k <= 0: continue
        sc = k * (1 + .08 * b); ox = X + side * 28; oy = top + 560
        ctx.save(); ctx.translate(ox, oy); ctx.scale(sc, sc * (1 + .02 * b)); ctx.translate(-ox, -oy)
        ctx.new_path(); ctx.move_to(ox, oy - 280)
        ctx.curve_to(ox + side * 150, oy - 330, ox + side * 265, oy - 130, ox + side * 255, oy + 130)
        ctx.curve_to(ox + side * 250, oy + 240, ox + side * 120, oy + 270, ox + side * 30, oy + 220)
        ctx.curve_to(ox + side * 5, oy + 120, ox + side * 25, oy - 120, ox, oy - 280); ctx.close_path()
        ctx.set_source_rgb(*C['salmon']); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ctx.set_source_rgb(*C['dsalmon']); ctx.arc(ox + side * 330, oy + 40, 225, 0, 2 * math.pi); ctx.fill(); ctx.restore()
        ctx.set_source_rgb(*C['red']); u_br = clamp01((t - LUNG_T - .25) / .7)
        for i, (p0, p1, lw) in enumerate([((0, -250), (60, -130), 18), ((60, -130), (110, -10), 14), ((110, -10), (150, 120), 10), ((60, -130), (170, -170), 10), ((110, -10), (200, -40), 9), ((110, -10), (90, 150), 9)]):
            u = clamp01(u_br * 6 - i)
            if u <= 0: break
            x0, y0 = ox + side * p0[0], oy + p0[1]; x1, y1 = ox + side * p1[0], oy + p1[1]
            ctx.set_line_width(lw); ctx.new_path(); ctx.move_to(x0, y0); ctx.line_to(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); ctx.stroke()
        ctx.restore()
    # abdomen under the diaphragm: stomach + coiled intestines (context, slow idle motion)
    ctx.save(); sy0 = top + 990 + 30 * min(b, 1.0); ctx.translate(70, 0)
    ctx.set_source_rgb(*C['yellow']); ctx.new_path(); ctx.move_to(X - 40, sy0); ctx.curve_to(X + 60, sy0 - 20, X + 230, sy0 + 10, X + 210, sy0 + 120)
    ctx.curve_to(X + 190, sy0 + 210, X + 40, sy0 + 190, X - 20, sy0 + 120); ctx.curve_to(X - 70, sy0 + 70, X - 90, sy0 + 20, X - 40, sy0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*C['magenta']); ctx.set_line_width(30); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.new_path(); ctx.move_to(X - 220, sy0 + 175)
    for i in range(4):
        yy = sy0 + 175 + i * 40 + 4 * math.sin(t * 1.6 + i); ctx.line_to(X + 130 - (i % 2) * 330, yy); ctx.line_to(X + 130 - (i % 2) * 330, yy + 40)
    ctx.stroke(); ctx.restore()
    # diaphragm: a real dome under the lungs, attached to the lowest ribs ; goes DOWN when the lungs inflate
    ap = pop(t, DOME_T)
    if ap > 0:
        dy = 34 * min(b, 1.0); sq = 1.0; eyes = pop(t, EYES_T, 8); wide = 0.0
        if t >= T_CONTR - .02:   # flattens downward at once, ON the word, squash Y .8 + back.out rebound
            u = (t - T_CONTR) * FPS
            sq = .8 if u < 3 else .8 + .2 * back_out((u - 3) / 12, 2.4); dy += 60 * (1 if u < 3 else 1 - .35 * back_out((u - 3) / 12)); wide = 1.0
        y_att = top + 900 + dy; wd = 340
        ctx.save(); ctx.translate(X, y_att); ctx.scale(ap, ap * sq); ctx.translate(-X, -y_att)
        ctx.new_path(); ctx.move_to(X - wd, y_att + 40)
        ctx.curve_to(X - wd * .9, y_att - 230, X + wd * .9, y_att - 230, X + wd, y_att + 40)
        ctx.curve_to(X + wd * .5, y_att + 10, X - wd * .5, y_att + 10, X - wd, y_att + 40); ctx.close_path()
        ctx.set_source_rgb(*C['orange']); ctx.fill_preserve(); ctx.save(); ctx.clip()
        ctx.set_source_rgb(*C['dorange']); ctx.rectangle(X - wd, y_att - 30, 2 * wd, 120); ctx.fill(); ctx.restore()
        if eyes > 0:
            bl = 1.0 if any(0 <= t - x < .08 for x in BL) else 0.0
            for ex in (-1, 1):
                r = 26 * eyes * (1 + .4 * wide); ctx.set_source_rgb(*C['white']); ctx.save(); ctx.translate(X + ex * 80, y_att - 95)
                ctx.scale(1, max(.1, 1 - bl)); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); ctx.fill()
                if bl < .5: ctx.set_source_rgb(*C['night']); ctx.arc(X + ex * 80 - 6, y_att - 92, r * (.45 - .12 * wide), 0, 2 * math.pi); ctx.fill()
            ctx.set_source_rgb(*C['red']); ctx.save(); ctx.translate(X, y_att - 42); ctx.scale(1, .5 + 1.2 * wide); ctx.arc(0, 0, 18 * eyes, 0, math.pi * (2 if wide else 1)); ctx.restore(); ctx.fill()
        ctx.restore()
        # attachment: the dome edges hook on the last ribs (short rib stubs over the edges)
        ctx.set_source_rgb(*C['rib']); ctx.set_line_width(16)
        for side in (-1, 1): ctx.new_path(); ctx.move_to(X + side * (wd - 30), y_att - 20); ctx.line_to(X + side * (wd + 10), y_att + 60); ctx.stroke()
    ctx.restore(); ctx.restore()
    # air arrows into the trachea while inhaling (screen space through the same camera)
    if t > LUNG_T + .5:
        db = .5 * math.sin(2 * math.pi * t / 2.5)   # derivative sign of the breathing
        if db > 0 or (T_CONTR <= t < T_CONTR + .4):
            ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-cx, -cy); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(14)
            for k in range(3):
                ph = (t * 1.8 + k / 3) % 1; yy = top - 120 + 300 * ph; a = math.sin(math.pi * ph) * (1.0 if t < T_CONTR else 1.0)
                ctx.set_source_rgba(*C['cyan'], a); ctx.new_path(); ctx.move_to(X - 30, yy - 26); ctx.line_to(X, yy); ctx.line_to(X + 30, yy - 26); ctx.stroke()
            ctx.restore()

def draw_room(ctx, t):
    """hook background: warm orange / yellow flat bedroom"""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *C['yellow']); g.add_color_stop_rgb(.75, *C['orange']); g.add_color_stop_rgb(1, *C['dorange']); ctx.set_source(g); ctx.paint()
    ctx.set_source_rgb(*C['sky']); ctx.rectangle(110, 260, 330, 420); ctx.fill()           # window
    ctx.set_source_rgb(*C['cyan']); ctx.rectangle(110, 260, 330, 160); ctx.fill()
    ctx.set_source_rgb(*C['white']); ctx.set_line_width(22); ctx.rectangle(110, 260, 330, 420); ctx.stroke(); ctx.move_to(275, 260); ctx.line_to(275, 680); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, .6); ctx.arc(200 + 6 * math.sin(t), 330, 34, 0, 2 * math.pi); ctx.fill()   # cloud puff
    ctx.set_source_rgb(*C['magenta']); ctx.rectangle(700, 300, 230, 300); ctx.fill(); ctx.set_source_rgb(*C['green']); ctx.arc(815, 430, 70, 0, 2 * math.pi); ctx.fill()  # poster
    ctx.set_source_rgb(*C['vviolet']); ctx.rectangle(0, 1380, W, 200); ctx.fill()            # bed
    ctx.set_source_rgb(*C['white']); ctx.rectangle(40, 1330, 300, 90); ctx.fill()
    ctx.set_source_rgb(*C['dorange']); ctx.rectangle(0, 1580, W, 400); ctx.fill()           # floor
    particles(ctx, t, 20, C['white'], 9, .35, 2, 5, 10)

# ---------------------------------------------------------------- info layer
def clampx(x, half): return min(max(x, W * MARGIN + half), W * (1 - MARGIN) - half)
def clampy(y, half): return min(max(y, H * MARGIN + half), H * (1 - MARGIN) - half)
def label(im, text, anchor, at, t0, t, col=(247, 228, 119), tcol=(30, 11, 70)):
    if t < t0: return
    d = ImageDraw.Draw(im); u = clamp01((t - t0) * FPS / 12)
    k = pop(t, t0 + 12 / FPS); f = F(58); tw = d.textlength(text, font=f); pw, ph = tw + 56, 92
    bx, by = clampx(at[0], pw / 2), clampy(at[1], ph / 2); ax, ay = anchor
    d.ellipse((ax - 9, ay - 9, ax + 9, ay + 9), fill=(231, 231, 245)); d.line((ax, ay, ax + (bx - ax) * u, ay + (by - ay) * u), fill=(231, 231, 245), width=6)
    if k <= 0: return
    f = F(58 * k); tw = d.textlength(text, font=f); pw, ph = tw + 56 * k, 92 * k
    d.rounded_rectangle((bx - pw / 2, by - ph / 2, bx + pw / 2, by + ph / 2), radius=ph / 2, fill=col); d.text((bx - tw / 2, by - ph / 2 + 8 * k), text, font=f, fill=tcol)
def bubble(im, text, x, y, t0, t, t1=None, tail=-1):
    if t < t0 or (t1 and t > t1): return
    k = pop(t, t0) * (1 - (clamp01((t - t1 + .2) * 5) if t1 else 0))
    if k <= 0: return
    d = ImageDraw.Draw(im); f = F(84 * k); tw = d.textlength(text, font=f); pw, ph = tw + 70 * k, 130 * k
    x, y = clampx(x, pw / 2), clampy(y, ph / 2 + 50)
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=40 * k, fill=(231, 231, 245))
    d.polygon([(x + tail * 30 * k, y + ph / 2 - 4), (x + tail * -10 * k, y + ph / 2 - 4), (x + tail * 45 * k, y + ph / 2 + 50 * k)], fill=(231, 231, 245))
    d.text((x - tw / 2, y - ph / 2 + 14 * k), text, font=f, fill=(30, 11, 70))
def hook_title(im, lines, t, alpha):
    if alpha <= .02: return
    Lr = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(Lr); y = 190; sizes = [140, 215]
    for i, ln in enumerate(lines):
        s = pop(t, .12 + .09 * i); sz = sizes[i] * s
        if s <= .02: continue
        f = F(sz); tw = d.textlength(ln, font=f); maxw = W * (1 - 2 * MARGIN)
        if tw > maxw: f = F(sz * maxw / tw); tw = d.textlength(ln, font=f)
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
    if t > line[-1][2] + .6: return
    txt = ' '.join(x[1] for x in line[k // 3 * 3:k // 3 * 3 + 3]); d = ImageDraw.Draw(im); f = F(58); tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, H * .86), txt, font=f, fill=(231, 231, 245), stroke_width=6, stroke_fill=(15, 7, 30))

LUNG_T = w('poumons') - .05; DOME_T = w('dôme') - .05; EYES_T = w('diaphragme')

def frame(t):
    if t < T_HOOK:
        s, ctx = surface(); draw_room(ctx, t); im = _cairo_pil(s)
        z = 2.5 - .3 * sine_io(t / T_HOOK)          # close-up, slow zoom OUT
        him, p0 = hero(t, z, (W * .5, 1130 + 805 * z)); im.alpha_composite(him, p0)
        hook_title(im, ['POURQUOI TU AS', 'LE HOQUET ?'], t, 1 - clamp01((t - 1.95) / .4))
        bubble(im, 'hic !', W * .82, H * .56, w('hoquet') + .02, t, 2.4)
    else:
        s, ctx = surface()
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *C['indigo']); g.add_color_stop_rgb(1, *C['night']); ctx.set_source(g); ctx.paint()
        particles(ctx, t, 36, C['cyan'], 7, .4, 2, 6, 20)
        close = t >= T_CLOSE
        cam = (1.0, W / 2, H / 2) if not close else (1.32, 470, 1060)          # hard cut to a tighter framing on "Parfois"
        sh = (7 * math.sin(t * 120), 7 * math.cos(t * 97)) if 0 <= t - T_COUP < 3 / FPS else (0, 0)
        ctx.save(); ctx.translate(*sh); draw_body(ctx, t, cam); ctx.restore()
        if close:   # shock lines on the HIC
            u = (t - T_COUP) * 2.2
            if 0 < u < 1:
                ctx.set_source_rgba(*C['yellow'], 1 - u); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                for i in range(8):
                    a = 2 * math.pi * i / 8 + .2; r1 = 330 + 140 * u; ctx.new_path(); ctx.move_to(W * .43 + r1 * math.cos(a), H * .5 + r1 * math.sin(a)); ctx.line_to(W * .43 + (r1 + 90) * math.cos(a), H * .5 + (r1 + 90) * math.sin(a)); ctx.stroke()
        im = _cairo_pil(s)
        if not close:
            label(im, 'Diaphragme', (375 - 230, 1120), (W * .2, 1290), EYES_T + .1, t)
            him, p0 = hero(t, .93, (W * .87, H * .985)); im.alpha_composite(him, p0)
        else:
            him, p0 = hero(t, 1.02, (W * .84, H * 1.08)); im.alpha_composite(him, (p0[0] + int(sh[0]), p0[1] + int(sh[1])))
            bubble(im, 'HIC !', W * .62, H * .42, T_COUP + .03, t, tail=1)
        if t < T_HOOK + 8 / FPS:   # iris from the hero's chest: warm room -> body interior
            prev = frame(T_HOOK - .01).convert('RGBA'); u = sine_io((t - T_HOOK) * FPS / 8); r = int(60 + 1300 * u)
            m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W * .5 - r, H * .7 - r, W * .5 + r, H * .7 + r), fill=255); prev.paste(im, (0, 0), m); im = prev
    subtitle(im, t)
    return im.convert('RGB')

def audio(path):
    sys.path.insert(0, '/home/claude/ton-corps-si-videos/scripts'); from pad import pad_mood, ambience, SR
    n = int(T_END * SR); mix = np.zeros(n); voice = np.zeros(n)
    for f, t0 in WJ['files']:
        a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', '0', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), np.float32)
        i = int(t0 * SR); e = min(n, i + len(a)); voice[i:e] += a[:e - i]
    env = np.convolve(np.abs(voice), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = np.convolve(np.where(env > .01, .045, .085), np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
    bed = pad_mood(T_END, 'curieux')[:n] * duck + ambience(T_END, 'vent')[:n] * duck * .25; rng = np.random.RandomState(1)
    def blip(t, f0=900, d=.12, g=.16):
        k = int(d * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * (f0 + 1200 * x / d) * x) * np.exp(-x * 40) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def whoosh(t, d=.3, g=.14):
        k = int(d * SR); s_ = np.convolve(rng.normal(0, 1, k), np.ones(30) / 30, 'same') * np.sin(np.pi * np.arange(k) / k) * g; i = int(max(0, t) * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def thump(t, g=.45):
        k = int(.18 * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    thump(.62, .3); thump(w('hoquet')); whoosh(T_HOOK - .05); blip(LUNG_T, 700); blip(DOME_T, 600); blip(EYES_T, 1100, g=.1); whoosh(w('respirer'), .6, .08)
    whoosh(T_CONTR - .05, .25, .16); thump(T_COUP, .6); blip(T_COUP + .03, 1300, g=.1)
    out = voice + bed * .55 + mix; out = out / (np.abs(out).max() + 1e-9) * .9
    import soundfile as sf; sf.write(path, out.astype(np.float32), SR)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    if mode == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = [frame(t).resize((270, 480)) for t in ts]
        sh = Image.new('RGB', (270 * len(tiles), 480))
        for k, tl in enumerate(tiles): sh.paste(tl, (270 * k, 0))
        sh.save('/tmp/pp/h13.jpg', quality=85); print('ok')
    else:
        vw = cv2.VideoWriter('/tmp/pp/h13_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
        for i in range(int(T_END * FPS)): vw.write(cv2.cvtColor(np.array(frame(i / FPS)), cv2.COLOR_RGB2BGR))
        vw.release(); audio('/tmp/pp/h13.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/pp/h13_v.mp4', '-i', '/tmp/pp/h13.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '/home/claude/Hoquet_v2_13s_b.mp4'])
        print('video ok')
