"""Hero with RUBBER-HOSE limbs (cairo): arms and legs are curved tubes (quadratic Bezier shoulder->elbow->wrist) that bend
round at the elbow/knee, same colour and shadow as the hoodie / trousers. Torso, pelvis, head, hands and shoes stay image
layers (cut-out). The face is a CLEAN skin head (features painted out with the flat skin colour, no inpainting) and the
eyes, brows and mouth are drawn in code every frame (4x supersampled), brows always in front of the hair.
Poses come from a small library of designed key poses (asymmetric), the rig only interpolates between them."""
import math, numpy as np, cv2, cairo
from PIL import Image, ImageDraw
from puppet import TREE, R2, Puppet, build_layers, bleed, LIMITS

SLEEVE = (168, 145, 223); SLEEVE_D = (140, 112, 200); CUFF = (150, 125, 210)
PANTS = (0, 74, 69); PANTS_D = (0, 56, 52)
SKIN = (247, 158, 116); HAIR = (60, 42, 30); LIP = (95, 20, 25)

def _c(c): return tuple(v / 255 for v in c)

class HoseHero:
    def __init__(self, img, S, eyes_pos, brow_y, mouth):
        # smooth the torso / pelvis outlines (no jagged flank) before building layers
        self.L = build_layers(img, S); self.S = S; self.J = {k: np.array(v, float) for k, v in S['J'].items()}
        for n in ('torso', 'pelvis'):
            arr, off = self.L[n]; a = arr[..., 3].astype(np.float32)
            a = cv2.GaussianBlur(a, (0, 0), 1.6); arr = arr.copy(); arr[..., 3] = np.where(a > 128, 255, np.clip((a - 64) * 4, 0, 255)).astype(np.uint8)
            self.L[n] = (bleed(arr), off)
        self.P = Puppet(self.L, S)
        # clean head: paint eyes, brows and mouth with the flat skin colour (the art is flat: no stain)
        arr, (x0, y0) = self.L['head']; im = Image.fromarray(arr.copy()); d = ImageDraw.Draw(im)
        for (ex, ey, rx, ry) in eyes_pos: d.ellipse((ex - x0 - rx - 5, ey - y0 - ry - 5, ex - x0 + rx + 5, ey - y0 + ry + 4), fill=SKIN + (255,))
        d.line([(216 - x0, 84 - y0), (226 - x0, 79 - y0), (238 - x0, 79 - y0)], fill=SKIN + (255,), width=11)   # old left brow (right of the hair lock)
        d.line([(256 - x0, 75 - y0), (271 - x0, 70 - y0), (288 - x0, 75 - y0)], fill=SKIN + (255,), width=11)
        mx, my = mouth; d.ellipse((mx - x0 - 14, my - y0 - 8, mx - x0 + 14, my - y0 + 8), fill=SKIN + (255,))
        self.head_blank = np.array(im); self.eyes = eyes_pos; self.brow_y = brow_y; self.mouth = mouth; self.hx0, self.hy0 = x0, y0
        self.rest_fore = {s: math.atan2(*(self.J[s + '_wri'] - self.J[s + '_elb'])[::-1]) for s in 'lr'}
        for s in 'lr':   # hands: keep only the skin (drop the cuff texture disc), the tube draws the cuff
            arr, off = self.L[s + '_hand']; arr = arr.copy(); rgb = arr[..., :3].astype(int)
            sleeve = (rgb[..., 2] > rgb[..., 0] + 10); arr[sleeve, 3] = 0; self.L[s + '_hand'] = (bleed(arr), off)

    def face(self, e, talk=0.0, blink=0.0, look=(0, 0)):
        """e: dict raise_ (px), tilt (+ worried / - angry), mouth, eye (openness), all already eased by the caller"""
        K = 4; base = self.head_blank; Hh, Ww = base.shape[:2]; x0, y0 = self.hx0, self.hy0
        ov = Image.new('RGBA', (Ww * K, Hh * K), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        def P_(x, y): return ((x - x0) * K, (y - y0) * K)
        op = max(0.0, min(1.15, e['eye'])) * (1 - blink)
        for i, (ex, ey, rx, ry) in enumerate(self.eyes):
            if op > .12:   # white almond + iris/pupil + highlight
                a = P_(ex - rx, ey - ry * op); b = P_(ex + rx, ey + ry * op); d.ellipse(a + b, fill=(250, 250, 252, 255))
                px, py = ex + look[0] * 3 + (2 if i == 0 else 1), ey + look[1] * 2 + 1; pr = 6.3 * min(1, op + .2)
                d.ellipse(P_(px - pr, py - pr) + P_(px + pr, py + pr), fill=(20, 12, 14, 255))
                d.ellipse(P_(px + 1, py - 4) + P_(px + 3.6, py - 1.4), fill=(255, 255, 255, 255))
            else:          # closed: a soft lash line
                d.line([P_(ex - rx, ey + 1), P_(ex, ey + 3), P_(ex + rx, ey + 1)], fill=(70, 35, 30, 255), width=3 * K, joint='curve')
            # brow: thin rounded filled shape (~1/3 eye height), ~1 eye height above the eye, IN FRONT of the hair
            up = e['raise_']; t = e['tilt']; inner = 1 if i == 0 else -1          # left eye's inner end is on the right
            by = self.brow_y[i] - up; th = 3.4
            xa, xb = ex - rx - 2, ex + rx + 2
            ya = by - (t if inner == -1 else -t * .4); yb = by - (t if inner == 1 else -t * .4); ym = by - 2.5 - t * .2
            pts = [P_(xa, ya), P_((xa + xb) / 2, ym), P_(xb, yb)]
            d.line(pts, fill=HAIR + (255,), width=int(th * K), joint='curve')
            for p in (pts[0], pts[2]): d.ellipse((p[0] - th * K / 2, p[1] - th * K / 2, p[0] + th * K / 2, p[1] + th * K / 2), fill=HAIR + (255,))
        mx, my = self.mouth; m = e['mouth']; o = talk
        if m in ('o', 'neutral', 'flat') or o > .15:
            wv = {'o': 6, 'neutral': 7, 'flat': 8}.get(m, 7) + 2 * o; hv = (1.4 if m == 'flat' else 2.6) + 6 * o + (2 if m == 'o' else 0)
            d.ellipse(P_(mx - wv, my - hv) + P_(mx + wv, my + hv), fill=LIP + (255,))
            if hv > 5: d.ellipse(P_(mx - wv * .6, my + hv * .2) + P_(mx + wv * .6, my + hv * .85), fill=(214, 92, 92, 255))
        elif m == 'smile': d.chord(P_(mx - 10, my - 6) + P_(mx + 10, my + 6), 0, 180, fill=LIP + (255,))
        elif m == 'worried': d.arc(P_(mx - 8, my - 1) + P_(mx + 8, my + 8), 200, 340, fill=LIP + (255,), width=3 * K)
        im = Image.fromarray(base.copy()); im.alpha_composite(ov.resize(im.size, Image.LANCZOS))
        return bleed(np.array(im), 3)

    # ---------------------------------------------------------------- tubes
    @staticmethod
    def _tube(ctx, p0, p1, p2, w0, w1, col, shadow, side=1, cuff=None, cap0=True):
        """quadratic Bezier through p1 (the joint) ; half width w0 -> w1 ; flat shadow strip on one side ; round ends"""
        p0, p1, p2 = map(np.asarray, (p0, p1, p2)); c = 2 * p1 - (p0 + p2) / 2
        ts = np.linspace(0, 1, 28); pts = [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * c + t * t * p2 for t in ts]
        tan = [2 * (1 - t) * (c - p0) + 2 * t * (p2 - c) for t in ts]
        nrm = [np.array([-v[1], v[0]]) / (np.linalg.norm(v) + 1e-9) for v in tan]; ws = [w0 + (w1 - w0) * t for t in ts]
        def poly(a, b):
            ctx.new_path(); ctx.move_to(*(pts[0] + nrm[0] * ws[0] * a))
            for p, n, w_ in zip(pts, nrm, ws): ctx.line_to(*(p + n * w_ * a))
            for p, n, w_ in zip(pts[::-1], nrm[::-1], ws[::-1]): ctx.line_to(*(p + n * w_ * b))
            ctx.close_path()
        if cap0: ctx.set_source_rgb(*_c(col)); ctx.arc(*pts[0], ws[0], 0, 2 * math.pi); ctx.fill()
        ctx.set_source_rgb(*_c(col)); poly(-1, 1); ctx.fill()
        ctx.set_source_rgb(*_c(shadow)); poly(side * .35, side * 1.0); ctx.fill()
        ctx.set_source_rgb(*_c(col)); ctx.arc(*pts[-1], ws[-1] * .98, 0, 2 * math.pi); ctx.fill()
        if cuff:   # cuff band at the wrist end
            k0 = 23; ctx.set_source_rgb(*_c(cuff)); ctx.new_path()
            ctx.move_to(*(pts[k0] + nrm[k0] * ws[k0] * 1.08))
            for p, n, w_ in zip(pts[k0:], nrm[k0:], ws[k0:]): ctx.line_to(*(p + n * w_ * 1.08))
            for p, n, w_ in zip(pts[k0:][::-1], nrm[k0:][::-1], ws[k0:][::-1]): ctx.line_to(*(p - n * w_ * 1.08))
            ctx.close_path(); ctx.fill()
        return pts[-1], tan[-1]

    def render(self, ang, root, face_rgba, hands=None, shoulder_up=(0, 0), scale=1.0, squash=(1.0, 1.0), pad=340):
        """returns RGBA image of the whole hero at `scale`, and the screen offset of rest point (0,0)."""
        P = self.P; G = P.fk(ang, root); Hc, Wc = int((self.S['H'] + 2 * pad) * scale), int((self.S['W'] + 2 * pad) * scale)
        def S_(p): return ((p[0] + pad) * scale, (p[1] + pad) * scale)
        def img_layers(names, swap=None, head=None):
            im, _, _ = P.render(ang, root, order=names, pad=pad, swap=swap, head_tex=head)
            return im.resize((Wc, Hc), Image.BILINEAR) if scale != 1 else im
        out = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
        # 1. legs (tubes) + shoes
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wc, Hc); ctx = cairo.Context(sf)
        for s, side in (('l', 1), ('r', -1)):
            hip = P.point(G, 'pelvis', self.J[s + '_hip']); kn = P.point(G, s + '_th', self.J[s + '_kne']); an = P.point(G, s + '_sh', self.J[s + '_ank'])
            self._tube(ctx, S_(hip), S_(kn), S_(an + np.array([0, -6])), 44 * scale, 31 * scale, PANTS, PANTS_D, side)
        out.alpha_composite(_cairo_pil(sf)); out.alpha_composite(img_layers(['l_foot', 'r_foot']))
        # 2. pelvis + torso
        out.alpha_composite(img_layers(['pelvis', 'torso']))
        # 3. head (behind the arms so a hand can come in front of the face)
        out.alpha_composite(img_layers(['head'], head=face_rgba))
        # 4. arms (tubes) + hands (image layers placed on the wrist, rotated with the tube end)
        for s, side in (('r', -1), ('l', 1)):
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wc, Hc); ctx = cairo.Context(sf)
            sh = P.point(G, 'torso', self.J[s + '_sho']) + np.array([0, -shoulder_up[0 if s == 'l' else 1]])
            el = P.point(G, s + '_up', self.J[s + '_elb']); wr = P.point(G, s + '_lo', self.J[s + '_wri'])
            end, tan = self._tube(ctx, S_(sh), S_(el), S_(wr), 37 * scale, 26 * scale, SLEEVE, SLEEVE_D, side, cuff=CUFF)
            hand = (hands or {}).get(s) or self.L[s + '_hand']; arr, (x0, y0) = hand
            rot = math.atan2(tan[1], tan[0]) - self.rest_fore[s]; Rm = R2(math.degrees(rot)); wrest = self.J[s + '_wri']
            back = -np.array(tan) / (np.linalg.norm(tan) + 1e-9) * 14 * scale      # hand base tucked under the cuff
            M = np.zeros((2, 3)); M[:, :2] = Rm * scale; M[:, 2] = (Rm @ (np.array([x0, y0], float) - wrest)) * scale + np.array(end) + back
            lay = cv2.warpAffine(arr, M, (Wc, Hc), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            out.alpha_composite(Image.fromarray(lay))           # hand under the cuff
            out.alpha_composite(_cairo_pil(sf))
        if squash != (1.0, 1.0):   # whole-body squash / stretch around the feet
            sx, sy = squash; fx, fy = S_((255 + root[0], 905))
            big = out.resize((int(Wc * sx), int(Hc * sy)), Image.BILINEAR); o2 = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
            o2.paste(big, (int(fx - fx * sx), int(fy - fy * sy)), big); out = o2
        return out, pad

def _cairo_pil(sf):
    h, w = sf.get_height(), sf.get_width(); a = np.ndarray((h, w, 4), np.uint8, sf.get_data()).copy(); al = a[..., 3:4].astype(np.float32)
    rgb = np.where(al > 0, a[..., :3] * 255.0 / np.maximum(al, 1), 0).clip(0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], a[..., 3]]), 'RGBA')
