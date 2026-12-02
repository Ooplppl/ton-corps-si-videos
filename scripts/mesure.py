"""Mesure de style (inspirée de la vidéo CsamWcEX6Ak) : noir pur, image qui change, caméra qui bouge, coupes, aplats.
usage: python3 mesure.py fichier.mp4 [debut] [duree]"""
import sys, subprocess, numpy as np, cv2
def frames(path, ss=0, t=60, w=144, h=256, fps=10):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(ss), '-t', str(t), '-i', path, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)
def mesure(path, ss=0, t=60):
    F = frames(path, ss, t); g = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in F]
    hsv = np.stack([cv2.cvtColor(f, cv2.COLOR_RGB2HSV) for f in F])
    black = (hsv[..., 2] < 20).mean()
    flat = np.mean([(np.hypot(cv2.Sobel(x, cv2.CV_32F, 1, 0), cv2.Sobel(x, cv2.CV_32F, 0, 1)) < 12).mean() for x in g])
    change = cuts = cam = 0
    for a, b, fa, fb in zip(g, g[1:], F, F[1:]):
        d = np.abs(a.astype(int) - b.astype(int))
        if (d > 6).mean() > .005: change += 1
        ha = cv2.calcHist([fa], [0, 1, 2], None, [8] * 3, [0, 256] * 3); hb = cv2.calcHist([fb], [0, 1, 2], None, [8] * 3, [0, 256] * 3)
        if cv2.compareHist(ha, hb, cv2.HISTCMP_BHATTACHARYYA) > .45 and (d > 30).mean() > .4: cuts += 1; continue
        fl = cv2.calcOpticalFlowFarneback(a, b, None, .5, 3, 15, 3, 5, 1.2, 0); m = np.hypot(fl[..., 0], fl[..., 1])
        tex = np.hypot(cv2.Sobel(a, cv2.CV_32F, 1, 0), cv2.Sobel(a, cv2.CV_32F, 0, 1)) > 20   # only textured pixels say where the camera goes
        if tex.mean() > .02 and (m[tex] > .12).mean() > .6: cam += 1
    n = len(F) - 1; dur = len(F) / 10
    return dict(noir_pur=100 * black, aplats=100 * flat, image_change=100 * change / n, camera=100 * cam / n, coupe_toutes_s=dur / max(cuts, 1), sat=hsv[..., 1].mean() / 2.55)
if __name__ == '__main__':
    r = mesure(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0, float(sys.argv[3]) if len(sys.argv) > 3 else 60)
    print(sys.argv[1].split('/')[-1][:22], ' '.join(f'{k}={v:.0f}' for k, v in r.items()))
