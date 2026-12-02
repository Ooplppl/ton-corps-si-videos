"""Méthode v2 (sections 2 + 6) - first ~13 s of « Pourquoi tu as le hoquet ? ».
Every plan = a composed 9:16 picture built from SEPARATE layers that all move: background (code), subject drawn in code
with cairo (lungs, diaphragm dome-character, arrows, shock lines, particles), hero = cut-out puppet (puppet.py),
info layer (label with a line that draws itself), hook title, subtitles. Camera fixed most of the time.
usage: python3 hoquet10.py [sheet t1,t2,...|video]"""
import sys, math, json, subprocess, numpy as np, cv2, cairo
sys.path.insert(0, '/home/claude/tcs'); sys.path.insert(0, '/tmp/pp')
from puppet import *; from spec_tt import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FONT = '/root/.fonts/baloo.ttf'
def F(s): return ImageFont.truetype(FONT, max(1, int(s)))
def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
C = {k: hx(v) for k, v in dict(night='#0F071E', indigo='#1E0B46', violet='#381787', vviolet='#653BD6', sky='#45C0EF', cyan='#A6EFF0',
     blue='#4988D2', slate='#494D7C', orange='#F59E20', yellow='#F7E477', salmon='#F39C97', red='#CF4949', green='#54B55D',
     magenta='#E15FC3', white='#E7E7F5', dorange='#C9740E', dsalmon='#D9767F', lime='#C8F25A').items()}
def clamp01(x): return max(0.0, min(1.0, x))
def back_out(u, s=1.7):   # 0 -> 1.12 -> 0.96 -> 1
    u = clamp01(u); u -= 1; return u * u * ((s + 1) * u + s) + 1
def pop(t, t0, n=9):        # pop scale on a key word (8-10 frames, back.out)
    return 0.0 if t < t0 else back_out((t - t0) * FPS / n)
def ease_io(u): u = clamp01(u); return .5 - .5 * math.cos(math.pi * u)
def drift(t, ph, amp=3.0, per=2.2): return amp * math.sin(2 * math.pi * t / per + ph)   # idle float, phases differ per element

# ---------------------------------------------------------------- words (voice) -> script words with times
WJ = json.load(open('/tmp/pp/words6.json')); LINES = json.load(open('/home/claude/ton-corps-si-videos/voice_jobs/tcs06.json'))['lines']
WORDS = []
for li in range(3):
    toks = [w for w in WJ['words'] if w[0] == li]; sw = LINES[li].replace('…', ' ').split()
    t0, t1 = toks[0][2], toks[-1][3]; lens = np.cumsum([0] + [len(x) + 1 for x in sw]); tl = np.cumsum([0] + [len(x[1]) + 1 for x in toks])
    ts = [x[2] for x in toks] + [t1]
    for k, w_ in enumerate(sw):
        f = lens[k] / lens[-1] * tl[-1]; j = min(len(toks) - 1, int(np.searchsorted(tl, f, 'right') - 1))
        st = toks[j][2] + (f - tl[j]) / max(1, tl[j + 1] - tl[j]) * (toks[j][3] - toks[j][2])
        WORDS.append((li, w_, st))
def w(word, k=0):
    hits = [x for x in WORDS if x[1].lower().strip('.,?!:;’\'').startswith(word.lower())]; return hits[k][2]
T_END = 13.1

# ---------------------------------------------------------------- hero puppet (cobaye) + face
L = build_layers(Image.open('/tmp/mt/tt_rig.png'), SPEC); P = Puppet(L, SPEC, EYES); FC = Face(L['head'], FACE)
REST = {'l_up': 18, 'r_up': -18, 'l_lo': 12, 'r_lo': -12}
tr = Track(REST); EMO = []
def emo(a, b, e): EMO.append((a, b, e))
# P01 hook: hiccup jolt (shoulders up, head back, hand to chest) on "hoquet" and a smaller one before
for tj, k in ((.75, .6), (w('hoquet'), 1.0)):
    tr.at(tj - .12, {}, 'inout'); tr.at(tj, {'ry': -22 * k, 'l_up': 30 * k, 'r_up': -30 * k, 'head': -9 * k, 'torso': -3 * k}, 'out')
    tr.at(tj + .3, {'ry': 4, 'l_up': 18, 'r_up': -18, 'head': 0, 'torso': 0}, 'back')
emo(0, 2.4, 'surprised')
# P03 the hero enters from the right (real steps), stops, points at the dome on "diaphragme"
tE = 5.85; stride = 90; x = 520; k = 0
tr.at(tE - .01, {'rx': 520, 'lfx': 520, 'rfx': 520}, 'inout')
while x > 0:
    s = 'l' if k % 2 == 0 else 'r'; x2 = max(0, x - stride); t0 = tE + .26 * k
    tr.at(t0 + .13, {s + 'fy': -34, s + 'fx': (x + x2) / 2 - 20, 'rx': (x + x2) / 2}, 'inout')
    tr.at(t0 + .26, {s + 'fy': 0, s + 'fx': x2, 'rx': x2}, 'inout'); x = x2; k += 1
tr.end = tE + .26 * k
a, r = pose_at(P, tr, tr.end); P.arm_ik(a, r, 'l', (-330, 120))
tr.gesture(0, .3, {'l_up': a['l_up'], 'l_lo': a['l_lo'], 'head': 10, 'torso': 3}, 'cubic', hold=.8, on=w('diaphragme') + .45)
emo(5.8, 7.0, 'curious')
# "C'est lui qui te fait respirer" -> big breath in (shoulders up, chest out) then out
tr.gesture(0, .5, {**REST, 'ry': -10, 'torso': -2, 'head': -6, 'l_up': 26, 'r_up': -26}, 'inout', antic=0, hold=.3, on=w('respirer') + .2)
tr.gesture(0, .5, {**REST, 'ry': 0, 'torso': 0, 'head': 0}, 'inout', antic=0)
emo(7.0, 9.4, 'happy')
# P04 "d'un coup" -> hiccup jolt with hand on chest, eyes wide
tC = w('coup')
a, r = pose_at(P, tr, tC); G = P.fk(a, r); chest = P.point(G, 'torso', (250, 300)); a2 = dict(a); P.arm_ik(a2, r, 'r', chest)
tr.gesture(0, .25, {'r_up': a2['r_up'], 'r_lo': a2['r_lo']}, 'cubic', hold=1.0, on=tC - .5)
tr.at(tC - .06, {}, 'inout'); tr.at(tC + .05, {'ry': -30, 'head': -10, 'l_up': 40, 'torso': -4}, 'out'); tr.at(tC + .4, {'ry': 6, 'head': 0, 'l_up': 18, 'torso': 0}, 'back')
emo(9.4, 12.2, 'worried'); emo(12.2, T_END, 'surprised')
BL = blink_times(T_END, 4)

def hero(t, scale, at, flip=False):
    """render the puppet; `at` = screen position of the point between the feet (floor)"""
    a, r = pose_at(P, tr, t, knees=5, sway=6)
    e = next((x[2] for x in EMO if x[0] <= t < x[1]), 'neutral'); bl = 1.0 if any(0 <= t - b < .09 for b in BL) else 0.0
    talk = 0.0
    im, pad, G = P.render(a, r, head_tex=FC.draw(e, talk, bl))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.BILINEAR)
    x0 = at[0] - (pad + 255 + (0 if not flip else 0)) * scale; y0 = at[1] - (pad + 905) * scale
    return im, (int(x0), int(y0)), G, pad

# ---------------------------------------------------------------- cairo drawing helpers (anti-aliased vectors)
def surface(): s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)
def to_pil(s):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data()).copy(); al = a[..., 3:4].astype(np.float32)
    rgb = np.where(al > 0, a[..., :3] * 255.0 / np.maximum(al, 1), 0).clip(0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]), 'RGBA')
def bg(ctx, c1, c2, halo=None, hx_=.5, hy=.45, hr=.55, t=0):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *c1); g.add_color_stop_rgb(1, *c2); ctx.set_source(g); ctx.paint()
    if halo:
        k = 1 + .04 * math.sin(t * 2 * math.pi / 2.6)   # the glow pulses
        rg = cairo.RadialGradient(W * hx_, H * hy, 0, W * hx_, H * hy, W * hr * k)
        rg.add_color_stop_rgba(0, *halo, .55); rg.add_color_stop_rgba(1, *halo, 0); ctx.set_source(rg); ctx.paint()
def particles(ctx, t, n=36, col=C['cyan'], seed=3, alpha=.6, rmin=3, rmax=9, up=18):
    rng = np.random.RandomState(seed)
    for i in range(n):
        x = rng.uniform(0, W); y0 = rng.uniform(0, H); r = rng.uniform(rmin, rmax); sp = rng.uniform(.4, 1.2); ph = rng.uniform(0, 6.3)
        y = (y0 - t * up * sp) % H; xx = x + 10 * math.sin(t * .7 + ph)
        ctx.set_source_rgba(*col, alpha * (.6 + .4 * math.sin(t * 1.7 + ph))); ctx.arc(xx, y, r, 0, 2 * math.pi); ctx.fill()
def lobe(ctx, cx, cy, s, side):
    """one lung lobe as a smooth rounded shape (side=-1 left, +1 right)"""
    sx = side
    ctx.move_to(cx + sx * 20 * s, cy - 300 * s)
    ctx.curve_to(cx + sx * 140 * s, cy - 340 * s, cx + sx * 260 * s, cy - 150 * s, cx + sx * 250 * s, cy + 120 * s)
    ctx.curve_to(cx + sx * 245 * s, cy + 250 * s, cx + sx * 120 * s, cy + 280 * s, cx + sx * 40 * s, cy + 230 * s)
    ctx.curve_to(cx + sx * 10 * s, cy + 120 * s, cx + sx * 30 * s, cy - 120 * s, cx + sx * 20 * s, cy - 300 * s)
    ctx.close_path()
def lungs(ctx, t, cx, cy, s, appear, breath, draw_br):
    """subject: lungs = trachea + 2 lobes (left pops 3 frames before right) + bronchi drawing themselves"""
    if appear <= 0: return
    # trachea
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*C['white']); ctx.set_line_width(70 * s * appear); ctx.move_to(cx, cy - 560 * s); ctx.line_to(cx, cy - 250 * s); ctx.stroke()
    ctx.set_source_rgb(*C['cyan']); ctx.set_line_width(26 * s * appear); ctx.move_to(cx, cy - 560 * s); ctx.line_to(cx, cy - 250 * s); ctx.stroke(); ctx.restore()
    for side, delay in ((-1, 0), (1, 3)):
        k = back_out(((t - LUNG_T) * FPS - delay) / 9) if t > LUNG_T + delay / FPS else 0
        if k <= 0: continue
        ctx.save(); ox = cx + side * 30 * s
        ctx.translate(ox, cy); ctx.scale(k * (1 + .035 * breath), k * (1 + .05 * breath)); ctx.translate(-ox, -cy)
        lobe(ctx, ox, cy, s, side); ctx.set_source_rgb(*C['salmon']); ctx.fill_preserve(); ctx.clip()
        # one hard flat shadow on the outer side
        ctx.set_source_rgb(*C['dsalmon']); ctx.arc(ox + side * 330 * s, cy + 40 * s, 230 * s, 0, 2 * math.pi); ctx.fill()
        # bronchi tree drawing itself (progress 0..1)
        ctx.set_source_rgb(*C['red']); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        br = [((0, -250), (60, -130), 18), ((60, -130), (110, -10), 14), ((110, -10), (150, 120), 10), ((60, -130), (170, -170), 10),
              ((110, -10), (200, -40), 9), ((110, -10), (90, 150), 9), ((150, 120), (190, 200), 7), ((150, 120), (110, 220), 7)]
        for i, (p0, p1, lw) in enumerate(br):
            u = clamp01(draw_br * len(br) - i)
            if u <= 0: break
            x0_, y0_ = ox + side * p0[0] * s, cy + p0[1] * s; x1_, y1_ = ox + side * p1[0] * s, cy + p1[1] * s
            ctx.set_line_width(lw * s); ctx.move_to(x0_, y0_); ctx.line_to(x0_ + (x1_ - x0_) * u, y0_ + (y1_ - y0_) * u); ctx.stroke()
        ctx.restore()
def dome(ctx, t, cx, cy, s, appear, sq=1.0, eyes=0.0, wide=0.0, look=0.0, blink=0.0, tremble=0.0):
    """subject: diaphragm = orange dome (code), which BECOMES a character (eyes pop) ; sq = vertical squash"""
    if appear <= 0: return
    ctx.save(); cx += tremble * math.sin(t * 90) * 4
    ctx.translate(cx, cy); ctx.scale(appear * (2 - sq) ** .5, appear * sq); ctx.translate(-cx, -cy)
    wdt, hgt = 470 * s, 210 * s
    ctx.move_to(cx - wdt, cy + 30 * s); ctx.curve_to(cx - wdt, cy - hgt * 1.25, cx + wdt, cy - hgt * 1.25, cx + wdt, cy + 30 * s)
    ctx.curve_to(cx + wdt * .6, cy + 70 * s, cx - wdt * .6, cy + 70 * s, cx - wdt, cy + 30 * s); ctx.close_path()
    ctx.set_source_rgb(*C['orange']); ctx.fill_preserve(); ctx.save(); ctx.clip()
    ctx.set_source_rgb(*C['dorange']); ctx.rectangle(cx - wdt, cy - 10 * s, 2 * wdt, 120 * s); ctx.fill()     # flat shadow band
    ctx.set_source_rgba(1, 1, 1, .18); ctx.arc(cx - wdt * .45, cy - hgt * .55, 60 * s, 0, 2 * math.pi); ctx.fill()   # flat highlight
    ctx.restore()
    if eyes > 0:   # two eyes + small mouth, popping in (transformation)
        for ex in (-1, 1):
            ex_ = cx + ex * 95 * s; ey = cy - 95 * s; r = 34 * s * eyes * (1 + .35 * wide)
            ctx.set_source_rgb(*C['white']); ctx.save(); ctx.translate(ex_, ey); ctx.scale(1, max(.08, (1 - blink)) * 1.12); ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore(); ctx.fill()
            if blink < .6:
                ctx.set_source_rgb(*C['night']); ctx.arc(ex_ + look * 12 * s, ey + 4 * s, r * (.42 - .1 * wide), 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*C['red']); mo = 10 * s + 26 * s * wide
        ctx.save(); ctx.translate(cx, cy - 25 * s); ctx.scale(1, max(.25, mo / (22 * s))); ctx.arc(0, 0, 22 * s * eyes, 0, math.pi * (1 if wide < .3 else 2)); ctx.restore(); ctx.fill()
    ctx.restore()
def arrows(ctx, t, x, y0, y1, u, col=C['cyan']):
    """air arrows flowing down the trachea, the stroke draws itself"""
    if u <= 0: return
    ctx.save(); ctx.set_source_rgb(*col); ctx.set_line_width(16); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        ph = ((t * 1.4 + k / 3) % 1); yy = y0 + (y1 - y0) * ph; a = clamp01(u) * math.sin(math.pi * ph)
        ctx.set_source_rgba(*col, a); ctx.move_to(x - 34, yy - 30); ctx.line_to(x, yy); ctx.line_to(x + 34, yy - 30); ctx.stroke()
    ctx.restore()
def shock(ctx, cx, cy, u, r0=300, n=8, col=C['yellow']):
    if u <= 0 or u >= 1: return
    ctx.save(); ctx.set_source_rgba(*col, 1 - u); ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(n):
        a = 2 * math.pi * i / n + .2; r1 = r0 + 140 * ease_io(u); r2 = r1 + 90
        ctx.move_to(cx + r1 * math.cos(a), cy + r1 * math.sin(a)); ctx.line_to(cx + r2 * math.cos(a), cy + r2 * math.sin(a)); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- info layer (PIL): label with a self-drawing line, bubbles, titles, subtitles
def label(im, text, anchor, at, t0, t, col=(247, 228, 119), tcol=(30, 11, 70)):
    if t < t0: return
    d = ImageDraw.Draw(im); u = clamp01((t - t0) * FPS / 12)   # line draws in 12 frames, then the pill pops
    ax, ay = anchor; bx, by = at; x1 = ax + (bx - ax) * u; y1 = ay + (by - ay) * u
    d.ellipse((ax - 9, ay - 9, ax + 9, ay + 9), fill=(231, 231, 245)); d.line((ax, ay, x1, y1), fill=(231, 231, 245), width=6)
    k = pop(t, t0 + 12 / FPS)
    if k <= 0: return
    f = F(58 * k); tw = d.textlength(text, font=f); pw, ph = tw + 56 * k, 92 * k
    d.rounded_rectangle((bx - pw / 2, by - ph / 2, bx + pw / 2, by + ph / 2), radius=ph / 2, fill=col)
    d.text((bx - tw / 2, by - ph / 2 + 8 * k), text, font=f, fill=tcol)
def bubble(im, text, x, y, t0, t, t1=None):
    if t < t0 or (t1 and t > t1): return
    k = pop(t, t0) * (1 - (clamp01((t - t1 + .2) * 5) if t1 else 0)); d = ImageDraw.Draw(im)
    if k <= 0: return
    f = F(84 * k); tw = d.textlength(text, font=f); pw, ph = tw + 70 * k, 130 * k
    d.rounded_rectangle((x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2), radius=40 * k, fill=(231, 231, 245))
    d.polygon([(x - 30 * k, y + ph / 2 - 4), (x + 10 * k, y + ph / 2 - 4), (x - 40 * k, y + ph / 2 + 50 * k)], fill=(231, 231, 245))
    d.text((x - tw / 2, y - ph / 2 + 14 * k), text, font=f, fill=(30, 11, 70))
def hook_title(im, lines, t, alpha):
    if alpha <= .02: return
    Lr = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(Lr); y = 250; sizes = [150, 230]
    for i, ln in enumerate(lines):
        s = pop(t, .12 + .09 * i); sz = sizes[i] * s
        if s <= .02: continue
        f = F(sz); tw = d.textlength(ln, font=f)
        if tw > W - 90: f = F(sz * (W - 90) / tw); tw = d.textlength(ln, font=f)
        x = (W - tw) / 2; j = 8 * math.sin(t * 41 + i) if t < 2.0 else 0
        d.text((x - 12 + j, y), ln, font=f, fill=(0, 230, 255, 170), stroke_width=int(24 * s), stroke_fill=(0, 230, 255, 120))
        d.text((x + 12 - j, y), ln, font=f, fill=(255, 40, 160, 170), stroke_width=int(24 * s), stroke_fill=(255, 40, 160, 120))
        d.text((x, y), ln, font=f, fill=(200, 242, 90), stroke_width=int(24 * s), stroke_fill=(15, 7, 30))
        y += sz * 1.0
    if alpha < 1: Lr.putalpha(Lr.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(Lr)
def subtitle(im, t):
    cur = [x for x in WORDS if x[2] <= t];
    if not cur: return
    li = cur[-1][0]; idx = [i for i, x in enumerate(WORDS) if x[0] == li]; k = WORDS.index(cur[-1]) - idx[0]
    nxt = [x for x in WORDS if x[0] == li]; end = nxt[-1][2] + .6
    if t > end: return
    g = k // 3; words = [x[1] for x in nxt[g * 3:g * 3 + 3]]; txt = ' '.join(words)
    d = ImageDraw.Draw(im); f = F(60); tw = d.textlength(txt, font=f)
    d.text(((W - tw) / 2, H * .83), txt, font=f, fill=(231, 231, 245), stroke_width=6, stroke_fill=(15, 7, 30))

# ---------------------------------------------------------------- plans
LUNG_T = w('poumons') - .05; DOME_T = w('dôme') - .05; EYES_T = w('diaphragme'); RESP_T = w('respirer')
PLANS = [('hook', 0.0, 2.45), ('lungs', 2.45, 9.45), ('dome', 9.45, T_END)]
def plan_at(t): return next(p for p in PLANS if p[1] <= t < p[2]) if t < PLANS[-1][2] else PLANS[-1]

def draw_hook(t):
    s, ctx = surface(); bg(ctx, C['indigo'], C['night'], halo=C['vviolet'], hy=.62, hr=.75, t=t); particles(ctx, t, 30, C['cyan'], 5, .5)
    u = t / 2.45; shock(ctx, W * .5, H * .68, (t - w('hoquet')) * 1.8, r0=260, col=C['yellow'])
    im = to_pil(s)
    # hero extreme close-up, camera zooms OUT slowly (reveal), not in
    z = 3.1 - .45 * ease_io(u); him, p0, G, pad = hero(t, z, (W * .5, 1180 + 805 * z))
    im.alpha_composite(him, (p0[0], p0[1])) if True else None
    bubble(im, 'hic !', W * .8, H * .55, w('hoquet') + .02, t, 2.4)
    hook_title(im, ['POURQUOI TU AS', 'LE HOQUET ?'], t, 1 - clamp01((t - 1.95) / .4))
    return im

def draw_lungs(t):
    s, ctx = surface(); bg(ctx, C['night'], C['indigo'], halo=C['violet'], hy=.42, hr=.8, t=t); particles(ctx, t, 44, C['cyan'], 7, .45, 2, 7, 25)
    breath = math.sin(2 * math.pi * (t - 2.45) / 2.8) * .5
    if t > RESP_T - .2: breath = .5 + .9 * math.sin(math.pi * clamp01((t - RESP_T + .2) / 1.4))   # big breath on "respirer"
    cx, cy, sc = W * .5, H * .40 + drift(t, 0, 4, 2.6), 1.0
    lungs(ctx, t, cx, cy, sc, 1.0 if t >= LUNG_T else 0.0, breath, clamp01((t - LUNG_T - .2) / .7))
    # diaphragm dome rises in under the lungs on "dôme" (pop) ; moves DOWN when breathing in
    dy = 60 * max(0, breath - .3) if t > RESP_T - .2 else 8 * breath
    ap = pop(t, DOME_T); bl = 1.0 if any(0 <= t - b < .09 for b in BL) else 0.0
    dome(ctx, t, cx + drift(t, 1.3, 3, 2.1), H * .62 + dy, 1.0, ap, 1.0 - .06 * max(0, breath - .3), eyes=pop(t, EYES_T, 8), look=-.7 if t > EYES_T + .8 else 0, blink=bl)
    arrows(ctx, t, cx, H * .40 - 560, H * .40 - 260, clamp01((t - RESP_T + .1) * 3) * (1 - clamp01((t - RESP_T - 1.3) * 3)))
    im = to_pil(s)
    label(im, 'Diaphragme', (W * .5 - 300, H * .62), (W * .26, H * .73), EYES_T + .1, t)
    if t >= 5.8:   # the cobaye walks in from the right, cut by the frame edge, points at the dome
        him, p0, G, pad = hero(t, .95, (W * .80, H * 1.01)); im.alpha_composite(him, p0)
    return im

def draw_dome(t):
    s, ctx = surface(); bg(ctx, C['indigo'], C['violet'], halo=C['magenta'], hy=.55, hr=.7, t=t); particles(ctx, t, 30, C['yellow'], 11, .35, 2, 6, 12)
    tC = w('coup'); u = (t - tC)
    sq = 1.0
    if 0 <= u < .6: sq = 1 - .18 * math.sin(math.pi * clamp01(u / .12)) if u < .12 else 1 + .06 * math.exp(-8 * (u - .12)) * math.sin((u - .12) * 30)
    trem = clamp01((t - w('contracte')) * 2) * (1 if t < tC else 0)
    shake = (8 * math.sin(t * 120), 8 * math.cos(t * 97)) if 0 <= u < 3 / FPS else (0, 0)
    bl = 1.0 if any(0 <= t - b < .09 for b in BL) else 0.0
    dome(ctx, t, W * .5 + shake[0], H * .46 + shake[1] + drift(t, .4, 4, 2.2), 1.15, 1.0, sq, eyes=1.0, wide=1.0 if u > 0 else .0,
         look=.6 * math.sin(t * 2.2) if t < w('contracte') else 0, blink=bl if u < 0 else 0, tremble=trem)
    shock(ctx, W * .5, H * .41, u * 2.2, r0=400, col=C['yellow'])
    im = to_pil(s)
    him, p0, G, pad = hero(t, 1.3, (W * .2, H * 1.2)); im.alpha_composite(him, p0)
    bubble(im, 'HIC !', W * .48, H * .6, tC + .03, t)
    return im

def frame(t):
    p = plan_at(t)
    im = {'hook': draw_hook, 'lungs': draw_lungs, 'dome': draw_dome}[p[0]](t)
    # transition hook -> lungs: iris that opens from the hero's chest (8 frames)
    if p[0] == 'lungs' and t < 2.45 + 8 / FPS:
        prev = draw_hook(2.44); u = ease_io((t - 2.45) * FPS / 8); r = int(60 + 1300 * u)
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W * .5 - r, H * .62 - r, W * .5 + r, H * .62 + r), fill=255)
        prev.paste(im, (0, 0), m); im = prev
    subtitle(im, t)
    return im.convert('RGB')

def audio(path):
    sys.path.insert(0, '/home/claude/ton-corps-si-videos/scripts'); from pad import pad_mood, ambience, SR
    n = int(T_END * SR); mix = np.zeros(n)
    voice = np.zeros(n)
    for f, t0 in WJ['files']:
        a = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', '0', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-']), np.float32)
        i = int(t0 * SR); e = min(n, i + len(a)); voice[i:e] += a[:e - i]
    env = np.convolve(np.abs(voice), np.ones(int(.25 * SR)) / int(.25 * SR), 'same'); duck = np.where(env > .01, .045, .085)   # bed lower under the voice, higher in the gaps (never silence)
    duck = np.convolve(duck, np.ones(int(.2 * SR)) / int(.2 * SR), 'same')
    bed = pad_mood(T_END, 'curieux')[:n] * duck + ambience(T_END, 'vent')[:n] * duck * .25
    rng = np.random.RandomState(1)
    def blip(t, f0=900, d=.12, g=.18):
        k = int(d * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * (f0 + 1200 * x / d) * x) * np.exp(-x * 40) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def whoosh(t, d=.3, g=.14):
        k = int(d * SR); s_ = np.convolve(rng.normal(0, 1, k), np.ones(30) / 30, 'same') * np.sin(np.pi * np.arange(k) / k) * g; i = int(max(0, t) * SR); mix[i:i + k] += s_[:max(0, n - i)]
    def thump(t, g=.45):
        k = int(.18 * SR); x = np.arange(k) / SR; s_ = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 25) * g; i = int(t * SR); mix[i:i + k] += s_[:max(0, n - i)]
    # ~40 events / min: only the important ones
    thump(.75, .3); thump(w('hoquet')); whoosh(2.4); blip(LUNG_T, 700); blip(DOME_T, 600); blip(EYES_T, 1100, g=.12); whoosh(RESP_T - .1, .6, .1)
    whoosh(9.4); thump(w('coup'), .6); blip(w('coup') + .03, 1300, g=.12)
    out = voice + bed * .55 + mix
    out = out / (np.abs(out).max() + 1e-9) * .9
    import soundfile as sf; sf.write(path, out.astype(np.float32), SR)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sheet'
    if mode == 'sheet':
        ts = [float(x) for x in sys.argv[2].split(',')]; tiles = [frame(t).resize((270, 480)) for t in ts]
        sh = Image.new('RGB', (270 * len(tiles), 480))
        for k, tl in enumerate(tiles): sh.paste(tl, (270 * k, 0))
        sh.save('/tmp/pp/h10.jpg', quality=85); print('ok')
    else:
        vw = cv2.VideoWriter('/tmp/pp/h10_v.mp4', cv2.VideoWriter_fourcc(*'mp4v'), FPS, (W, H))
        for i in range(int(T_END * FPS)): vw.write(cv2.cvtColor(np.array(frame(i / FPS)), cv2.COLOR_RGB2BGR))
        vw.release(); audio('/tmp/pp/h10.wav')
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/pp/h10_v.mp4', '-i', '/tmp/pp/h10.wav', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '/home/claude/Hoquet_v2_10s.mp4'])
        print('video ok')
