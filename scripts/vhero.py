"""Hero drawn ENTIRELY in code (cairo vectors, flat fills, no outlines) - look of the « Ton corps si » cobaye:
brown hair block with one light facet, lilac hoodie, green trousers, white sneakers. Head ~ 1/6 of the body.
Rubber-hose arms/legs of constant width, 5 hand drawings, almond eyes, thin filled brows (always in front of the hair),
simple mouths, blinks. Torso leans (+-8 deg, slight shear) and twists (fake 3/4: features slide), shoulders rise,
hair and hood follow with a delay (spring). Everything is driven by a dict of channels (see REST)."""
import math, numpy as np, cairo

def hx(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
COL = dict(skin=hx('#F3A27F'), skin_d=hx('#DE8763'), hair=hx('#4A2E22'), hair_l=hx('#6B4433'), hood=hx('#A991E0'), hood_d=hx('#8B72CF'),
           hood_dd=hx('#7559BE'), pants=hx('#1F7A5C'), pants_d=hx('#17604A'), shoe=hx('#E7E7F5'), sole=hx('#9AA0C8'), eye=hx('#F4F4FA'),
           iris=hx('#2A1A14'), lip=hx('#8E2A2A'), mouth_in=hx('#5A1418'), tongue=hx('#D96A6A'), string=hx('#E7E7F5'))
# rest skeleton (world units, feet on y = 900, height 900, head ~150)
SK = dict(waist=(0, 470), neck=(0, 238), sho=(92, 262), hip=(38, 488), head_c=(0, 150), foot_y=900)
L_UP, L_LO, L_TH, L_SH = 150, 136, 198, 198
REST = dict(lean=0.0, tw=0.0, head=0.0, l_a=12, l_b=-10, r_a=10, r_b=6, shl=0.0, shr=0.0, rx=0.0, ry=0.0, sqx=1.0, sqy=1.0,
            lfx=0.0, lfy=0.0, rfx=0.0, rfy=0.0)

def R(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])

def arm_dirs(a, b, sgn):
    """a = upper-arm angle from straight down (+ = outward/up), b = elbow bend (+ outward/up, - folds towards the body)"""
    d1 = np.array([sgn * math.sin(math.radians(a)), math.cos(math.radians(a))]); a2 = a + b
    d2 = np.array([sgn * math.sin(math.radians(a2)), math.cos(math.radians(a2))]); return d1, d2

def hose(ctx, pts_ctrl, wdt, col, shadow, side=1, cap=True, cuff=None, through=True):
    """rubber hose: quadratic Bezier through the middle joint, CONSTANT width, flat shadow strip, round ends"""
    p0, p1, p2 = map(np.asarray, pts_ctrl); c = 2 * p1 - (p0 + p2) / 2 if through else p1
    ts = np.linspace(0, 1, 30); P = np.array([(1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t * t * p2 for t in ts])
    T = np.array([2 * (1 - t) * (c - p0) + 2 * t * (p2 - c) for t in ts]); N = np.stack([-T[:, 1], T[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    def band(a, b, k0=0, k1=30):
        ctx.new_path(); ctx.move_to(*(P[k0] + N[k0] * wdt * a))
        for k in range(k0, k1): ctx.line_to(*(P[k] + N[k] * wdt * a))
        for k in range(k1 - 1, k0 - 1, -1): ctx.line_to(*(P[k] + N[k] * wdt * b))
        ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*col)
    if cap: ctx.arc(*P[0], wdt, 0, 2 * math.pi); ctx.fill()
    band(-1, 1); ctx.arc(*P[-1], wdt * .98, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*shadow); band(side * .4, side * 1.0)
    if cuff: ctx.set_source_rgb(*cuff); band(-1.06, 1.06, 25, 30)
    return P[-1], T[-1]

def rrect(ctx, x, y, w, h, r, col):
    ctx.set_source_rgb(*col); ctx.new_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path(); ctx.fill()

def hand(ctx, pos, tan, kind, scale=1.0, mirror=1):
    """5 hand drawings in a local frame: x along the forearm (fingers forward), y across. ~ face length"""
    ctx.save(); ctx.translate(*pos); ctx.rotate(math.atan2(tan[1], tan[0])); ctx.scale(scale, scale * mirror)
    ctx.set_source_rgb(*COL['skin'])
    def rr(x, y, w, h, r):
        ctx.new_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path(); ctx.fill()
    if kind in ('open', 'belly'):
        rr(-6, -24, 54, 48, 18)                                   # palm
        for i, (dy, ln) in enumerate(((-17, 44), (-6, 50), (5, 48), (16, 40))): rr(38, dy - 5, ln, 11, 5.5)   # 4 fingers
        ctx.save(); ctx.translate(14, -22); ctx.rotate(-.9 if kind == 'open' else -.4); rr(0, -6, 40, 12, 6); ctx.restore()   # thumb
    elif kind == 'point':
        rr(-6, -22, 56, 46, 20); rr(40, -20, 58, 12, 6)          # fist + index forward
        ctx.save(); ctx.translate(16, -20); ctx.rotate(-.5); rr(0, -6, 30, 12, 6); ctx.restore()
    elif kind == 'fist':
        rr(-6, -24, 62, 48, 22); ctx.set_source_rgb(*COL['skin_d']); ctx.set_line_width(3)
        for dy in (-10, 2, 14): ctx.new_path(); ctx.move_to(44, dy); ctx.line_to(54, dy); ctx.stroke()
    elif kind == 'hip':                                           # mitten folded on the hip
        rr(-6, -22, 58, 44, 20); ctx.save(); ctx.translate(30, -20); ctx.rotate(-1.2); rr(0, -6, 26, 12, 6); ctx.restore()
    ctx.restore()

class VHero:
    def __init__(self):
        self.prev = []   # history of channel dicts for delayed hair / hood

    def draw(self, ctx, ch, face, origin=(0, 0), scale=1.0, hands=('open', 'open'), t=0.0, hist=None):
        """ch: channels ; face: dict(brow_up, brow_tilt, eye_open, mouth, mouth_open, look) ; origin = screen point of the feet centre"""
        c = {**REST, **ch}; ctx.save(); ctx.translate(origin[0], origin[1])
        ctx.scale(scale * c['sqx'], scale * c['sqy']); ctx.translate(c['rx'], -900 + c['ry'])     # world: feet on y=900
        fy = SK['foot_y']; pel = np.array(SK['waist'], float) + [0, 18]
        # ---------------- legs (IK, knees bend outward a bit), shoes
        for s, sgn in (('l', -1), ('r', 1)):
            hip = np.array([sgn * SK['hip'][0], SK['hip'][1]], float)
            foot = np.array([sgn * 48 + c[s + 'fx'] - c['rx'], fy - 34 + c[s + 'fy'] - c['ry']], float)
            v = foot - hip; d = min(np.linalg.norm(v), L_TH + L_SH - 1); base = math.atan2(v[1], v[0])
            ang = math.acos(max(-1, min(1, (L_TH ** 2 + d * d - L_SH ** 2) / (2 * L_TH * d))))
            kne = hip + L_TH * np.array([math.cos(base - sgn * ang), math.sin(base - sgn * ang)])
            hose(ctx, (hip, kne, foot), 30, COL['pants'], COL['pants_d'], side=-sgn, through=False)
            ctx.save(); ctx.translate(*(foot + [0, 12])); ctx.scale(sgn, 1)      # toe points outward
            rrect(ctx, -26, -20, 74, 34, 15, COL['shoe']); rrect(ctx, -26, 8, 74, 9, 4, COL['sole']); ctx.restore()
        # ---------------- upper body frame: lean (+-8 deg) around the waist, slight shear, twist
        ctx.save(); w0 = np.array(SK['waist'], float); ctx.translate(*w0); ctx.rotate(math.radians(c['lean']))
        ctx.transform(cairo.Matrix(1, 0, math.tan(math.radians(c['lean'] * .35)), 1, 0, 0)); ctx.translate(*(-w0))
        tw = c['tw']                      # -1 .. 1 : fake turn, front details slide
        # hood (behind the head, delayed)
        hl = (hist or {}).get('hood', 0.0)
        ctx.save(); ctx.translate(0, 250); ctx.rotate(math.radians(hl)); ctx.translate(0, -250)
        ctx.set_source_rgb(*COL['hood_d']); ctx.new_path(); ctx.arc(tw * 6, 226, 78, math.pi * .95, math.pi * 2.05); ctx.close_path(); ctx.fill(); ctx.restore()
        # neck (skin, no line)
        ctx.set_source_rgb(*COL['skin_d']); ctx.rectangle(-22 + tw * 6, 200, 44, 70); ctx.fill()
        # torso: hoodie with rounded shoulders, slightly narrower at the waist
        shl, shr = c['shl'], c['shr']
        ctx.set_source_rgb(*COL['hood']); ctx.new_path(); ctx.move_to(-40, 246)
        ctx.curve_to(-88, 248 - shl * .3, -118, 262 - shl, -116, 310 - shl)
        ctx.curve_to(-112, 380, -100, 440, -96, 488); ctx.curve_to(-60, 500, 60, 500, 96, 488)
        ctx.curve_to(100, 440, 112, 380, 116, 310 - shr); ctx.curve_to(118, 262 - shr, 88, 248 - shr * .3, 40, 246); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*COL['hood_d']); ctx.new_path(); ctx.move_to(60 + tw * 10, 250); ctx.curve_to(110, 270 - shr, 114, 380, 96, 488); ctx.line_to(70 + tw * 10, 492); ctx.curve_to(84, 400, 82, 300, 60 + tw * 10, 250); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*COL['hood_dd']); ctx.rectangle(-96, 470, 192, 22); ctx.fill()           # hem band
        ctx.set_source_rgb(*COL['hood_d']); x0 = -52 + tw * 14; ctx.new_path(); ctx.move_to(x0, 392); ctx.line_to(x0 + 104, 392); ctx.line_to(x0 + 116, 456); ctx.line_to(x0 - 12, 456); ctx.close_path(); ctx.fill()  # kangaroo pocket
        ctx.set_source_rgb(*COL['hood_d']); ctx.new_path(); ctx.move_to(-46 + tw * 8, 244); ctx.curve_to(-20 + tw * 8, 286, 20 + tw * 8, 286, 46 + tw * 8, 244); ctx.line_to(36 + tw * 8, 240); ctx.curve_to(14, 268, -14, 268, -36 + tw * 8, 240); ctx.close_path(); ctx.fill()   # collar
        ctx.set_source_rgb(*COL['string']); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for sx in (-12, 12):
            sw = (hist or {}).get('hood', 0.0) * .6
            ctx.new_path(); ctx.move_to(sx + tw * 10, 270); ctx.line_to(sx + tw * 10 + sw, 318); ctx.stroke()
        # ---------------- head (rotation around the neck), hair follows with a delay
        hd = c['head']; hc = np.array(SK['head_c'], float) + [tw * 8, 0]
        ctx.save(); ctx.translate(0, 232); ctx.rotate(math.radians(hd)); ctx.translate(0, -232)
        hair_lag = (hist or {}).get('hair', 0.0)
        # back hair
        ctx.save(); ctx.translate(*hc); ctx.rotate(math.radians(hair_lag)); ctx.set_source_rgb(*COL['hair'])
        ctx.new_path(); ctx.arc(0, -8, 74, math.pi, 2 * math.pi); ctx.line_to(74, 30); ctx.line_to(-74, 30); ctx.close_path(); ctx.fill(); ctx.restore()
        # ears
        ctx.set_source_rgb(*COL['skin_d'])
        for ex in (-1, 1): ctx.new_path(); ctx.arc(hc[0] + ex * 66 - tw * 10 * ex, hc[1] + 8, 14, 0, 2 * math.pi); ctx.fill()
        # face (rounded, narrower chin)
        ctx.set_source_rgb(*COL['skin']); ctx.new_path(); ctx.move_to(hc[0] - 64, hc[1] - 10)
        ctx.curve_to(hc[0] - 66, hc[1] + 50, hc[0] - 30, hc[1] + 84, hc[0], hc[1] + 86)
        ctx.curve_to(hc[0] + 30, hc[1] + 84, hc[0] + 66, hc[1] + 50, hc[0] + 64, hc[1] - 10)
        ctx.curve_to(hc[0] + 60, hc[1] - 70, hc[0] - 60, hc[1] - 70, hc[0] - 64, hc[1] - 10); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*COL['skin_d']); ctx.new_path(); ctx.move_to(hc[0] + 40, hc[1] + 66); ctx.curve_to(hc[0] + 56, hc[1] + 46, hc[0] + 64, hc[1] + 20, hc[0] + 64, hc[1] - 10)
        ctx.curve_to(hc[0] + 66, hc[1] + 50, hc[0] + 30, hc[1] + 84, hc[0], hc[1] + 86); ctx.close_path(); ctx.fill()   # one flat shadow
        # front hair block with a light facet + fringe lock (delayed)
        ctx.save(); ctx.translate(*hc); ctx.rotate(math.radians(hair_lag * 1.3)); ctx.set_source_rgb(*COL['hair'])
        ctx.new_path(); ctx.move_to(-72, 6); ctx.curve_to(-80, -70, 40, -96, 74, -34); ctx.curve_to(80, -10, 72, 10, 66, 14)
        ctx.curve_to(58, -14, 40, -30, 18, -30); ctx.curve_to(6, -8, -20, 0, -34, -6); ctx.curve_to(-46, 6, -58, 12, -72, 6); ctx.close_path(); ctx.fill()
        ctx.set_source_rgb(*COL['hair_l']); ctx.new_path(); ctx.move_to(-30, -56); ctx.curve_to(-4, -72, 30, -70, 44, -56); ctx.curve_to(20, -60, -6, -56, -30, -46); ctx.close_path(); ctx.fill()
        ctx.restore()
        # ---------------- face features (drawn in front of the hair)
        fx = hc[0] + tw * 12 + face.get('look', (0, 0))[0] * 0
        eo = max(0.0, min(1.2, face['eye_open']))
        for i, ex in enumerate((-26, 26)):
            ex_ = fx + ex; ey = hc[1] + 6
            if eo > .15:     # small almond eye: white + iris + pupil highlight
                ctx.save(); ctx.translate(ex_, ey); ctx.set_source_rgb(*COL['eye']); ctx.new_path()
                ctx.move_to(-13, 0); ctx.curve_to(-6, -9 * eo, 6, -9 * eo, 13, -1); ctx.curve_to(6, 7 * eo, -6, 7 * eo, -13, 0); ctx.close_path(); ctx.fill()
                lx, ly = face.get('look', (0, 0)); ctx.set_source_rgb(*COL['iris']); ctx.arc(lx * 4, ly * 2, 5.6 * min(1, eo + .2), 0, 2 * math.pi); ctx.fill()
                ctx.set_source_rgb(1, 1, 1); ctx.arc(lx * 4 + 1.8, ly * 2 - 2.2, 1.6, 0, 2 * math.pi); ctx.fill(); ctx.restore()
            else:
                ctx.set_source_rgb(*COL['iris']); ctx.set_line_width(3); ctx.new_path(); ctx.move_to(ex_ - 12, ey + 1); ctx.curve_to(ex_ - 4, ey + 5, ex_ + 4, ey + 5, ex_ + 12, ey + 1); ctx.stroke()
            # brow: thin filled crescent, ~1 eye height above, hair colour, in front of the hair
            up = face['brow_up']; tl = face['brow_tilt'] * (1 if i == 1 else -1)   # + tilt: inner ends up (worried)
            by = ey - 20 - up; ctx.save(); ctx.translate(ex_, by); ctx.rotate(math.radians(tl * 2.2)); ctx.set_source_rgb(*COL['hair'])
            ctx.new_path(); ctx.move_to(-14, 2); ctx.curve_to(-6, -5, 6, -5, 14, 1); ctx.curve_to(6, -1, -6, -1, -14, 3); ctx.close_path(); ctx.fill(); ctx.restore()
        # nose: small rounded shape
        ctx.set_source_rgb(*COL['skin_d']); ctx.new_path(); ctx.arc(fx + 2, hc[1] + 32, 7, 0, 2 * math.pi); ctx.fill()
        # mouth
        m = face['mouth']; o = face.get('mouth_open', 0.0); my = hc[1] + 56
        ctx.set_source_rgb(*COL['lip'])
        if m == 'neutral' and o < .1: ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path(); ctx.move_to(fx - 10, my); ctx.curve_to(fx - 4, my + 2, fx + 4, my + 2, fx + 10, my); ctx.stroke()
        elif m == 'smile': ctx.new_path(); ctx.move_to(fx - 14, my - 3); ctx.curve_to(fx - 8, my + 11, fx + 8, my + 11, fx + 14, my - 3); ctx.curve_to(fx + 6, my + 1, fx - 6, my + 1, fx - 14, my - 3); ctx.close_path(); ctx.fill()
        elif m == 'worried': ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.new_path(); ctx.move_to(fx - 11, my + 4); ctx.curve_to(fx - 4, my - 3, fx + 4, my - 3, fx + 11, my + 4); ctx.stroke()
        else:   # 'o' or talking
            hgt = 5 + 10 * max(o, .5 if m == 'o' else 0); ctx.set_source_rgb(*COL['mouth_in']); ctx.save(); ctx.translate(fx, my + 2); ctx.scale(1, hgt / 8); ctx.arc(0, 0, 8, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.restore()   # head
        # ---------------- arms (rubber hose, constant width) + hands, drawn in front of the torso
        for s, sgn, kind in (('l', -1, hands[0]), ('r', 1, hands[1])):
            up = c['shl'] if s == 'l' else c['shr']
            sho = np.array([sgn * SK['sho'][0], SK['sho'][1] - up], float)
            d1, d2 = arm_dirs(c[s + '_a'], c[s + '_b'], sgn); elb = sho + d1 * L_UP; wri = elb + d2 * L_LO
            end, tan = hose(ctx, (sho, elb, wri), 25, COL['hood'], COL['hood_d'], side=sgn, cuff=COL['hood_dd'])
            hand(ctx, end - tan / (np.linalg.norm(tan) + 1e-9) * 6, tan, kind, 1.0, mirror=-sgn)
        ctx.restore()   # upper body
        ctx.restore()
