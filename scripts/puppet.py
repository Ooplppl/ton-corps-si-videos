"""Cut-out puppet (Kurzgesagt-like): the character is split into SEPARATE rigid layers (PNG) that only ROTATE around pivots.
No pixel deformation. Hidden areas are completed (torso drawn under the arms, round joint ends that overlap the neighbour).
Build: layers = build_layers(rgba, spec) ; Puppet(layers, spec).render(pose) -> RGBA frame.
Python + NumPy + OpenCV + PIL ; animation helpers (easing, anticipation, overlap, idle, blinks) come from rig.py."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw

def R2(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
def wrap(d): return (d + 180) % 360 - 180

# piece: parent, pivot joint (rotation centre, in rest image coords)
TREE = {'pelvis': (None, 'pelvis'), 'torso': ('pelvis', 'waist'), 'head': ('torso', 'neck'),
        'l_up': ('torso', 'l_sho'), 'l_lo': ('l_up', 'l_elb'), 'l_hand': ('l_lo', 'l_wri'),
        'r_up': ('torso', 'r_sho'), 'r_lo': ('r_up', 'r_elb'), 'r_hand': ('r_lo', 'r_wri'),
        'l_th': ('pelvis', 'l_hip'), 'l_sh': ('l_th', 'l_kne'), 'l_foot': ('l_sh', 'l_ank'),
        'r_th': ('pelvis', 'r_hip'), 'r_sh': ('r_th', 'r_kne'), 'r_foot': ('r_sh', 'r_ank')}
ORDER = ['l_foot', 'r_foot', 'l_sh', 'r_sh', 'l_th', 'r_th', 'pelvis', 'torso', 'head',
         'r_up', 'r_lo', 'r_hand', 'l_up', 'l_lo', 'l_hand']           # back -> front (default)
LIMITS = {'pelvis': (-12, 12), 'torso': (-25, 25), 'head': (-30, 30),
          'l_up': (-60, 170), 'r_up': (-170, 60), 'l_lo': (-150, 150), 'r_lo': (-150, 150),   # front view: the fold can show on either side; it never flips abruptly (passes through a straight arm)
          'l_hand': (-40, 40), 'r_hand': (-40, 40),
          'l_th': (-70, 70), 'r_th': (-70, 70), 'l_sh': (-140, 0), 'r_sh': (0, 140), 'l_foot': (-30, 30), 'r_foot': (-30, 30)}

def half_plane(shape, a, b, keep_left):
    """mask of pixels on one side of the infinite line a->b"""
    h, w = shape; ys, xs = np.mgrid[0:h, 0:w]
    s = (b[0] - a[0]) * (ys - a[1]) - (b[1] - a[1]) * (xs - a[0])
    return (s > 0) if keep_left else (s <= 0)

def poly_mask(shape, pts):
    m = np.zeros(shape, np.uint8); cv2.fillPoly(m, [np.int32(pts)], 1); return m.astype(bool)

def bleed(arr, it=6):
    """copy edge colours into the transparent pixels around a layer, so bilinear rotation never mixes in black
    (that black fringe is what drew a dark outline along every cut / rounded joint)"""
    a = arr[..., 3] > 0; rgb = arr[..., :3].astype(np.float32); m = a.astype(np.float32)
    k = np.ones((3, 3), np.float32)
    for _ in range(it):
        s_ = cv2.filter2D(rgb * m[..., None], -1, k); c = cv2.filter2D(m, -1, k)
        grow = (m == 0) & (c > 0); rgb[grow] = s_[grow] / c[grow][:, None]; m = np.maximum(m, grow.astype(np.float32))
    out = arr.copy(); out[..., :3] = rgb.clip(0, 255).astype(np.uint8); return out

def build_layers(img, S):
    """S: spec with joints J and piece polygons P (rest image coords). Returns {piece: (rgba array, (x0, y0))} with
    round overlap caps at each pivot and the torso completed under the shoulders."""
    A = np.array(img.convert('RGBA')); H, W = A.shape[:2]; alpha = A[..., 3] > 100; J = S['J']; out = {}
    # centre elbow / wrist / knee / ankle pivots across the limb, and measure the limb half-width there
    S['_hw'] = {}
    for pj, (aj, bj) in {'l_elb': ('l_sho', 'l_wri'), 'r_elb': ('r_sho', 'r_wri'), 'l_wri': ('l_elb', None), 'r_wri': ('r_elb', None),
                         'l_kne': ('l_hip', 'l_ank'), 'r_kne': ('r_hip', 'r_ank'), 'l_ank': ('l_kne', None), 'r_ank': ('r_kne', None)}.items():
        p = np.array(J[pj], float); d = (np.array(J[bj], float) - np.array(J[aj], float)) if bj else (p - np.array(J[aj], float))
        d /= np.linalg.norm(d) + 1e-9; nrm = np.array([-d[1], d[0]]); ext = []
        for sg in (1, -1):
            k = 0
            while k < 160:
                q = (p + sg * nrm * (k + 1)).astype(int)
                if not (0 <= q[0] < W and 0 <= q[1] < H) or not alpha[q[1], q[0]]: break
                k += 1
            ext.append(k)
        if min(ext) > 0 and pj not in S.get('keep_pivot', ()):
            J[pj] = tuple(p + nrm * (ext[0] - ext[1]) / 2)
        S['_hw'][pj] = (ext[0] + ext[1]) / 2
    for name, pts in S['P'].items():
        m = alpha & poly_mask((H, W), pts)
        m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0   # no thin whiskers
        # round the distal end of a limb around its child's pivot (no square corner sticking out when the child bends)
        ENDS = {'l_up': ('l_elb', 'l_wri'), 'r_up': ('r_elb', 'r_wri'), 'l_th': ('l_kne', 'l_ank'), 'r_th': ('r_kne', 'r_ank'),
                'l_lo': ('l_wri', None), 'r_lo': ('r_wri', None)}
        if name in ENDS:
            pj, ej = ENDS[name]; p = np.array(J[pj], float)
            d = (np.array(J[ej], float) - p) if ej else (p - np.array(J[{'l_wri': 'l_elb', 'r_wri': 'r_elb', 'l_ank': 'l_kne', 'r_ank': 'r_kne'}[pj]], float))
            d /= np.linalg.norm(d) + 1e-9
            r = max(8.0, S['_hw'].get(pj, 20) * 1.04); ys, xs = np.mgrid[0:H, 0:W]
            along = (xs - p[0]) * d[0] + (ys - p[1]) * d[1]; dist = np.hypot(xs - p[0], ys - p[1])
            m = m & ~((along > -.6 * r) & (dist > r))
        k, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
        if k > 2:   # stray bits of a neighbouring piece caught by the polygon are dropped
            big = st[1:, 4].max(); m = np.isin(lab, [i for i in range(1, k) if st[i, 4] >= .2 * big])
        lay = np.zeros((H, W, 4), np.uint8); lay[m] = A[m]
        col = np.median(A[m][:, :3], axis=0).astype(int) if m.any() else np.array([200, 200, 200])
        im = Image.fromarray(lay); d = ImageDraw.Draw(im, 'RGBA')
        # caps: round end at the piece's own pivot (and extra ones listed in the spec), drawn UNDER the real pixels
        caps = S.get('caps', {}).get(name, [])
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(base)
        dt = S.setdefault('_dt', cv2.distanceTransform(alpha.astype(np.uint8), cv2.DIST_L2, 5))
        par = TREE.get(name, (None,))[0]
        chain = poly_mask((H, W), pts) | (poly_mask((H, W), S['P'][par]) if par in S['P'] else False)
        for (x, y, r, *c) in caps:
            cc = tuple(c) if c else None
            jn = min(S.get('_hw', {}), key=lambda q: np.hypot(J[q][0] - x, J[q][1] - y)) if S.get('_hw') else None
            if jn and np.hypot(J[jn][0] - x, J[jn][1] - y) < 25: x, y = J[jn]; r = S['_hw'][jn] * 1.04   # cap = limb width, on the centred pivot
            else: r = max(6, min(r, .98 * dt[int(y), int(x)]))
            if cc is None:   # texture disc: real sleeve/trouser pixels around the joint, same shading, no outline
                disc = np.zeros((H, W), np.uint8); cv2.circle(disc, (int(round(x)), int(round(y))), int(round(r)), 1, -1)
                dm = (disc > 0) & alpha & chain; ba = np.array(base); ba[dm] = A[dm]; ba[dm, 3] = 255; base = Image.fromarray(ba); bd = ImageDraw.Draw(base)
            else: bd.ellipse((x - r, y - r, x + r, y + r), fill=cc + (255,))
        for poly, c in S.get('fill', {}).get(name, []):   # completion of hidden areas (e.g. torso under the sleeves)
            bd.polygon([tuple(p) for p in poly], fill=tuple(c if c else col) + (255,))
        if S.get('clip_caps', False):   # caps never stick out of the original silhouette at rest
            ba = np.array(base); ba[..., 3] = np.where(cv2.dilate(alpha.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0, ba[..., 3], 0); base = Image.fromarray(ba)
        base.alpha_composite(im); arr = np.array(base)
        ys, xs = np.where(arr[..., 3] > 0)
        if not len(xs): continue
        x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        y0b, x0b = max(0, y0 - 8), max(0, x0 - 8)
        out[name] = (bleed(arr[y0b:y1 + 8, x0b:x1 + 8].copy()), (int(x0b), int(y0b)))
    return out

class Puppet:
    def __init__(self, layers, S, eyes=None):
        self.L = layers; self.J = {k: np.array(v, float) for k, v in S['J'].items()}; self.S = S
        self.tex_closed = None
        if eyes and 'head' in layers:   # blink texture for the head layer
            arr, (x0, y0) = layers['head']; im = Image.fromarray(arr.copy()); d = ImageDraw.Draw(im)
            for (x, y, rx, ry) in eyes['pos']:
                x, y = x - x0, y - y0; d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=tuple(eyes['skin']) + (255,))
                d.line((x - rx, y + ry * .25, x + rx, y + ry * .25), fill=(70, 35, 30, 255), width=max(2, int(ry * .35)))
            self.tex_closed = np.array(im)

    @staticmethod
    def clamp(a):
        return {k: min(LIMITS.get(k, (-180, 180))[1], max(LIMITS.get(k, (-180, 180))[0], v)) for k, v in a.items()}

    def fk(self, ang, root=(0, 0)):
        """global (angle, pivot_cur, pivot_rest) of every piece; root moves the pelvis pivot"""
        G = {}
        for n in ['pelvis', 'torso', 'head', 'l_up', 'l_lo', 'l_hand', 'r_up', 'r_lo', 'r_hand',
                  'l_th', 'l_sh', 'l_foot', 'r_th', 'r_sh', 'r_foot']:
            par, pj = TREE[n]; rest = self.J[pj]
            if par is None: G[n] = (ang.get(n, 0), rest + np.array(root, float), rest)
            else:
                pth, pcur, prest = G[par]; G[n] = (pth + ang.get(n, 0), pcur + R2(pth) @ (rest - prest), rest)
        return G

    def point(self, G, piece, p_rest):
        th, cur, rest = G[piece]; return cur + R2(th) @ (np.array(p_rest, float) - rest)

    def leg_ik(self, ang, root, side, foot_target):
        """2-bone IK (thigh, shin) keeping the ankle on foot_target; knee always bends OUTWARD (never flips)"""
        G = self.fk(ang, root); hip = G[side + '_th'][1]
        L1 = np.linalg.norm(self.J[side + '_kne'] - self.J[side + '_hip']); L2 = np.linalg.norm(self.J[side + '_ank'] - self.J[side + '_kne'])
        v = np.array(foot_target, float) - hip; d = np.clip(np.linalg.norm(v), abs(L1 - L2) + 1, (L1 + L2) * .999)
        base = math.degrees(math.atan2(v[1], v[0]))
        a = math.degrees(math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)))
        sgn = 1 if side == 'l' else -1          # left knee goes left (outward), right knee goes right
        th_glob = base + sgn * a
        rest_th = math.degrees(math.atan2(*(self.J[side + '_kne'] - self.J[side + '_hip'])[::-1]))
        ang[side + '_th'] = wrap(th_glob - rest_th - G['pelvis'][0])
        knee = hip + L1 * np.array([math.cos(math.radians(th_glob)), math.sin(math.radians(th_glob))])
        sh_glob = math.degrees(math.atan2(*(np.array(foot_target) - knee)[::-1]))
        rest_sh = math.degrees(math.atan2(*(self.J[side + '_ank'] - self.J[side + '_kne'])[::-1]))
        ang[side + '_sh'] = wrap(sh_glob - rest_sh - th_glob + rest_th)
        ang[side + '_foot'] = -(G['pelvis'][0] + ang[side + '_th'] + ang[side + '_sh'])   # foot stays flat on the floor
        return ang

    def arm_ik(self, ang, root, side, target):
        """2-bone IK for the arm with a fixed elbow bend (matches the elbow limit sign)"""
        G = self.fk(ang, root); sho = G[side + '_up'][1]
        L1 = np.linalg.norm(self.J[side + '_elb'] - self.J[side + '_sho']); L2 = np.linalg.norm(self.J[side + '_wri'] - self.J[side + '_elb'])
        v = np.array(target, float) - sho; d = np.clip(np.linalg.norm(v), abs(L1 - L2) + 1, (L1 + L2) * .999)
        base = math.degrees(math.atan2(v[1], v[0]))
        a = math.degrees(math.acos(np.clip((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)))
        b = 180 - math.degrees(math.acos(np.clip((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)))
        sgn = -1 if side == 'l' else 1
        up_glob = base + sgn * a
        rest_up = math.degrees(math.atan2(*(self.J[side + '_elb'] - self.J[side + '_sho'])[::-1]))
        ang[side + '_up'] = wrap(up_glob - rest_up - G['torso'][0]); ang[side + '_lo'] = -sgn * b
        return ang

    def render(self, ang, root=(0, 0), size=None, pad=320, order=None, blink=False, swap=None, props=None, head_tex=None):
        """rigid layers rotated around their pivots (cv2.warpAffine, no deformation). swap: {piece: (rgba, (x0,y0))}
        to replace a piece with a separately drawn pose (e.g. fist / pointing hand)."""
        G = self.fk(ang, root); h, w = (size or (self.S['H'], self.S['W']))
        out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32)
        seq = []
        for n in (order or ORDER):
            seq.append((n, None))
            for pp in (props or []):
                if pp[0] == n: seq.append((n, pp[1]))
        for n, prop in seq:
            if n not in self.L: continue
            arr, (x0, y0) = prop if prop is not None else (swap or {}).get(n, self.L[n])
            if prop is None and n == 'head' and head_tex is not None: arr = head_tex
            elif prop is None and n == 'head' and blink and self.tex_closed is not None: arr = self.tex_closed
            th, cur, rest = G[n]; Rm = R2(th)
            # affine: local pixel (u,v) -> rest (u+x0, v+y0) -> world
            M = np.zeros((2, 3)); M[:, :2] = Rm; M[:, 2] = Rm @ (np.array([x0, y0], float) - rest) + cur + pad
            hh, ww = arr.shape[:2]; cn = np.array([[0, 0], [ww, 0], [0, hh], [ww, hh]], float) @ M[:, :2].T + M[:, 2]
            bx0, by0 = np.floor(cn.min(0)).astype(int) - 1; bx1, by1 = np.ceil(cn.max(0)).astype(int) + 1
            bx0, by0 = max(bx0, 0), max(by0, 0); bx1, by1 = min(bx1, out.shape[1]), min(by1, out.shape[0])
            if bx1 <= bx0 or by1 <= by0: continue
            M2 = M.copy(); M2[:, 2] -= [bx0, by0]
            lay = cv2.warpAffine(arr, M2, (bx1 - bx0, by1 - by0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
            a = lay[..., 3:4] / 255.0; reg = out[by0:by1, bx0:bx1]
            reg[..., :3] = lay[..., :3] * a + reg[..., :3] * (1 - a); reg[..., 3:4] = np.maximum(reg[..., 3:4], lay[..., 3:4])
        return Image.fromarray(out.clip(0, 255).astype(np.uint8)), pad, G

    def check(self, G, ang):
        """hand must not overlap the face area unless the head is behind the arm in the draw order"""
        return {k: v for k, v in ang.items() if not (LIMITS.get(k, (-999, 999))[0] - .5 <= v <= LIMITS.get(k, (-999, 999))[1] + .5)}

# ---------------------------------------------------------------- animation (angles + root + foot targets)
CHANNELS = list(TREE) + ['rx', 'ry', 'lfx', 'lfy', 'rfx', 'rfy', 'shl', 'shr', 'sqx', 'sqy']
SPEED_CAP = 14.0
DELAY = {'l_lo': .08, 'r_lo': .08, 'l_hand': .13, 'r_hand': .13, 'head': -.12, 'torso': .03}   # overlap / gaze leads

def ease(u, kind='inout'):
    u = min(1, max(0, u))
    if kind == 'inout': return .5 - .5 * math.cos(math.pi * u)
    if kind == 'cubic': return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
    if kind == 'back': c1 = 1.70158 * 1.2; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
    if kind == 'out': return 1 - (1 - u) ** 3
    return u

class Track:
    """keyframes of all channels; angles interpolated on the shortest path, eased; gestures get automatic anticipation
    and a speed cap (<= 14 deg / frame at peak) ; channels not given in a key keep their previous value"""
    def __init__(self, rest):
        self.keys = [(0.0, {'sqx': 1.0, 'sqy': 1.0, **rest}, 'inout')]; self.end = 0.0
    def at(self, t, pose, kind='inout'):
        full = {**self.sample_raw(t), **pose}; self.keys.append((t, full, kind)); self.keys.sort(key=lambda k: k[0]); return self
    def sample_raw(self, t, ch=None):
        ks = self.keys; chans = [ch] if ch else CHANNELS; out = {}
        for c in chans:
            if t <= ks[0][0]: out[c] = ks[0][1].get(c, 0); continue
            v = ks[-1][1].get(c, 0)
            for (t0, a0, _), (t1, a1, k1) in zip(ks, ks[1:]):
                if t0 <= t <= t1:
                    x0, x1 = a0.get(c, 0), a1.get(c, a0.get(c, 0)); u = ease((t - t0) / max(t1 - t0, 1e-6), k1)
                    v = x0 + (x1 - x0) * u; break   # limited joints: plain interpolation (never the long way round through 180)
            out[c] = v
        return out[ch] if ch else out
    def gesture(self, t0, dur, pose, kind='back', antic=.12, hold=0.0, on=None):
        """on=word time: the gesture reaches its pose ON the word (start computed backwards)."""
        pose = {k: (min(LIMITS[k][1], max(LIMITS[k][0], v)) if k in LIMITS else v) for k, v in pose.items()}
        peak = {'back': 3.6, 'cubic': 2.2, 'inout': 1.7, 'out': 3.0}.get(kind, 1.7)
        for _ in range(2):
            prev = self.sample_raw(t0 if on is None else max(on - dur - .13, self.end + .03))
            big = max([abs(pose[k] - prev[k]) * (1 + antic) for k in pose if k in TREE] + [0])
            dur = max(dur, big * peak / (SPEED_CAP * 30))
            if on is not None: t0 = on - dur - .13
        if t0 < self.end + .03: t0 = self.end + .03      # never start before the previous gesture is finished
        prev = self.sample_raw(t0)
        anti = {k: prev[k] - antic * (pose[k] - prev[k]) for k in pose}
        anti = {k: (min(LIMITS[k][1], max(LIMITS[k][0], v)) if k in LIMITS else v) for k, v in anti.items()}
        self.at(t0, {}, 'inout'); self.at(t0 + .13, anti, 'inout'); self.at(t0 + .13 + dur, pose, kind)
        self.end = t0 + .13 + dur; self.peak = self.end
        if hold: self.at(self.end + hold, {}, 'inout'); self.end += hold
        return self
    def sample(self, t):
        a = self.sample_raw(t)
        for c, d in DELAY.items(): a[c] = self.sample_raw(t - d, c)
        return a

def noise(t, seed, amp, speed=1.0):
    rng = np.random.RandomState(seed); f = rng.uniform(.2, .9, 3) * speed; p = rng.uniform(0, 6.28, 3)
    return amp * sum(math.sin(t * ff * 6.28 + pp) for ff, pp in zip(f, p)) / 3

def blink_times(T, seed=0):
    rng = np.random.RandomState(seed); t = rng.uniform(.8, 2); out = []
    while t < T: out.append(t); t += rng.uniform(2, 5)
    return out

def pose_at(P, tr, t, seed=0, knees=8.0, sway=9.0):
    """track + idle: breathing (3.5 s), weight transfer from one leg to the other (~5 s, the bent knee changes side),
    knees never locked (pelvis lowered by `knees` px), head noise, torso compensation. Legs by IK, feet stay planted."""
    a = tr.sample(t); br = math.sin(t * 2 * math.pi / 3.5); ws = math.sin(t * 2 * math.pi / 5.2 + seed)
    ang = {k: a.get(k, 0) for k in TREE}
    ang['torso'] += 1.2 * br + noise(t, seed, .8, .3) - .04 * (ang['l_up'] + ang['r_up']) + 1.5 * ws
    ang['head'] += noise(t, seed + 1, 3.5, .45) - 1.0 * ws
    ang['l_up'] += .8 * br; ang['r_up'] -= .8 * br
    ang['pelvis'] += -2.2 * ws                      # hip drops on the free leg side
    root = (a['rx'] + sway * ws, a['ry'] + knees - 2.0 * (br + 1) / 2)
    for s in ('l', 'r'):
        tgt = P.J[s + '_ank'] + np.array([a[s + 'fx'], a[s + 'fy']])
        P.leg_ik(ang, root, s, tgt)
    return Puppet.clamp(ang), root

def feet_world(P, ang, root):
    G = P.fk(ang, root); return [P.point(G, s + '_foot', P.J[s + '_ank']) for s in ('l', 'r')]

def make_hand(path, P, side, length=None):
    """separately drawn hand pose (fingers up, wrist at the bottom) -> rigid layer aligned on the forearm, wrist on the pivot"""
    im = np.array(Image.open(path).convert('RGB')).astype(int); g = (im[..., 1] - np.maximum(im[..., 0], im[..., 2]) > 40).astype(np.uint8)
    ff = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
    for p in [(0, 0), (g.shape[1] - 1, 0), (0, g.shape[0] - 1), (g.shape[1] - 1, g.shape[0] - 1)]: cv2.floodFill(g, ff, p, 2)
    a = np.where(g == 2, 0, 255).astype(np.uint8); o = Image.fromarray(np.dstack([im.astype(np.uint8), a])); o = o.crop(o.getbbox())
    wr = np.array(P.J[side + '_wri']); el = np.array(P.J[side + '_elb']); d = wr - el; d /= np.linalg.norm(d)
    L = length or 95.0; o = o.resize((max(1, int(o.width * L / o.height)), int(L)), Image.LANCZOS)
    if side == 'l': o = o.transpose(Image.FLIP_LEFT_RIGHT)
    ang = math.degrees(math.atan2(d[0], -d[1]))          # rotate 'up' onto the forearm direction
    big = Image.new('RGBA', (int(L * 3), int(L * 3)), (0, 0, 0, 0)); big.paste(o, (int(1.5 * L - o.width / 2), int(1.5 * L - o.height + 8)), o)
    r = big.rotate(-ang, resample=Image.BICUBIC, center=(1.5 * L, 1.5 * L))
    arr = bleed(np.array(r)); x0, y0 = wr[0] - 1.5 * L, wr[1] - 1.5 * L
    return arr, (int(round(x0)), int(round(y0)))

# ---------------------------------------------------------------- face: expressions + lip sync (drawn on the head layer)
EMO = {   # brow raise (px, + = up), brow tilt (+ = worried: inner ends up, - = angry), mouth shape, eye openness
    'neutral': dict(raise_=0, tilt=0, mouth='neutral', eye=1.0), 'curious': dict(raise_=3, tilt=-2, mouth='o', eye=1.0),
    'surprised': dict(raise_=5, tilt=0, mouth='o', eye=1.15), 'worried': dict(raise_=4, tilt=6, mouth='worried', eye=1.0),
    'happy': dict(raise_=3, tilt=0, mouth='smile', eye=.85), 'angry': dict(raise_=-3, tilt=-6, mouth='flat', eye=.9),
    'proud': dict(raise_=2, tilt=-1, mouth='smile', eye=.75)}

class Face:
    def __init__(self, head_layer, F):
        arr, (x0, y0) = head_layer; self.x0, self.y0 = x0, y0; self.F = F
        sk = arr[F['skin_at'][1] - y0, F['skin_at'][0] - x0, :3]; self.skin = tuple(int(v) for v in sk)
        hr = arr[F['hair_at'][1] - y0, F['hair_at'][0] - x0, :3]; self.hair = tuple(int(v) for v in hr)
        rgb = np.ascontiguousarray(arr[..., :3]); m = np.zeros(arr.shape[:2], np.uint8)
        for br in F['brows']:   # erase the drawn brows and mouth by INPAINTING (seamless skin, no patch)
            cv2.polylines(m, [np.int32([(x - x0, y - y0) for x, y in br])], False, 255, F['brow_w'] + 7)
        bx0, by0, bx1, by1 = F['mouth_box']; cv2.ellipse(m, (int((bx0 + bx1) / 2 - x0), int((by0 + by1) / 2 - y0)), (int((bx1 - bx0) / 2 + 4), int((by1 - by0) / 2 + 4)), 0, 0, 360, 255, -1)
        base = arr.copy(); base[..., :3] = cv2.inpaint(rgb, m, 6, cv2.INPAINT_TELEA); self.base = base
        # eyes fully inpainted -> used for eyelids (rows above the lid line come from here)
        me = np.zeros(arr.shape[:2], np.uint8)
        for (ex, ey, rx, ry) in F['eyes']: cv2.ellipse(me, (int(ex - x0), int(ey - y0)), (int(rx + 4), int(ry + 4)), 0, 0, 360, 255, -1)
        self.lids = base.copy(); self.lids[..., :3] = cv2.inpaint(np.ascontiguousarray(base[..., :3]), me, 6, cv2.INPAINT_TELEA)

    def draw(self, emo='neutral', talk=0.0, blink=0.0, mix=None):
        """talk: 0..1 mouth opening from the voice envelope ; blink: 0..1 ; mix: (emo2, w) to blend two emotions"""
        e = dict(EMO[emo])
        if mix:
            e2 = EMO[mix[0]]; w = mix[1]
            for k in ('raise_', 'tilt', 'eye'): e[k] = e[k] * (1 - w) + e2[k] * w
            if w > .5: e['mouth'] = e2['mouth']
        F = self.F; x0, y0 = self.x0, self.y0; K = 4; Hh, Ww = self.base.shape[:2]
        ov = Image.new('RGBA', (Ww * K, Hh * K), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
        for i, br in enumerate(F['brows']):
            (ax, ay), (mx, my), (bx, by) = br; inner_is_b = (i == 0)
            up = e['raise_']; t = e['tilt']
            pa = (ax, ay - up - (t if not inner_is_b else -t * .3)); pb = (bx, by - up - (t if inner_is_b else -t * .3)); pm = (mx, my - up - t * .3)
            pts = [((p[0] - x0) * K, (p[1] - y0) * K) for p in (pa, pm, pb)]; bw = F['brow_w'] * K
            do.line(pts, fill=self.hair + (255,), width=bw, joint='curve')
            for p in (pts[0], pts[2]): do.ellipse((p[0] - bw / 2, p[1] - bw / 2, p[0] + bw / 2, p[1] + bw / 2), fill=self.hair + (255,))
        self._ov = (ov, do, K)
        im = Image.fromarray(self.base.copy()); d = ImageDraw.Draw(im)
        # eyes: eyelids come down from the top (texture from the inpainted lids image, no flat patch)
        op = max(0.0, min(1.0, e['eye'])) * (1 - blink); arr = np.array(im)
        for (ex, ey, rx, ry) in F['eyes']:
            if op < .98:
                top = int(ey - y0 - ry - 4); lid = int(top + (2 * ry + 8) * (1 - op)); xa, xb = int(ex - x0 - rx - 4), int(ex - x0 + rx + 5)
                arr[top:lid, xa:xb, :3] = self.lids[top:lid, xa:xb, :3]
                im = Image.fromarray(arr); d = ImageDraw.Draw(im)
                d.line((ex - x0 - rx - 1, lid, ex - x0 + rx + 1, lid), fill=(60, 30, 28, 255), width=3)
                arr = np.array(im)
        im = Image.fromarray(arr); d = ImageDraw.Draw(im)
        ov, d, K = self._ov
        mx, my = F['mouth']; mx = (mx - x0) * K; my = (my - y0) * K; lip = F['lip'] + (255,); o = talk
        m = e['mouth']
        if m in ('o', 'neutral', 'flat') or o > .15:
            w = ({'o': 7, 'neutral': 8, 'flat': 9}.get(m, 8) + 2 * o) * K; h = ((1.5 if m == 'flat' else 3) + 7 * o + (2 if m == 'o' else 0)) * K
            d.ellipse((mx - w, my - h, mx + w, my + h), fill=lip)
            if h > 5 * K: d.ellipse((mx - w * .6, my + h * .2, mx + w * .6, my + h * .85), fill=(214, 92, 92, 255))
        elif m == 'smile':
            d.chord((mx - 11 * K, my - 7 * K, mx + 11 * K, my + 7 * K), 0, 180, fill=lip)
        elif m == 'worried':
            d.arc((mx - 9 * K, my - 1 * K, mx + 9 * K, my + 9 * K), 200, 340, fill=lip, width=4 * K)
        im.alpha_composite(ov.resize(im.size, Image.LANCZOS))
        return bleed(np.array(im), 3)
        return np.array(im)
