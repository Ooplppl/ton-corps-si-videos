"""Automatic check of every animated clip against its keyframe, before editing.
Flags: colour drift (skin/clothes change), structure drift (morphing, limbs leaving, new objects), flicker.
usage: python3 qa_clips.py videos/hfk3  -> prints a table + writes qa_report.json and qa sheets of flagged clips"""
import sys, os, json, glob, numpy as np, cv2
R = '/home/claude/ton-corps-si-videos/'
def frames(f, n=12):
    cap = cv2.VideoCapture(f); fr = []
    while True:
        ok, x = cap.read()
        if not ok: break
        fr.append(cv2.resize(x, (270, 480)))
    idx = np.linspace(0, len(fr) - 1, n).astype(int) if fr else []
    return [fr[i] for i in idx]
def lab_hist(x):
    l = cv2.cvtColor(x, cv2.COLOR_BGR2LAB)
    return [cv2.calcHist([l], [c], None, [32], [0, 256]).ravel() / (x.shape[0] * x.shape[1]) for c in (1, 2)]
def check(clip, key):
    fr = frames(clip); k = cv2.resize(cv2.imread(key), (270, 480))
    if not fr: return None
    kh = lab_hist(k); kg = cv2.cvtColor(k, cv2.COLOR_BGR2GRAY); kedge = cv2.Canny(kg, 60, 140) > 0
    col, struct, flick = [], [], []
    prev = None
    for x in fr:
        h = lab_hist(x); col.append(sum(cv2.compareHist(a.astype(np.float32), b.astype(np.float32), cv2.HISTCMP_BHATTACHARYYA) for a, b in zip(h, kh)) / 2)
        g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); e = cv2.Canny(g, 60, 140) > 0
        de = cv2.dilate(e.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0; dk = cv2.dilate(kedge.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
        struct.append(1 - (np.logical_and(e, dk).sum() + np.logical_and(kedge, de).sum()) / max(1, e.sum() + kedge.sum()))   # share of edges that do not match the keyframe
        if prev is not None: flick.append(np.abs(g.astype(int) - prev.astype(int)).mean())
        prev = g
    return {'color_drift': round(max(col), 3), 'structure_drift': round(max(struct), 3), 'flicker': round(float(np.percentile(flick, 95)) if flick else 0, 2)}
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else R + 'videos/hfk3'
    keys = {}
    for p in glob.glob(R + 'images/hfk2/*.jpg'): keys[os.path.basename(p)[:-4]] = p
    rep = {}
    for c in sorted(glob.glob(os.path.join(d, '*.mp4'))):
        n = os.path.basename(c)[:-4]
        if n not in keys: continue
        r = check(c, keys[n]);
        if not r: continue
        r['flag'] = [m for m, lim in (('color_drift', .30), ('structure_drift', .62), ('flicker', 14)) if r[m] > lim]
        rep[n] = r
    json.dump(rep, open('/home/claude/tcs/qa_report.json', 'w'), indent=1)
    for n, r in rep.items(): print(f"{n:14s} couleur {r['color_drift']:.2f}  structure {r['structure_drift']:.2f}  scintillement {r['flicker']:5.1f}  {'⚠ ' + ','.join(r['flag']) if r['flag'] else 'ok'}")
