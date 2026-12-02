"""2D cutout rig for flat characters (Python + NumPy + OpenCV): triangle mesh, rigid per-bone skinning,
rotation-interpolated blending at joints (no LBS 'candy wrapper'), FK + 2-bone IK, joint limits,
keyframed angles with easing / anticipation / overlap / overshoot, idle (breath, sway, blinks, head noise),
automatic checks (flipped or squashed triangles, angle limits, angle jumps) and a control sheet.

Angles: degrees, positive = clockwise on screen (y axis points down). All bone angles are LOCAL (relative to parent),
measured from the rest pose. A rig image must be drawn in rig pose (arms ~40 deg away from the body, legs apart)."""
import math, numpy as np, cv2
from PIL import Image, ImageDraw

# name, parent, pivot joint, end joint ; hierarchy: root(pelvis) > spine > (neck>head, shoulders>arm>forearm+hand) ; root > thigh > shin+foot
BONES = [('hips', None, 'pelvis', 'hipc'), ('spine', 'hips', 'pelvis', 'neck'), ('head', 'spine', 'neck', 'head'),
         ('l_up', 'spine', 'l_sho', 'l_elb'), ('l_lo', 'l_up', 'l_elb', 'l_wri'),
         ('r_up', 'spine', 'r_sho', 'r_elb'), ('r_lo', 'r_up', 'r_elb', 'r_wri'),
         ('l_th', 'hips', 'l_hip', 'l_kne'), ('l_sh', 'l_th', 'l_kne', 'l_ank'),
         ('r_th', 'hips', 'r_hip', 'r_kne'), ('r_sh', 'r_th', 'r_kne', 'r_ank')]
NAMES = [b[0] for b in BONES]; PAR = {b[0]: b[1] for b in BONES}; PIV = {b[0]: b[2] for b in BONES}; END = {b[0]: b[3] for b in BONES}
EXT = {'l_lo': .45, 'r_lo': .45, 'l_sh': .3, 'r_sh': .3, 'head': .9}     # hand / foot / top of head belong to the last bone
LAYER = {'hips': 1, 'l_th': 0, 'l_sh': 0, 'r_th': 0, 'r_sh': 0, 'spine': 1, 'head': 2, 'l_up': 3, 'l_lo': 3, 'r_up': 3, 'r_lo': 3}
# joint limits (local, degrees). screen-left arm: raising = +, elbow folds with + (forearm towards the head when the arm is out) ; screen-right arm mirrored.
LIMITS = {'hips': (-10, 10), 'spine': (-25, 25), 'head': (-30, 30),
          'l_up': (-60, 170), 'r_up': (-170, 60), 'l_lo': (0, 150), 'r_lo': (-150, 0),
          'l_th': (-60, 60), 'r_th': (-60, 60), 'l_sh': (0, 140), 'r_sh': (-140, 0)}
# overlap: children start/stop a few frames after their parent (seconds); head leads (gaze before the body)
DELAY = {'spine': 0, 'l_up': .0, 'r_up': .0, 'l_lo': .08, 'r_lo': .08, 'head': -.12, 'l_th': .03, 'r_th': .03, 'l_sh': .06, 'r_sh': .06}

def R2(deg):
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
def wrap(d): return (d + 180) % 360 - 180
def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab + 1e-9), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

class Rig:
    def __init__(self, img, J, eyes=None, step=13, cuts=None):
        self.img = img.convert('RGBA'); self.arr = np.array(self.img); A = self.arr[..., 3]; h, w = A.shape
        self.J = {k: np.array(v, float) for k, v in J.items()}; J = self.J
        if 'hipc' not in J: J['hipc'] = (J['l_hip'] + J['r_hip']) / 2 + np.array([0, 45.0])
        self.seg = {n: (J[PIV[n]], J[END[n]] + (J[END[n]] - J[PIV[n]]) * EXT.get(n, 0)) for n in NAMES}
        self.len = {n: float(np.linalg.norm(J[END[n]] - J[PIV[n]])) for n in NAMES}
        # --- mesh: regular grid + contour + extra density around every joint
        ys, xs = np.mgrid[step // 2:h:step, step // 2:w:step]; pts = [np.c_[xs.ravel(), ys.ravel()]]
        for n in NAMES:
            if PAR[n] is None and n != 'spine': pass
            c = J[PIV[n]]; r = 30; yy, xx = np.mgrid[-r:r + 1:step // 2, -r:r + 1:step // 2]
            pts.append(np.c_[(xx.ravel() + c[0]), (yy.ravel() + c[1])])
        P = np.vstack(pts).astype(int); P = P[(P[:, 0] >= 0) & (P[:, 0] < w) & (P[:, 1] >= 0) & (P[:, 1] < h)]
        P = P[A[P[:, 1], P[:, 0]] > 128]
        cs, _ = cv2.findContours((A > 128).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cnt = np.vstack([c[::max(1, step // 2), 0] for c in cs])
        V = np.unique(np.vstack([P, cnt]), axis=0).astype(np.float32)
        sub = cv2.Subdiv2D((0, 0, w + 1, h + 1))
        for p in V: sub.insert((float(p[0]), float(p[1])))
        idx = {(round(float(p[0]), 1), round(float(p[1]), 1)): i for i, p in enumerate(V)}; T = []
        for t in sub.getTriangleList():
            tri = [idx.get((round(t[2 * k], 1), round(t[2 * k + 1], 1))) for k in range(3)]
            if None in tri: continue
            c = V[tri].mean(0).astype(int)
            if A[min(h - 1, c[1]), min(w - 1, c[0])] > 128: T.append(tri)
        T = np.array(T)
        # drop triangles that bridge two limbs (long edges across gaps)
        e = np.stack([np.linalg.norm(V[T[:, i]] - V[T[:, (i + 1) % 3]], axis=1) for i in range(3)], 1).max(1)
        self.V, self.T = V, T[e < step * 2.2]
        # --- skinning: ONE bone per vertex (rigid), the nearest bone; blending only in a short zone around joints
        D = np.stack([seg_dist(V, *self.seg[n]) / max(8.0, .5 * self._thick(n)) for n in NAMES], 1)
        for i, n in enumerate(NAMES):   # a limb only owns what lies beyond its own joint plane
            if PAR[n] in (None, 'hips') and n != 'spine' and not n.endswith('_th'): continue
            Jc = J[PIV[n]]; d = J[END[n]] - Jc; d = d / (np.linalg.norm(d) + 1e-9)
            D[(V - Jc) @ d < -4, i] = 1e9
        self.prim = D.argmin(1)
        # blend only across a short zone at each joint, split by the joint plane (perpendicular to the child bone)
        self.bA = self.prim.copy(); self.bB = self.prim.copy(); self.w = np.zeros(len(V))
        kids = {n: [c for c in NAMES if PAR[c] == n] for n in NAMES}
        def plane(c):
            Jc = J[PIV[c]]; d = J[END[c]] - Jc; d = d / (np.linalg.norm(d) + 1e-9)
            r = min(20.0, .28 * min(self.len[c], self.len[PAR[c]] if PAR[c] in self.len else self.len[c])); return Jc, d, r
        for v in range(len(V)):
            b = NAMES[self.prim[v]]; p = V[v]; best = None
            for c in kids[b]:                      # towards a child joint
                Jc, d, r = plane(c); dist = np.linalg.norm(p - Jc)
                if dist < 2.2 * r and (best is None or dist < best[0]): best = (dist, b, c, float((p - Jc) @ d), r)
            if best is None and PAR[b] is not None:  # towards its own pivot (parent side)
                Jc, d, r = plane(b); dist = np.linalg.norm(p - Jc)
                if dist < 2.2 * r: best = (dist, PAR[b], b, float((p - Jc) @ d), r)
            if best:
                _, a, c, sproj, r = best; self.bA[v] = NAMES.index(a); self.bB[v] = NAMES.index(c); self.w[v] = float(smooth((sproj + r) / (2 * r)))
        # rigid vertices on the wrong side of their own joint plane go fully to the side they are on
        # rest-space joint of each blended vertex = child pivot ; rigid vertices use their bone pivot
        self.vpiv = np.array([PIV[NAMES[b]] for b in self.bB])
        self.tbone = np.array([np.bincount(self.prim[t], minlength=len(NAMES)).argmax() for t in self.T])
        if cuts: self._cut_pieces(cuts)
        self._clean_pieces()
        self.tlayer = np.array([LAYER[NAMES[b]] for b in self.tbone])
        a0 = self._areas(self.V); keep = np.abs(a0) > 6.0          # remove degenerate slivers (unstable sign)
        self.T = self.T[keep]; self.tlayer = self.tlayer[keep]; self.tbone = self.tbone[keep]; self.area0 = a0[keep]
        self._make_caps()
        # textures: open eyes / closed eyes (lids painted with the skin colour + a dark lash line)
        self.tex = {'open': self.arr}
        if eyes:
            b = self.arr.copy(); im = Image.fromarray(b); d = ImageDraw.Draw(im)
            skin = tuple(int(x) for x in eyes.get('skin', (243, 162, 127)))
            for (x, y, rx, ry) in eyes['pos']:
                d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=skin + (255,))
                d.line((x - rx, y + ry * .2, x + rx, y + ry * .2), fill=(70, 35, 30, 255), width=max(2, int(ry * .35)))
            self.tex['closed'] = np.array(im)

    def _make_caps(self):
        """round joint caps (shoulders, elbows, knees): a disc around the pivot painted ONLY with the child piece's own
        pixels (missing pixels = the piece's median colour), so it never drags torso or background along"""
        self.caps = {}; h, w = self.arr.shape[:2]
        for n in ('l_up', 'r_up', 'l_lo', 'r_lo', 'l_sh', 'r_sh'):
            i = NAMES.index(n); tris = self.T[self.tbone == i]
            if not len(tris): continue
            m = np.zeros((h, w), np.uint8)
            for t in tris: cv2.fillConvexPoly(m, np.int32(self.V[t]), 255)
            c = self.J[PIV[n]]; dt = cv2.distanceTransform(m, cv2.DIST_L2, 5); cx, cy = int(c[0]), int(c[1])
            win = dt[max(0, cy - 35):cy + 35, max(0, cx - 35):cx + 35]; rad = int(min(.5 * self._thick(n), win.max() if win.size else 0) * .95)
            if rad < 5: continue
            x0, y0 = int(c[0]) - rad, int(c[1]) - rad
            ys, xs = np.mgrid[0:2 * rad + 1, 0:2 * rad + 1]; X, Y = xs + x0, ys + y0
            inside = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
            own = np.zeros(inside.shape, bool); own[inside] = m[Y[inside], X[inside]] > 0
            col = np.median(self.arr[m > 0][:, :3], axis=0).astype(np.uint8)
            sub = np.zeros((2 * rad + 1, 2 * rad + 1, 4), np.uint8); sub[..., :3] = col; sub[own, :3] = self.arr[Y[own], X[own], :3]
            sub[..., 3] = np.where((xs - rad) ** 2 + (ys - rad) ** 2 <= rad * rad, 255, 0)
            self.caps[n] = (c, rad, sub)

    def _cut_pieces(self, cuts):
        """pieces separated by explicit cut lines (shoulder seam, elbow, neck, hips, knees...): flood fill of the triangle
        graph from each bone's middle, never crossing a cut. cuts: {child_bone: ((x0, y0), (x1, y1))}"""
        from collections import defaultdict
        def cross(p, q, a, b):
            def o(u, v, w): return np.sign((v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0]))
            return o(p, q, a) != o(p, q, b) and o(a, b, p) != o(a, b, q)
        C = self.V[self.T].mean(1); vt = defaultdict(list)
        for k, t in enumerate(self.T):
            for v in t: vt[v].append(k)
        segs = [(np.array(a, float), np.array(b, float)) for a, b in cuts.values()]
        nb = [set(x for v in t for x in vt[v]) - {k} for k, t in enumerate(self.T)]
        owner = -np.ones(len(self.T), int)
        order = sorted(range(len(NAMES)), key=lambda i: -len(list(self._chain(NAMES[i]))))  # deepest bones first
        for i in order:
            n = NAMES[i]
            if n == 'hips': continue
            a, b = self.seg[n]; mid = a + .55 * (b - a) if n != 'hips' else a + .5 * (b - a)
            free = np.where(owner < 0)[0]
            if not len(free): break
            k0 = free[np.argmin(np.linalg.norm(C[free] - mid, axis=1))]
            if np.linalg.norm(C[k0] - mid) > 60: continue
            st = [k0]; owner[k0] = i
            while st:
                k = st.pop()
                for q in nb[k]:
                    if owner[q] >= 0: continue
                    if any(cross(C[k], C[q], sa, sb) for sa, sb in segs): continue
                    owner[q] = i; st.append(q)
            # the deepest bone of a chain must not swallow its parent: stop if it took the parent's middle too
        m = owner >= 0; self.tbone[m] = owner[m]

    def _clean_pieces(self):
        """each bone keeps only its largest connected group of triangles; stray bits go to the bone of their neighbours"""
        from collections import defaultdict
        vt = defaultdict(list)
        for k, t in enumerate(self.T):
            for v in t: vt[v].append(k)
        nb = [set(x for v in t for x in vt[v]) - {k} for k, t in enumerate(self.T)]
        for _ in range(3):
            for b in range(len(NAMES)):
                ids = set(np.where(self.tbone == b)[0]); comps = []
                while ids:
                    st = [ids.pop()]; comp = set(st)
                    while st:
                        k = st.pop()
                        for q in nb[k]:
                            if q in ids: ids.discard(q); comp.add(q); st.append(q)
                    comps.append(comp)
                comps.sort(key=len, reverse=True)
                for comp in comps[1:]:
                    around = [self.tbone[q] for k in comp for q in nb[k] if q not in comp]
                    if around: 
                        for k in comp: self.tbone[k] = np.bincount(around, minlength=len(NAMES)).argmax()

    def _thick(self, n):
        a, b = self.seg[n]; d = b - a; L = np.linalg.norm(d) + 1e-9; nrm = np.array([-d[1], d[0]]) / L
        A = self.arr[..., 3]; m = (a + b) / 2; best = 0
        for sgn in (1, -1):
            k = 0
            while k < 200:
                q = (m + sgn * nrm * k).astype(int)
                if not (0 <= q[0] < A.shape[1] and 0 <= q[1] < A.shape[0]) or A[q[1], q[0]] < 128: break
                k += 1
            best += k
        return best

    def _areas(self, P):
        a, b, c = P[self.T[:, 0]], P[self.T[:, 1]], P[self.T[:, 2]]
        return .5 * ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]))

    @staticmethod
    def clamp(ang):
        out = {}; bad = []
        for k, v in ang.items():
            lo, hi = LIMITS.get(k, (-180, 180)); c = min(hi, max(lo, v))
            if abs(c - v) > .5: bad.append(k)
            out[k] = c
        return out, bad

    def fk(self, ang, root=(0, 0, 0)):
        """global angle and current pivot position of every bone. root = (dx, dy, rotation around the pelvis)"""
        dx, dy, rr = root; G = {}; pel = self.J['pelvis']
        for n in NAMES:
            p = PAR[n]
            if p is None: th = rr + ang.get(n, 0); base_th, base_t = rr, (pel + np.array([dx, dy]), pel)
            else: th = G[p][0] + ang.get(n, 0)
            piv_rest = self.J[PIV[n]]
            if p is None: cur = base_t[0] + R2(rr) @ (piv_rest - base_t[1])
            else: pth, pcur, prest = G[p]; cur = pcur + R2(pth) @ (piv_rest - prest)
            G[n] = (th, cur, piv_rest)
        return G

    def deform(self, ang, root=(0, 0, 0)):
        """rigid cutout pieces: every triangle moves with ONE bone (rotation only, no stretch). Returns per-triangle coords (n,3,2)."""
        G = self.fk(ang, root); P = np.zeros((len(self.T), 3, 2))
        for i, n in enumerate(NAMES):
            m = self.tbone == i
            if not m.any(): continue
            th, cur, rest = G[n]; Rm = R2(th); v = self.V[self.T[m]].astype(np.float64)
            P[m] = (v - rest) @ Rm.T + cur
        return P, G

    def check(self, P):
        a, b, c = P[:, 0], P[:, 1], P[:, 2]
        ar = .5 * ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])); flip = np.sign(ar) != np.sign(self.area0); squash = np.abs(ar) < .3 * np.abs(self.area0)
        return int(flip.sum()), int((squash & ~flip).sum())

    def _blit(self, out, src, s, d, poly=None):
        x, y, bw, bh = cv2.boundingRect(d.astype(np.float32))
        if bw < 1 or bh < 1: return
        M = cv2.getAffineTransform(s.astype(np.float32), (d - [x, y]).astype(np.float32))
        patch = cv2.warpAffine(src, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        m = np.zeros((bh, bw), np.uint8)
        cv2.fillConvexPoly(m, np.int32(np.round((poly if poly is not None else d) - [x, y])), 255); m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        y0, x0 = max(0, y), max(0, x); y1, x1 = min(out.shape[0], y + bh), min(out.shape[1], x + bw)
        if y1 <= y0 or x1 <= x0: return
        pp = patch[y0 - y:y1 - y, x0 - x:x1 - x]; mm = (m[y0 - y:y1 - y, x0 - x:x1 - x] > 0) & (pp[..., 3] > 0)
        reg = out[y0:y1, x0:x1]; al = pp[..., 3:4].astype(np.float32) / 255 * mm[..., None]
        reg[..., :3] = (pp[..., :3] * al + reg[..., :3] * (1 - al)).astype(np.uint8)
        reg[..., 3] = np.maximum(reg[..., 3], (pp[..., 3] * mm).astype(np.uint8))

    def render(self, P, tex='open', pad=300, G=None):
        src = self.tex.get(tex, self.arr); h, w = src.shape[:2]
        out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8); P = P + pad
        order = sorted(range(len(NAMES)), key=lambda i: (LAYER[NAMES[i]], len([1 for _ in self._chain(NAMES[i])])))
        for i in order:
            n = NAMES[i]
            if G is not None and n in self.caps:   # joint cap under the child piece, above the parent
                c, rad, sub = self.caps[n]; th, cur, rest = G[n]; Rm = R2(th)
                sq = np.array([[0, 0], [2 * rad, 0], [0, 2 * rad]], float); world = sq + c - rad
                self._blit(out, sub, sq, (world - rest) @ Rm.T + cur + pad)
            for k in np.where(self.tbone == i)[0]:
                self._blit(out, src, self.V[self.T[k]], P[k])
        return Image.fromarray(out), pad

    def _chain(self, n):
        while n: yield n; n = PAR[n]

    def ik_arm(self, side, target, G_parent_th, sho_cur):
        """2-bone IK in screen space with a FIXED elbow bend direction -> local (up, lo) angles. target in current screen coords."""
        up, lo = side + '_up', side + '_lo'; L1, L2 = self.len[up], self.len[lo] * 1.0
        v = np.array(target, float) - sho_cur; dist = min(np.linalg.norm(v), (L1 + L2) * .999); dist = max(dist, abs(L1 - L2) + 1)
        base = math.degrees(math.atan2(v[1], v[0]))
        cos_a = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist); a = math.degrees(math.acos(max(-1, min(1, cos_a))))
        cos_b = (L1 * L1 + L2 * L2 - dist * dist) / (2 * L1 * L2); b = 180 - math.degrees(math.acos(max(-1, min(1, cos_b))))
        sgn = -1 if side == 'l' else 1   # fixed bend direction (matches LIMITS: l_lo >= 0, r_lo <= 0), never flips
        up_glob = base + sgn * a
        rest_up = math.degrees(math.atan2(*(self.J[END[up]] - self.J[PIV[up]])[::-1]))
        up_local = wrap(up_glob - rest_up - G_parent_th)
        lo_local = -sgn * b  # l: negative fold, r: positive fold
        return up_local, lo_local

# ---------------------------------------------------------------- animation
def ease(u, kind='inout'):
    u = min(1, max(0, u))
    if kind == 'inout': return .5 - .5 * math.cos(math.pi * u)                      # sinusoidal
    if kind == 'cubic': return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
    if kind == 'back':  c1 = 1.70158 * 1.2; c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2   # ease-out-back (overshoot)
    return u

class Timeline:
    """keys: list of (time, {bone: local angle}, ease kind). Angles are interpolated with the shortest angular path.
    gesture() adds anticipation automatically (3-5 frames of opposite motion before the move)."""
    def __init__(self, rest=None):
        self.keys = [(0.0, dict(rest or {}), 'inout')]
    def at(self, t, pose, kind='inout'): self.keys.append((t, dict(pose), kind)); self.keys.sort(key=lambda k: k[0]); return self
    def gesture(self, t0, dur, pose, kind='back', antic=.12, hold=None):
        prev = self.sample_all(t0)
        anti = {k: prev.get(k, 0) - antic * wrap(pose.get(k, 0) - prev.get(k, 0)) for k in pose}
        anti = {k: min(LIMITS.get(k, (-180, 180))[1], max(LIMITS.get(k, (-180, 180))[0], v)) for k, v in anti.items()}
        big = max([abs(wrap(pose[k] - anti.get(k, prev.get(k, 0)))) for k in pose] + [0])
        peak = {'back': 3.6, 'cubic': 2.2, 'inout': 1.7}.get(kind, 1.6)
        dur = max(dur, big * peak / (16.0 * 30))   # never more than ~16 deg per frame at peak speed (limit 25)
        self.at(t0, prev, 'inout'); self.at(t0 + .13, {**prev, **anti}, 'inout'); self.at(t0 + .13 + dur, {**prev, **pose}, kind)
        self.end = t0 + .13 + dur
        if hold: self.at(self.end + hold, {**prev, **pose}, 'inout'); self.end += hold
        return self
    def sample_bone(self, b, t):
        ks = self.keys
        if t <= ks[0][0]: return ks[0][1].get(b, 0)
        for (t0, a0, _), (t1, a1, k1) in zip(ks, ks[1:]):
            if t0 <= t <= t1:
                v0, v1 = a0.get(b, 0), a1.get(b, a0.get(b, 0)); u = ease((t - t0) / max(t1 - t0, 1e-6), k1)
                return v0 + wrap(v1 - v0) * u
        return ks[-1][1].get(b, 0)
    def sample_all(self, t): return {b: self.sample_bone(b, t) for b in NAMES}
    def sample(self, t):  # with overlap: each bone reads the timeline with its own delay
        return {b: self.sample_bone(b, t - DELAY.get(b, 0)) for b in NAMES}

def noise(t, seed, amp, speed=1.0):
    rng = np.random.RandomState(seed); f = rng.uniform(.2, .9, 3) * speed; p = rng.uniform(0, 6.28, 3)
    return amp * sum(math.sin(t * ff * 6.28 + pp) for ff, pp in zip(f, p)) / 3

def idle(t, seed=0):
    """permanent life: breathing (spine 3.5 s cycle), weight sway, smoothed head noise"""
    br = math.sin(t * 2 * math.pi / 3.5)
    return {'spine': 1.4 * br + noise(t, seed, .8, .3), 'head': noise(t, seed + 1, 4.0, .45),
            'l_up': .8 * br, 'r_up': -.8 * br}, (noise(t, seed + 2, 4, .25), -2.2 * (br + 1) / 2, noise(t, seed + 3, .9, .25))

def blinks(T, seed=0):
    rng = np.random.RandomState(seed); t = rng.uniform(.8, 2); out = []
    while t < T: out.append(t); t += rng.uniform(2, 5)
    return out

def compose(tl, t, seed=0):
    """timeline + idle + hip/torso compensation for big asymmetric arm gestures"""
    a = tl.sample(t); i, root = idle(t, seed)
    for k, v in i.items(): a[k] = a.get(k, 0) + v
    a['spine'] -= .05 * (a.get('l_up', 0) + a.get('r_up', 0))
    rr = root[2] + .02 * (a.get('l_up', 0) + a.get('r_up', 0))
    return a, (root[0], root[1], rr)

def control_sheet(rig, frames, path):
    """frames: list of (t, angles, root); draws the posed character + skeleton, 6 panels"""
    tiles = []
    for t, ang, root in frames:
        P, G = rig.deform(ang, root); im, pad = rig.render(P, G=G); d = ImageDraw.Draw(im)
        for n in NAMES:
            th, cur, rest = G[n]; e = rig.J[END[n]]; e_cur = cur + R2(th) @ (e - rest)
            d.line([tuple(cur + pad), tuple(e_cur + pad)], fill=(255, 40, 40, 255), width=5); d.ellipse((cur[0] + pad - 7, cur[1] + pad - 7, cur[0] + pad + 7, cur[1] + pad + 7), fill=(255, 230, 0, 255))
        fl, sq = rig.check(P); bg = Image.new('RGBA', im.size, (40, 20, 80, 255)); bg.alpha_composite(im)
        ImageDraw.Draw(bg).text((10, 10), f't={t:.2f}s flip={fl} squash={sq}', fill=(255, 255, 255, 255))
        tiles.append(bg.convert('RGB').resize((im.width // 2, im.height // 2)))
    W = sum(x.width for x in tiles); H = max(x.height for x in tiles); s = Image.new('RGB', (W, H)); x = 0
    for tl in tiles: s.paste(tl, (x, 0)); x += tl.width
    s.save(path, quality=85)

def preflight(rig, tl, T, fps=30, seed=0, fix=True):
    """checks every frame: flipped/squashed triangles, limits, angle jumps > 25 deg/frame. Returns report + frames of max arm motion."""
    prev = None; rep = {'flip': 0, 'squash': 0, 'limit': 0, 'jump': 0, 'bad_frames': []}; motion = []
    for i in range(int(T * fps)):
        t = i / fps; a, root = compose(tl, t, seed); a2, bad = Rig.clamp(a)
        if bad: rep['limit'] += 1
        P, _ = rig.deform(a2, root); fl, sq = rig.check(P)
        if fl or sq > len(rig.T) * .002: rep['flip'] += fl; rep['squash'] += sq; rep['bad_frames'].append(round(t, 2))
        if prev is not None:
            j = max(abs(wrap(a2[k] - prev[k])) for k in a2)
            if j > 25: rep['jump'] += 1
            motion.append((sum(abs(wrap(a2[k] - prev[k])) for k in ('l_up', 'l_lo', 'r_up', 'r_lo')), t, a2, root))
        prev = a2
    motion.sort(key=lambda m: -m[0]); picks = []
    for m in motion:
        if all(abs(m[1] - p[0]) > .4 for p in picks): picks.append((m[1], m[2], m[3]))
        if len(picks) == 6: break
    return rep, sorted(picks, key=lambda p: p[0])
