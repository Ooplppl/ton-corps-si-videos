"""2D cutout rig (mesh + linear blend skinning) for flat characters, like puppet animation in After Effects.
rig = Rig(rgba PIL image, joints {name: (x, y)});  img, (ox, oy) = rig.pose(angles, root=(dx, dy, rot, sx, sy))
angles: degrees added to each bone's rest angle (positive = clockwise on screen)."""
import math, numpy as np, cv2
from PIL import Image

BONES = [  # name, parent, from-joint, to-joint, layer (draw order)
    ('spine', None, 'pelvis', 'neck', 1), ('head', 'spine', 'neck', 'head', 2),
    ('l_up', 'spine', 'l_sho', 'l_elb', 3), ('l_lo', 'l_up', 'l_elb', 'l_wri', 3),
    ('r_up', 'spine', 'r_sho', 'r_elb', 3), ('r_lo', 'r_up', 'r_elb', 'r_wri', 3),
    ('l_th', None, 'l_hip', 'l_kne', 0), ('l_sh', 'l_th', 'l_kne', 'l_ank', 0),
    ('r_th', None, 'r_hip', 'r_kne', 0), ('r_sh', 'r_th', 'r_kne', 'r_ank', 0)]
EXT = {'l_lo': .45, 'r_lo': .45, 'l_sh': .35, 'r_sh': .35, 'head': .9}  # bone continues past its end joint (hand, foot, top of head)

def seg_dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab + 1e-9), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)

class Rig:
    def __init__(self, img, J, step=14):
        self.img = img.convert('RGBA'); self.arr = np.array(self.img); A = self.arr[..., 3]
        J = {k: np.array(v, float) for k, v in J.items()}; self.J = J
        h, w = A.shape
        ys, xs = np.mgrid[step // 2:h:step, step // 2:w:step]; pts = np.c_[xs.ravel(), ys.ravel()]
        pts = pts[A[pts[:, 1], pts[:, 0]] > 128]
        cs, _ = cv2.findContours((A > 128).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cnt = np.vstack([c[::max(1, step // 2), 0] for c in cs])
        V = np.vstack([pts, cnt]).astype(np.float32)
        sub = cv2.Subdiv2D((0, 0, w + 1, h + 1))
        for p in V: sub.insert((float(p[0]), float(p[1])))
        T = []; idx = {(round(float(p[0]), 1), round(float(p[1]), 1)): i for i, p in enumerate(V)}
        for t in sub.getTriangleList():
            tri = [idx.get((round(t[2 * k], 1), round(t[2 * k + 1], 1))) for k in range(3)]
            if None in tri: continue
            c = V[tri].mean(0).astype(int)
            if A[min(h - 1, c[1]), min(w - 1, c[0])] > 128: T.append(tri)
        self.V, self.T = V, np.array(T)
        # bone segments in rest pose
        self.seg = {}
        for n, par, a, b, L in BONES:
            pa, pb = J[a], J[b]; e = EXT.get(n, 0); self.seg[n] = (pa, pb + (pb - pa) * e)
        D = np.stack([seg_dist(V, *self.seg[n]) for n, *_ in BONES], 1)
        # vertices only follow bones of their own limb: nearest bone gets the vertex, smooth blend with its parent/child near joints
        near = D.argmin(1); W = np.zeros_like(D); names = [b[0] for b in BONES]
        for i, n in enumerate(names):
            W[:, i] = np.exp(-(D[:, i] - D.min(1)) / 9.0)
        fam = {n: {n, p} | {c for c, pp, *_ in BONES if pp == n} for n, p, *_ in BONES}
        for v in range(len(V)):
            ok = np.array([m in fam[names[near[v]]] for m in names]); W[v, ~ok] = 0
        self.W = W / W.sum(1, keepdims=True)
        self.layer = np.array([BONES[near[self.T[i]].max() if False else np.bincount(near[self.T[i]], minlength=len(BONES)).argmax()][4] for i in range(len(self.T))])

    def mats(self, ang, root):
        dx, dy, rr, sx, sy = root; piv = self.J['pelvis']
        def rot(deg, c):
            a = math.radians(deg); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); return R, c - R @ c
        G = {}
        Rr, tr = rot(rr, piv); S = np.diag([sx, sy]); Rr = S @ Rr; tr = S @ (tr - piv) + piv + np.array([dx, dy])
        for n, par, a, b, L in BONES:
            R0, t0 = (G[par] if par else (Rr, tr))
            R, t = rot(ang.get(n, 0), self.J[a])
            G[n] = (R0 @ R, R0 @ t + t0)
        return G

    def pose(self, ang=None, root=(0, 0, 0, 1, 1), pad=260):
        G = self.mats(ang or {}, root); names = [b[0] for b in BONES]
        P = np.zeros_like(self.V, dtype=np.float64)
        for i, n in enumerate(names):
            R, t = G[n]; P += self.W[:, i:i + 1] * (self.V @ R.T + t)
        h, w = self.arr.shape[:2]; out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8); P = P + pad
        src = self.arr
        for L in sorted(set(self.layer)):
            for tri in self.T[self.layer == L]:
                s = self.V[tri].astype(np.float32); d = P[tri].astype(np.float32)
                x, y, bw, bh = cv2.boundingRect(d)
                if bw < 1 or bh < 1: continue
                M = cv2.getAffineTransform(s, d - np.float32([x, y]))
                patch = cv2.warpAffine(src, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
                m = np.zeros((bh, bw), np.uint8); cv2.fillConvexPoly(m, np.int32(np.round(d - [x, y])), 255)
                m = cv2.dilate(m, np.ones((3, 3), np.uint8))  # hide seams between triangles
                y0, x0 = max(0, y), max(0, x); y1, x1 = min(out.shape[0], y + bh), min(out.shape[1], x + bw)
                if y1 <= y0 or x1 <= x0: continue
                pp = patch[y0 - y:y1 - y, x0 - x:x1 - x]; mm = (m[y0 - y:y1 - y, x0 - x:x1 - x] > 0) & (pp[..., 3] > 0)
                region = out[y0:y1, x0:x1]
                a = pp[..., 3:4].astype(np.float32) / 255 * mm[..., None]
                region[..., :3] = (pp[..., :3] * a + region[..., :3] * (1 - a)).astype(np.uint8)
                region[..., 3] = np.maximum(region[..., 3], (pp[..., 3] * mm).astype(np.uint8))
        return Image.fromarray(out), (pad, pad)

def lerp_pose(k0, k1, u):
    u = u * u * (3 - 2 * u); keys = set(k0) | set(k1)
    return {k: k0.get(k, 0) * (1 - u) + k1.get(k, 0) * u for k in keys}

def timeline(keys, t):
    """keys: [(time, {bone: deg}, root tuple)] -> interpolated pose with ease in/out"""
    if t <= keys[0][0]: return keys[0][1], keys[0][2]
    for (t0, a0, r0), (t1, a1, r1) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            uu = u * u * (3 - 2 * u)
            return lerp_pose(a0, a1, u), tuple(x0 + (x1 - x0) * uu for x0, x1 in zip(r0, r1))
    return keys[-1][1], keys[-1][2]
